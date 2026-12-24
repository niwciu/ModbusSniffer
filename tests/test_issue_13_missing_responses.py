"""Regression tests for GitHub issue #13: requests without decoded responses."""

import csv
from unittest.mock import Mock, patch

import pytest

from modbus_sniffer.csv_logger import CSVLogger
from modbus_sniffer.gui import GUIApp, SnifferWorker
from modbus_sniffer.modbus_parser_new import ModbusParser
from modbus_sniffer.serial_snooper import SerialSnooper


def adu(payload):
    """Independent Modbus RTU CRC implementation (wire order: low byte first)."""
    data = bytes.fromhex(payload)
    crc = 0xFFFF
    for value in data:
        crc ^= value
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return data + crc.to_bytes(2, "little")


def capture(snooper, *payloads):
    for payload in payloads:
        for value in adu(payload):
            snooper.process_data(bytes([value]))
        snooper.process_data(b"")  # a serial read timeout / frame boundary


# FC03 samples reconstructed from the decoded log in issue #13.
ISSUE_13_FRAMES = [
    "01 03 01 46 00 01",
    "01 03 02 00 46",
    "01 03 01 4b 00 01",
    "01 03 02 00 2b",
    "01 03 01 55 00 01",
    "01 03 02 00 46",
    "01 03 01 3b 00 01",
    "01 03 02 00 02",
]


def test_issue_13_capture_logs_all_responses():
    frames = []
    with patch("modbus_sniffer.serial_snooper.serial.Serial") as serial:
        snooper = SerialSnooper(Mock(), "loop", parity="E", data_handler=frames.append)
        capture(snooper, *ISSUE_13_FRAMES)
    assert serial.call_args.kwargs["parity"] == "E"
    assert [f["message_type"] for f in frames] == ["request", "response"] * 4
    assert [f["data"] for f in frames[1::2]] == [[70], [43], [70], [2]]
    assert [f["data_address"] for f in frames[1::2]] == [326, 331, 341, 315]


@pytest.mark.parametrize(
    "req,resp",
    [
        ("01 01 00 0a 00 08", "01 01 01 ab"),
        ("01 02 00 0a 00 08", "01 02 01 ab"),
        ("01 03 00 0a 00 01", "01 03 02 00 ab"),
        ("01 04 00 0a 00 01", "01 04 02 00 ab"),
        ("01 05 00 0a ff 00", "01 05 00 0a ff 00"),
        ("01 06 00 0a 00 ab", "01 06 00 0a 00 ab"),
        ("01 0f 00 0a 00 08 01 ab", "01 0f 00 0a 00 08"),
        ("01 10 00 0a 00 01 02 00 ab", "01 10 00 0a 00 01"),
        ("01 17 00 0a 00 01 00 10 00 01 02 00 ab", "01 17 02 00 ab"),
    ],
)
def test_supported_function_pairs_across_timeouts(req, resp):
    frames = []
    with patch("modbus_sniffer.serial_snooper.serial.Serial"):
        snooper = SerialSnooper(Mock(), "loop", parity="N", data_handler=frames.append)
        capture(snooper, req, resp)
    assert [f["message_type"] for f in frames] == ["request", "response"]
    assert not snooper.modbus_parser.pendingRequests


def test_missed_response_does_not_drop_next_request_or_misaddress_csv():
    frames = []
    csv = Mock()
    parser = ModbusParser(Mock(), csv, on_parsed=frames.append)
    for payload in ("01 03 00 01 00 01", "01 03 00 02 00 01", "01 03 02 00 ab"):
        parser.decodeModbus(adu(payload))
    assert [f["message_type"] for f in frames] == ["request", "request", "response"]
    csv.log_data.assert_called_once()
    assert csv.log_data.call_args.args[1:] == (1, "READ", 2, 1, [171])
    assert not parser.pendingRequests


@pytest.mark.parametrize(
    "response", ["01 01 01 ab", "01 02 01 ab", "01 03 02 00 ab", "01 04 02 00 ab", "01 0f 00 0a 00 08", "01 10 00 0a 00 01", "01 17 02 00 ab"]
)
def test_capture_started_with_response(response):
    frames = []
    parser = ModbusParser(Mock(), None, on_parsed=frames.append)
    assert parser.decodeModbus(adu(response)) == b""
    assert [f["message_type"] for f in frames] == ["response"]


def test_bad_crc_does_not_consume_pending_request():
    frames = []
    parser = ModbusParser(Mock(), None, on_parsed=frames.append)
    parser.decodeModbus(adu("01 03 00 01 00 01"))
    response = adu("01 03 02 00 ab")
    parser.decodeModbus(response[:-1] + bytes([response[-1] ^ 0x01]))
    assert (1, 3) in parser.pendingRequests
    parser.decodeModbus(response)
    assert [f["message_type"] for f in frames] == ["request", "response"]
    assert not parser.pendingRequests


def test_exception_clears_transaction():
    frames = []
    parser = ModbusParser(Mock(), None, on_parsed=frames.append)
    parser.decodeModbus(adu("01 03 00 01 00 01"))
    parser.decodeModbus(adu("01 83 02"))
    assert not parser.pendingRequests
    assert frames[-1]["exception_code"] == 2


def test_different_write_is_not_an_echo_and_broadcast_never_expects_response():
    frames = []
    parser = ModbusParser(Mock(), None, on_parsed=frames.append)
    for payload in ("01 06 00 01 00 01", "01 06 00 02 00 02", "01 06 00 02 00 02", "00 06 00 01 00 01", "00 06 00 01 00 01"):
        parser.decodeModbus(adu(payload))
    assert [f["message_type"] for f in frames] == ["request", "request", "response", "request", "request"]
    assert not parser.pendingRequests


def test_concatenated_request_and_response():
    frames = []
    parser = ModbusParser(Mock(), None, on_parsed=frames.append)
    parser.decodeModbus(adu("01 03 00 01 00 01") + adu("01 03 02 00 ab"))
    assert [f["message_type"] for f in frames] == ["request", "response"]


def test_gui_worker_logs_responses_and_does_not_mark_valid_pairs_red(qtbot):
    app = GUIApp()
    qtbot.addWidget(app)
    worker = SnifferWorker("loop", 9600, "E", 0.00375, False, False, False, False, False)
    worker.log_signal.connect(app.update_log_window)
    worker.parsed_data_signal.connect(app.update_parsed_data)
    reads = []
    for payload in ISSUE_13_FRAMES:
        reads.extend(bytes([value]) for value in adu(payload))
        reads.append(b"")

    def read(_size):
        value = reads.pop(0)
        if not reads:
            worker.running = False
        return value

    with patch("modbus_sniffer.serial_snooper.serial.Serial") as serial:
        serial.return_value.read.side_effect = read
        worker.run()
    assert app.last_master == "answered"
    assert app.log_window.toPlainText().count("Slave") == 4
    assert app.pastel_red.lower() not in app.log_window.toHtml().lower()
    assert app.table.rowCount() == 8


def test_csv_contains_decoded_registers_at_correct_addresses(tmp_path):
    logger = CSVLogger(enable_csv=True, output_dir=str(tmp_path))
    parser = ModbusParser(Mock(), logger)
    for payload in ISSUE_13_FRAMES:
        parser.decodeModbus(adu(payload))
    logger.close()
    with next(tmp_path.glob("*.csv")).open(newline="") as handle:
        rows = list(csv.DictReader(handle))
    assert len(rows) == 4
    assert [rows[i][f"Reg_1_{addr}"] for i, addr in enumerate((326, 331, 341, 315))] == ["70", "43", "70", "2"]
