"""Passive RS232 capture: two independent RX streams, one RTU decoder."""
from collections import deque
from dataclasses import dataclass
import time

import serial

from modbus_sniffer.csv_logger import CSVLogger
from modbus_sniffer.log_paths import resolve_log_directory
from modbus_sniffer.modbus_parser_new import ModbusParser
from modbus_sniffer.sniffer_utils import validate_capture_ports

# USB serial drivers report host arrival, not wire time. Keep a small, bounded
# lookahead to repair plausible cross-port inversions without delaying capture.
REORDER_WINDOW = 0.050
MAX_READ = 4096
MAX_ADU = 256
FUNCTIONS = (1, 2, 3, 4, 5, 6, 15, 16, 23)


@dataclass(frozen=True)
class CapturedFrame:
    direction: str
    data: bytes
    received: float


def frame_length(data, direction):
    """Expected ADU length, None if header incomplete, 0 for invalid header."""
    if len(data) < 2:
        return None
    sid, fc = data[:2]
    if sid > 247 or (direction == "slave" and sid == 0):
        return 0
    if direction == "slave" and fc >= 0x80:
        return 5 if (fc & 0x7f) in FUNCTIONS else 0
    if fc not in FUNCTIONS or (sid == 0 and fc not in (5, 6, 15, 16)):
        return 0
    if fc in (5, 6) or (direction == "master" and fc in (1, 2, 3, 4)):
        if len(data) >= 6:
            value = int.from_bytes(data[4:6], "big")
            if fc == 5 and value not in (0, 0xff00):
                return 0
            if direction == "master" and fc in (1, 2, 3, 4) and not 1 <= value <= (2000 if fc in (1, 2) else 125):
                return 0
        return 8
    if direction == "slave":
        if fc in (15, 16):
            return 8
        if len(data) < 3:
            return None
        count = data[2]
        return 5 + count if 0 < count <= 250 and (fc in (1, 2) or count % 2 == 0) else 0
    header = 11 if fc == 23 else 7
    if len(data) < header:
        return None
    count = data[header - 1]
    qty = int.from_bytes(data[8:10] if fc == 23 else data[4:6], "big")
    expected = (qty + 7) // 8 if fc == 15 else 2 * qty
    length = header + count + 2
    maximum = {15: 1968, 16: 123, 23: 121}[fc]
    if fc == 23 and not 1 <= int.from_bytes(data[4:6], "big") <= 125:
        return 0
    return length if 1 <= qty <= maximum and count == expected and length <= MAX_ADU else 0


def valid_crc(data):
    crc = 0xffff
    for byte in data[:-2]:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xa001 if crc & 1 else 0)
    return crc == int.from_bytes(data[-2:], "little")


class DirectionalFramer:
    def __init__(self, direction, timeout, log):
        self.direction = direction
        self.timeout = timeout
        self.log = log
        self.buffer = bytearray()
        self.last_received = None

    def _extract(self, boundary=False):
        frames = []
        ignored = bytearray()
        while self.buffer:
            length = frame_length(self.buffer, self.direction)
            if length is None or length > len(self.buffer):
                if not boundary:
                    break
            elif length and valid_crc(self.buffer[:length]):
                frames.append(CapturedFrame(self.direction, bytes(self.buffer[:length]), self.last_received))
                del self.buffer[:length]
                continue
            # Invalid header or CRC: resume at the next byte. On an idle
            # boundary also abandon incomplete candidates and resynchronize.
            ignored.append(self.buffer.pop(0))
        if ignored:
            self.log.warning("%s RX: ignoring %s", self.direction, ignored.hex(" "))
        return frames

    def feed(self, data, now):
        result = []
        if self.buffer and self.last_received is not None and now - self.last_received >= self.timeout:
            result.extend(self._extract(boundary=True))
        if data:
            self.buffer.extend(data)
            self.last_received = now
            result.extend(self._extract())
        return result

    def flush(self):
        return self._extract(boundary=True)


def corresponds(request, response):
    """Match only supported RTU response shape, unit, function and echoes."""
    if request is None or request[0] == 0 or request[0] != response[0]:
        return False
    fc = request[1]
    if response[1] == (fc | 0x80):
        return True
    if response[1] != fc:
        return False
    if fc in (5, 6, 15, 16):
        return request[2:6] == response[2:6]
    qty = int.from_bytes(request[4:6], "big")
    expected = (qty + 7) // 8 if fc in (1, 2) else 2 * qty
    return response[2] == expected


