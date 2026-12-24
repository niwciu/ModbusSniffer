"""Both capture log formats must use the same writable base directory."""
import csv
import logging
import sys
from pathlib import Path
from unittest.mock import patch

import pytest

from modbus_sniffer import cli
from modbus_sniffer.gui import GUIApp, SnifferWorker
from modbus_sniffer.log_paths import resolve_log_directory
from modbus_sniffer.main_logger import configure_logging
from modbus_sniffer.serial_snooper import SerialSnooper


@pytest.fixture
def isolated_locations(tmp_path, monkeypatch):
    binary_dir = tmp_path / "portable application"
    work_dir = tmp_path / "different working directory"
    binary_dir.mkdir()
    work_dir.mkdir()
    monkeypatch.chdir(work_dir)
    monkeypatch.setattr(sys, "executable", str(binary_dir / "ModbusSniffer"))
    return binary_dir, work_dir


def adu(payload):
    data = bytes.fromhex(payload)
    crc = 0xFFFF
    for value in data:
        crc ^= value
        for _ in range(8):
            crc = (crc >> 1) ^ 0xA001 if crc & 1 else crc >> 1
    return data + crc.to_bytes(2, "little")


def close_handlers(log):
    for handler in list(log.handlers):
        log.removeHandler(handler)
        handler.close()


@pytest.mark.parametrize("frozen", [False, True])
def test_capture_writes_both_formats_in_one_base(isolated_locations, monkeypatch, frozen):
    binary_dir, work_dir = isolated_locations
    monkeypatch.setattr(sys, "frozen", frozen, raising=False)
    base, other = (binary_dir, work_dir) if frozen else (work_dir, binary_dir)

    log = configure_logging(log_to_file=True, daily_file=True)
    try:
        with patch("modbus_sniffer.serial_snooper.serial.Serial"):
            with SerialSnooper(log, "test-port", csv_log=True, daily_file=True) as snooper:
                for payload in ("01 03 00 64 00 01", "01 03 02 00 2a"):
                    snooper.process_data(adu(payload))
                    snooper.process_data(b"")

        log_file, = (base / "logs").glob("*.log")
        csv_file, = (base / "csv_logs").glob("*.csv")
        assert "Master" in log_file.read_text() and "Slave" in log_file.read_text()
        with csv_file.open(newline="") as stream:
            assert list(csv.DictReader(stream))[0]["Reg_1_100"] == "42"
        assert not (other / "logs").exists() and not (other / "csv_logs").exists()
    finally:
        close_handlers(log)


@pytest.mark.parametrize("frozen", [False, True])
def test_explicit_absolute_destination_preserved(isolated_locations, tmp_path, monkeypatch, frozen):
    monkeypatch.setattr(sys, "frozen", frozen, raising=False)
    dest = tmp_path / "custom logs"
    assert resolve_log_directory(dest) == dest
    log = configure_logging(log_to_file=True, output_dir=dest)
    try:
        assert Path(next(h.baseFilename for h in log.handlers if isinstance(h, logging.FileHandler))).parent == dest
    finally:
        close_handlers(log)


def test_gui_reports_unwritable_log_destination(qtbot):
    window = GUIApp()
    qtbot.addWidget(window)
    window.port_input.setCurrentText("test-port")
    window.log_to_file_checkbox.setChecked(True)
    with patch("modbus_sniffer.gui.SnifferWorker", side_effect=PermissionError("read-only storage")):
        window.start_sniffer()
    assert window.start_btn.isEnabled() and not window.stop_btn.isEnabled()
    assert "Cannot create log file" in window.log_window.toPlainText()


def test_cli_reports_unwritable_log_destination(monkeypatch, capsys):
    monkeypatch.setattr(sys, "argv", ["modbus-sniffer", "-p", "test-port", "-l"])
    with patch("modbus_sniffer.cli.configure_logging", side_effect=PermissionError("read-only storage")):
        with pytest.raises(SystemExit) as exc_info:
            cli.main()
    assert exc_info.value.code == 1
    assert "Cannot create log file" in capsys.readouterr().err


def test_gui_worker_writes_both_formats_beside_executable(isolated_locations, monkeypatch):
    binary_dir, work_dir = isolated_locations
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    worker = SnifferWorker("test-port", 9600, "E", 0.005, True, True, False, False, True)
    frames = iter([adu("01 03 00 64 00 01"), b"", adu("01 03 02 00 2a"), b""])

    def read(_size):
        try:
            return next(frames)
        except StopIteration:
            worker.running = False
            return b""

    try:
        with patch("modbus_sniffer.serial_snooper.serial.Serial") as port:
            port.return_value.read.side_effect = read
            worker.run()
        assert "Slave" in next((binary_dir / "logs").glob("*.log")).read_text()
        with next((binary_dir / "csv_logs").glob("*.csv")).open(newline="") as stream:
            assert list(csv.DictReader(stream))[0]["Reg_1_100"] == "42"
        assert not (work_dir / "logs").exists() and not (work_dir / "csv_logs").exists()
    finally:
        close_handlers(worker.log)
