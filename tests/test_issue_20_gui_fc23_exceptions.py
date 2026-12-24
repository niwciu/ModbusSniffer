"""Regression for actual RTU parser output rendered in Parsed Data (#20)."""
import logging
from unittest.mock import patch

import pytest

from modbus_sniffer.gui import GUIApp
from modbus_sniffer.serial_snooper import SerialSnooper


@pytest.fixture
def capture(qtbot):
    gui = GUIApp()
    qtbot.addWidget(gui)
    logger = logging.Logger("issue20")
    with patch("modbus_sniffer.serial_snooper.serial.Serial"):
        with SerialSnooper(logger, "/dev/mock", parity="N", data_handler=gui.update_parsed_data) as snooper:
            yield gui, snooper


def send(snooper, payload):
    """Send CRC-valid bytes in two chunks, followed by a read timeout."""
    data = bytes.fromhex(payload)
    wire = data + snooper.modbus_parser.calcCRC16(data, len(data)).to_bytes(2, "big")
    snooper.process_data(wire[:3])
    snooper.process_data(wire[3:])
    snooper.process_data(b"")


def table_rows(gui, fc, message_type):
    table = gui.table
    return [
        [table.item(row, col).text() for col in range(table.columnCount())]
        for row in range(table.rowCount())
        if table.item(row, 1).text() == fc and table.item(row, 3).text() == message_type
    ]


def test_fc23_distinct_requests_and_responses_aggregate_only_identical_ranges(capture):
    gui, snooper = capture
    for frame in (
        "01 17 00 10 00 01 00 20 00 01 02 00 64",
        "01 17 02 00 2A",
        "01 17 00 30 00 02 00 40 00 02 04 00 C8 00 C9",
        "01 17 04 00 55 00 56",
        "01 17 00 10 00 01 00 20 00 01 02 00 65",
        "01 17 02 00 2B",
    ):
        send(snooper, frame)

    requests = {row[5]: row[6:10] for row in table_rows(gui, "0x17", "request")}
    assert requests == {
        "R: 0x0010 W: 0x0020": ["R: 1 W: 1", "2", "0x0065", "2"],
        "R: 0x0030 W: 0x0040": ["R: 2 W: 2", "4", "0x00C8, 0x00C9", "1"],
    }
    responses = {row[5]: row[6:10] for row in table_rows(gui, "0x17", "response")}
    assert responses == {
        "0x0010": ["1", "2", "0x002B", "2"],
        "0x0030": ["2", "4", "0x0055, 0x0056", "1"],
    }


@pytest.mark.parametrize("second_request", [
    "01 17 00 10 00 01 00 30 00 01 02 00 64",  # only write address differs
    "01 17 00 10 00 02 00 20 00 01 02 00 64",  # only read quantity differs
    "01 17 00 10 00 01 00 20 00 02 04 00 64 00 65",  # only write quantity differs
])
def test_fc23_key_includes_each_read_write_field(capture, second_request):
    gui, snooper = capture
    send(snooper, "01 17 00 10 00 01 00 20 00 01 02 00 64")
    send(snooper, second_request)
    assert len(table_rows(gui, "0x17", "request")) == 2


def test_fc23_unmatched_or_wrong_quantity_response_does_not_invent_address(capture):
    gui, snooper = capture
    send(snooper, "01 17 02 00 2A")  # no request
    send(snooper, "01 17 00 10 00 02 00 20 00 01 02 00 64")
    send(snooper, "01 17 02 00 2B")  # quantity mismatch
    send(snooper, "01 17 04 00 55 00 56")  # no remaining pending request
    send(snooper, "01 17 00 00 00 01 00 20 00 01 02 00 64")
    send(snooper, "01 17 02 00 2C")  # address zero is valid, not unknown

    rows = {(row[5], row[6]): row[7:10] for row in table_rows(gui, "0x17", "response")}
    assert rows == {
        ("", "1"): ["2", "0x002B", "2"],
        ("", "2"): ["4", "0x0055, 0x0056", "1"],
        ("0x0000", "1"): ["2", "0x002C", "1"],
    }


def test_real_parser_exceptions_display_code_and_separate_occurrences(capture):
    gui, snooper = capture
    for frame in ("01 03 00 60 00 01", "01 83 02", "01 83 03", "01 83 02"):
        send(snooper, frame)
    rows = {row[8]: row[9] for row in table_rows(gui, "0x83", "response")}
    assert rows == {"Exception Code: 0x02": "2", "Exception Code: 0x03": "1"}


def test_normal_register_response_still_matches_addresses(capture):
    gui, snooper = capture
    for frame in ("01 03 00 70 00 01", "01 03 02 01 23",
                  "01 03 00 80 00 01", "01 03 02 04 56"):
        send(snooper, frame)
    assert {row[5]: row[8] for row in table_rows(gui, "0x03", "response")} == {
        "0x0070": "0x0123", "0x0080": "0x0456",
    }