class TransactionMerger:
    """Preserve each line's order and correlate the one outstanding RTU request."""
    def __init__(self, parser, log, window=REORDER_WINDOW):
        self.parser = parser
        self.log = log
        self.window = window
        self.master = deque()
        self.slave = deque()
        self.pending = None

    def add(self, frame):
        (self.master if frame.direction == "master" else self.slave).append(frame)

    def drain(self, now, force=False):
        while self.master or self.slave:
            m = self.master[0] if self.master else None
            s = self.slave[0] if self.slave else None
            oldest = min(f.received for f in (m, s) if f is not None)
            if not force and oldest > now - self.window:
                break
            # A matching response for the outstanding request is preferred
            # over the next request if host arrivals are close enough.
            if s and self.pending and corresponds(self.pending.data, s.data) and (
                m is None or s.received <= m.received + self.window
            ):
                self._response(self.slave.popleft(), True)
            elif m and s and m.received <= s.received + self.window and corresponds(m.data, s.data):
                # If an unmatched response arrived just before the request
                # on the other adapter, the next request can explain it.
                self._request(self.master.popleft())
            elif self.pending and s and m and s.received <= m.received:
                self._response(self.slave.popleft(), False)
            elif m and (s is None or m.received <= s.received):
                self._request(self.master.popleft())
            else:
                self._response(self.slave.popleft(), False)

    def _request(self, frame):
        if self.pending is not None:
            self.log.warning("No decoded response for unit %s, FC 0x%02x before next request",
                             self.pending.data[0], self.pending.data[1])
        self.parser.decode_directed_frame(frame.data, "master")
        self.pending = frame if frame.data[0] else None

    def _response(self, frame, matched):
        if not matched:
            self.log.warning("Unmatched slave RX frame: unit %s, FC 0x%02x", frame.data[0], frame.data[1])
        self.parser.decode_directed_frame(frame.data, "slave", matched=matched)
        if matched:
            self.pending = None


class DualSerialSnooper:
    """Nonblocking, fair polling of both serial adapters; never transmits data."""

    def __init__(self, main_logger, port, slave_port, baud=9600, parity=serial.PARITY_EVEN,
                 timeout=0.005, raw_log=False, raw_only=False, csv_log=False,
                 daily_file=False, data_handler=None):
        validate_capture_ports("rs232", port, slave_port)
        self.log = main_logger
        self.raw_only = raw_only
        self.raw_log = raw_log
        self.connections = {}
        self.csv_logger = None
        self.closed = False
        self.poll_interval = min(max(timeout / 4, 0.0001), 0.001)
        self.framers = {direction: DirectionalFramer(direction, timeout, self.log)
                        for direction in ("master", "slave")}
        try:
            for direction, name in (("master", port), ("slave", slave_port)):
                self.log.info("Opening %s RX serial port: %s (%s baud)", direction, name, baud)
                self.connections[direction] = serial.Serial(
                    port=name, baudrate=baud, bytesize=serial.EIGHTBITS,
                    parity=parity, stopbits=serial.STOPBITS_ONE, timeout=0,
                    xonxoff=False, rtscts=False, dsrdtr=False,
                )
            if csv_log and not raw_only:
                self.csv_logger = CSVLogger(enable_csv=True, daily_file=daily_file,
                                            output_dir=resolve_log_directory("csv_logs"), base_filename="log")
            self.parser = ModbusParser(self.log, self.csv_logger, raw_log, on_parsed=data_handler)
            self.merger = TransactionMerger(self.parser, self.log)
        except BaseException:
            self.close()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def capture_once(self):
        active = False
        for direction, connection in self.connections.items():
            data = connection.read(min(max(connection.in_waiting, 1), MAX_READ))
            now = time.monotonic()
            active |= bool(data)
            if self.raw_only:
                if data:
                    self.log.info("Raw %s RX data: %s", direction, data.hex(" "))
            else:
                for frame in self.framers[direction].feed(data, now):
                    self.merger.add(frame)
        if not self.raw_only:
            self.merger.drain(time.monotonic())
        if not active:
            time.sleep(self.poll_interval)

    def close(self):
        if self.closed:
            return
        self.closed = True
        try:
            if hasattr(self, "merger") and not self.raw_only:
                for framer in self.framers.values():
                    for frame in framer.flush():
                        self.merger.add(frame)
                self.merger.drain(time.monotonic(), force=True)
                if self.merger.pending:
                    self.log.warning("Capture stopped with an outstanding request (no decoded response)")
        finally:
            try:
                for connection in self.connections.values():
                    try:
                        connection.close()
                    except Exception as exc:
                        self.log.error("Error closing RX port: %s", exc)
            finally:
                if self.csv_logger:
                    self.csv_logger.close()
