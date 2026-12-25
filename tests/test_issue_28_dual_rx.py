"""RS232 uses two RX streams without heuristic direction inference."""
import csv
import logging
import os
import time
from unittest.mock import MagicMock, patch

import pytest
import serial

from modbus_sniffer.cli import parse_args
from modbus_sniffer.dual_rx import CapturedFrame, DirectionalFramer, DualSerialSnooper, TransactionMerger
from modbus_sniffer.gui import GUIApp
from modbus_sniffer.modbus_parser_new import ModbusParser
from modbus_sniffer.sniffer_utils import validate_capture_ports


def adu(hexadecimal):
    data = bytes.fromhex(hexadecimal)
    crc = 0xffff
    for byte in data:
        crc ^= byte
        for _ in range(8):
            crc = (crc >> 1) ^ (0xa001 if crc & 1 else 0)
    return data + crc.to_bytes(2, "little")


def decoder():
    frames = []
    log = MagicMock()
    csv_log = MagicMock()
    parser = ModbusParser(log, csv_log, on_parsed=frames.append)
    return TransactionMerger(parser, log), frames, csv_log


def add(merger, direction, payload, timestamp):
    merger.add(CapturedFrame(direction, adu(payload), timestamp))


@pytest.mark.parametrize("request_hex,response_hex,fc", [
    ("01 01 00 10 00 08", "01 01 01 55", 1),
    ("01 02 00 10 00 08", "01 02 01 55", 2),
    ("01 03 00 10 00 01", "01 03 02 00 2a", 3),
    ("01 04 00 10 00 01", "01 04 02 00 2a", 4),
    ("01 05 00 10 ff 00", "01 05 00 10 ff 00", 5),
    ("01 06 00 10 00 2a", "01 06 00 10 00 2a", 6),
    ("01 0f 00 10 00 08 01 55", "01 0f 00 10 00 08", 15),
    ("01 10 00 10 00 02 04 00 2a 00 2b", "01 10 00 10 00 02", 16),
    ("01 17 00 10 00 01 00 20 00 01 02 00 2b", "01 17 02 00 2a", 23),
    ("01 03 00 10 00 01", "01 83 02", 0x83),
])
@pytest.mark.parametrize("response_first", [False, True])
def test_bidirectional_protocol(request_hex, response_hex, fc, response_first):
    merger, frames, csv_log = decoder()
    add(merger, "master", request_hex, 1.020 if response_first else 1.000)
    add(merger, "slave", response_hex, 1.000 if response_first else 1.020)
    merger.drain(1.2)
    assert [f["message_type"] for f in frames] == ["request", "response"]
    assert frames[1]["function"] == fc
    assert merger.pending is None
    if fc in (1, 2, 3, 4, 23):
        assert frames[1]["data_address"] == 16
    if fc == 16:
        assert csv_log.log_data.call_args.args[-1] == [42, 43]
    if fc == 15:
        assert csv_log.log_data.call_args.args[-1] == [1, 0, 1, 0, 1, 0, 1, 0]


def test_identical_master_retries_are_requests_not_echoes():
    merger, frames, csv_log = decoder()
    for at in (1, 1.1):
        add(merger, "master", "01 06 00 10 00 2a", at)
    merger.drain(1.2)
    assert [f["message_type"] for f in frames] == ["request", "request"]
    assert not csv_log.log_data.called
    add(merger, "slave", "01 06 00 10 00 2a", 1.3)
    merger.drain(1.4)
    assert frames[-1]["message_type"] == "response"
    assert csv_log.log_data.call_count == 1


def test_stray_response_does_not_consume_pending_or_write_csv():
    merger, frames, csv_log = decoder()
    add(merger, "master", "01 03 00 10 00 01", 1)
    add(merger, "slave", "01 03 04 00 2a 00 2b", 1.1)
    add(merger, "slave", "01 03 02 00 2a", 1.2)
    merger.drain(2)
    assert [f["data_address"] for f in frames] == [16, "", 16]
    assert csv_log.log_data.call_count == 1
    assert merger.pending is None


def test_no_response_then_next_master_and_reordered_response():
    merger, frames, csv_log = decoder()
    add(merger, "master", "01 03 00 10 00 02", 1)
    add(merger, "slave", "01 04 02 00 2a", 1.10)
    add(merger, "master", "01 04 00 20 00 01", 1.12)
    merger.drain(2)
    assert [f["function"] for f in frames] == [3, 4, 4]
    assert frames[-1]["data_address"] == 32
    assert csv_log.log_data.call_count == 1


def test_broadcast_and_unmatched_echo():
    merger, frames, csv_log = decoder()
    add(merger, "master", "00 06 00 10 00 2a", 1)
    add(merger, "slave", "01 06 00 10 00 2a", 1.2)
    merger.drain(2)
    assert merger.pending is None
    assert frames[0]["slave_id"] == 0
    assert not csv_log.log_data.called


def test_independent_fragmented_and_concatenated_streams():
    a, b = adu("01 03 00 10 00 01"), adu("01 03 02 00 2a")
    master = DirectionalFramer("master", .01, MagicMock())
    slave = DirectionalFramer("slave", .01, MagicMock())
    assert master.feed(a[:3], 1) == []
    assert slave.feed(b[:2], 1) == []
    assert [f.data for f in master.feed(a[3:] + a, 1.005)] == [a, a]
    assert [f.data for f in slave.feed(b[2:] + b, 1.005)] == [b, b]


def test_crc_noise_partial_boundary_and_wrong_direction():
    a = adu("01 03 00 10 00 01")
    bad = a[:-1] + bytes([a[-1] ^ 1])
    framer = DirectionalFramer("master", .01, MagicMock())
    frames = framer.feed(bad + a, 1)
    frames += framer.feed(b"", 1.1)
    assert [f.data for f in frames] == [a]
    assert framer.feed(a[:4], 2) == []
    assert framer.feed(b"", 2.1) == []
    assert framer.feed(adu("01 83 02"), 3) == []
    assert framer.flush() == []


@pytest.mark.parametrize("argv", [
    ["-p", "COM1", "--mode", "rs232"],
    ["-p", "COM1", "--mode", "rs232", "--slave-port", "COM1"],
    ["-p", "COM1", "--slave-port", "COM2"],
])
def test_cli_rejects_bad_ports(argv):
    with pytest.raises(SystemExit) as exc:
        parse_args(argv)
    assert exc.value.code == 2


def test_cli_and_windows_alias(monkeypatch):
    args = parse_args(["-p", "COM1", "--mode", "rs232", "--slave-port", "COM2"])
    assert args.mode == "rs232" and args.slave_port == "COM2"
    assert parse_args(["-p", "COM1"]).mode == "rs485"
    monkeypatch.setattr("modbus_sniffer.sniffer_utils.sys.platform", "win32")
    with pytest.raises(ValueError):
        validate_capture_ports("rs232", "COM1", "\\\\.\\com1")


def test_second_port_failure_closes_first():
    first = MagicMock()
    with patch("modbus_sniffer.dual_rx.serial.Serial", side_effect=[first, serial.SerialException("fail")]):
        with pytest.raises(serial.SerialException):
            DualSerialSnooper(MagicMock(), "COM1", "COM2")
    first.close.assert_called_once()


def test_gui_mode_selection_and_reject_duplicate(qtbot):
    app = GUIApp()
    qtbot.addWidget(app)
    app.show()
    assert app.slave_port_input.isHidden()
    app.mode_input.setCurrentIndex(1)
    assert not app.slave_port_input.isHidden()
    assert app.port_label.text() == "Master RX:"
    app.port_input.setCurrentText("COM1")
    app.slave_port_input.setCurrentText("COM1")
    app.start_sniffer()
    assert "distinct" in app.log_window.toPlainText()
    assert app.start_btn.isEnabled()


@pytest.mark.skipif(os.name == "nt", reason="POSIX PTYs require Unix")
def test_real_two_ports_and_csv(tmp_path, monkeypatch):
    import pty
    monkeypatch.chdir(tmp_path)
    master, master_end = pty.openpty()
    slave, slave_end = pty.openpty()
    frames = []
    try:
        log = logging.getLogger("test-dual")
        with DualSerialSnooper(log, os.ttyname(master_end), os.ttyname(slave_end),
                               timeout=0.02, csv_log=True, data_handler=frames.append) as snooper:
            os.write(master, adu("01 03 00 64 00 01"))
            os.write(slave, adu("01 03 02 00 2a"))
            deadline = time.monotonic() + 2
            while len(frames) < 2 and time.monotonic() < deadline:
                snooper.capture_once()
            assert [f["message_type"] for f in frames] == ["request", "response"]
        assert all(not c.is_open for c in snooper.connections.values())
        with next((tmp_path / "csv_logs").glob("*.csv")).open(newline="") as stream:
            assert list(csv.DictReader(stream))[0]["Reg_1_100"] == "42"
    finally:
        for fd in (master, master_end, slave, slave_end):
            os.close(fd)


def test_coalesced_burst_interleaves_in_protocol_order():
    merger, frames, csv_log = decoder()
    for addr in ("10", "20", "30"):
        add(merger, "master", f"01 03 00 {addr} 00 01", 1.0)
    for value in ("01", "02", "03"):
        add(merger, "slave", f"01 03 02 00 {value}", 1.01)
    merger.drain(2)
    assert [f["data_address"] for f in frames] == [16, 16, 32, 32, 48, 48]
    assert [c.args[-1] for c in csv_log.log_data.call_args_list] == [[1], [2], [3]]


def test_raw_only_reads_both_ports_and_does_not_decode():
    a, b = MagicMock(), MagicMock()
    a.in_waiting = b.in_waiting = 2
    a.read.return_value = b"\x01\x03"
    b.read.return_value = b"\x01\x83"
    log = MagicMock()
    with patch("modbus_sniffer.dual_rx.serial.Serial", side_effect=[a, b]):
        with DualSerialSnooper(log, "COM1", "COM2", raw_only=True, csv_log=True) as snooper:
            snooper.capture_once()
            assert snooper.csv_logger is None
    assert ("Raw %s RX data: %s", "master", "01 03") in [c.args for c in log.info.call_args_list]
    assert ("Raw %s RX data: %s", "slave", "01 83") in [c.args for c in log.info.call_args_list]
    a.write.assert_not_called()
    b.write.assert_not_called()


@pytest.mark.skipif(os.name == "nt", reason="POSIX PTYs require Unix")
def test_real_gui_worker_two_ports(qtbot):
    import pty
    master, master_end = pty.openpty()
    slave, slave_end = pty.openpty()
    app = GUIApp()
    qtbot.addWidget(app)
    try:
        app.mode_input.setCurrentIndex(1)
        app.port_input.setCurrentText(os.ttyname(master_end))
        app.slave_port_input.setCurrentText(os.ttyname(slave_end))
        app.timeout_input.setText("20")
        app.start_sniffer()
        qtbot.waitUntil(lambda: "Opening slave RX" in app.log_window.toPlainText(), timeout=2000)
        qtbot.wait(50)
        os.write(master, adu("01 03 00 64 00 01"))
        os.write(slave, adu("01 03 02 00 2a"))
        qtbot.waitUntil(lambda: app.table.rowCount() == 2, timeout=3000)
        assert any(row["message_type"] == "response" and row["data_address"] == 100
                   for row in app.data_dict.values())
        assert not app.mode_input.isEnabled()
    finally:
        if app.sniffer_thread:
            app.stop_sniffer()
        for fd in (master, master_end, slave, slave_end):
            os.close(fd)
    assert app.mode_input.isEnabled() and app.start_btn.isEnabled()


def test_cli_runs_dual_capture_path(monkeypatch):
    from modbus_sniffer import cli
    monkeypatch.setattr("sys.argv", ["modbus-sniffer", "--mode", "rs232", "-p", "COM1", "--slave-port", "COM2"])
    mock_capture = MagicMock()
    mock_capture.capture_once.side_effect = KeyboardInterrupt
    with patch("modbus_sniffer.cli.DualSerialSnooper") as cls, patch("modbus_sniffer.cli.configure_logging"):
        cls.return_value.__enter__.return_value = mock_capture
        with pytest.raises(SystemExit) as exc:
            cli.main()
        assert exc.value.code == 0
    assert cls.call_args.kwargs["port"] == "COM1"
    assert cls.call_args.kwargs["slave_port"] == "COM2"
    mock_capture.capture_once.assert_called_once()


@pytest.mark.parametrize("payload", [
    "00 03 00 10 00 01",  # broadcast cannot read
    "01 03 00 10 00 00",  # zero register count
    "01 10 00 10 00 02 02 00 2a",  # byte count inconsistent
])
def test_invalid_request_shapes_rejected(payload):
    framer = DirectionalFramer("master", .01, MagicMock())
    assert framer.feed(adu(payload), 1) == []
    assert framer.flush() == []
