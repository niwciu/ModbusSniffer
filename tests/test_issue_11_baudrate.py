"""Issue #11: configurable baud rates, input validation and RTU timing."""

from unittest.mock import Mock, patch
import math

import pytest
import serial
from PyQt6.QtWidgets import QComboBox

from modbus_sniffer.cli import main, parse_args
from modbus_sniffer.gui import GUIApp
from modbus_sniffer.serial_snooper import SerialSnooper
from modbus_sniffer.sniffer_utils import (
    BAUDRATE_PRESETS,
    DEFAULT_BAUDRATE,
    MAX_BAUDRATE,
    calcTimeout,
    normalize_sniffer_config,
    validate_baudrate,
    validate_timeout_ms,
)


@pytest.mark.parametrize("baud", [*BAUDRATE_PRESETS, 14400, 500000, 1000000])
def test_gui_cli_config_and_serial_accept_supported_positive_values(baud):
    args = parse_args(["-p", "loop", "-b", str(baud), "-r", "even"])
    config = normalize_sniffer_config("loop", str(baud), args.parity, None)
    assert args.baudrate == config["baudrate"] == baud
    if baud <= 19200:
        assert config["timeout"] == pytest.approx(3.5 * 11 / baud)
    else:
        assert config["timeout"] == pytest.approx(0.00175)
    with patch("modbus_sniffer.serial_snooper.serial.Serial") as port:
        with SerialSnooper(Mock(), port="loop", baud=config["baudrate"], parity=config["parity"], timeout=config["timeout"]):
            pass
        assert port.call_args.kwargs["baudrate"] == baud
        assert port.call_args.kwargs["timeout"] == config["timeout"]


@pytest.mark.parametrize("value", ["", "0", "-1", "1.5", "9,600", "abc", "1e3", str(MAX_BAUDRATE + 1), "NaN"])
def test_invalid_baud_rate_rejected_by_cli_and_config(value):
    with pytest.raises(ValueError, match="Baud rate"):
        normalize_sniffer_config("loop", value, "none", None)
    with pytest.raises(SystemExit) as exc:
        parse_args(["-p", "loop", "-b", value])
    assert exc.value.code == 2


@pytest.mark.parametrize("value", [True, 1.5, None])
def test_baudrate_rejects_non_integer_api_values(value):
    with pytest.raises(ValueError):
        validate_baudrate(value)


@pytest.mark.parametrize("parity,bits", [(serial.PARITY_NONE, 10), (serial.PARITY_EVEN, 11), (serial.PARITY_ODD, 11)])
@pytest.mark.parametrize("baud", [300, 600, 1200, 2400, 4800, 9600, 14400, 19200, 19201, 115200])
def test_rtu_timeout_boundary_and_parity(baud, parity, bits):
    expected = 3.5 * bits / baud if baud <= 19200 else 0.00175
    assert calcTimeout(baud, parity) == pytest.approx(expected)


@pytest.mark.parametrize("value", ["", "0", "-1", "nan", "inf", "-inf", "oops", math.inf])
def test_invalid_explicit_timeout(value):
    with pytest.raises(ValueError, match="Serial timeout"):
        validate_timeout_ms(value)
    with pytest.raises(SystemExit) as exc:
        parse_args(["-p", "loop", "-t", str(value)])
    assert exc.value.code == 2


def test_fractional_manual_timeout_ms_and_cli_help(capsys):
    args = parse_args(["-p", "loop", "-b", "4800", "-t", "8.02"])
    config = normalize_sniffer_config("loop", args.baudrate, args.parity, args.timeout)
    assert config["timeout"] == pytest.approx(0.00802)
    with pytest.raises(SystemExit):
        parse_args(["-h"])
    assert "milliseconds" in capsys.readouterr().out


def test_gui_presets_editable_and_default(qtbot):
    app = GUIApp()
    qtbot.addWidget(app)
    combo = app.baudrate_input
    assert combo.isEditable()
    assert combo.insertPolicy() == QComboBox.InsertPolicy.NoInsert
    assert [int(combo.itemText(i)) for i in range(combo.count())] == list(BAUDRATE_PRESETS)
    assert combo.currentText() == str(DEFAULT_BAUDRATE) == "9600"
    assert combo.findText("4800") >= 0


@pytest.mark.parametrize("value", ["4800", "14400", "500000"])
def test_gui_passes_custom_and_preset_rate_to_worker(qtbot, value):
    app = GUIApp()
    qtbot.addWidget(app)
    app.port_input.setEditText("COM1")
    app.baudrate_input.setEditText(value)
    app.parity_input.setCurrentText("even")
    with patch("modbus_sniffer.gui.SnifferWorker") as worker:
        app.start_sniffer()
        assert worker.call_args.kwargs["baudrate"] == int(value)
        assert worker.call_args.kwargs["timeout"] == pytest.approx(calcTimeout(int(value), serial.PARITY_EVEN))
        assert not app.start_btn.isEnabled()
        assert app.stop_btn.isEnabled()


@pytest.mark.parametrize("baud,timeout,error", [("", "", "Baud rate"), ("0", "", "Baud rate"), ("abc", "", "Baud rate"), ("4800", "0", "Serial timeout"), ("4800", "nan", "Serial timeout")])
def test_gui_rejects_invalid_input_without_starting_worker(qtbot, baud, timeout, error):
    app = GUIApp()
    qtbot.addWidget(app)
    app.port_input.setEditText("COM1")
    app.baudrate_input.setEditText(baud)
    app.timeout_input.setText(timeout)
    with patch("modbus_sniffer.gui.SnifferWorker") as worker:
        app.start_sniffer()
        worker.assert_not_called()
    assert error in app.log_window.toPlainText()
    assert app.start_btn.isEnabled()
    assert not app.stop_btn.isEnabled()


def test_gui_driver_rejection_restores_controls_and_logs_port_and_rate(qtbot):
    app = GUIApp()
    qtbot.addWidget(app)
    app.port_input.setEditText("COM1")
    app.baudrate_input.setEditText("14400")
    with patch("modbus_sniffer.serial_snooper.serial.Serial", side_effect=serial.SerialException("unsupported speed")):
        app.start_sniffer()
        qtbot.waitUntil(lambda: app.start_btn.isEnabled(), timeout=3000)
        app.sniffer_thread.wait()
    assert not app.stop_btn.isEnabled()
    assert "COM1 at 14400 baud" in app.log_window.toPlainText()
    assert "unsupported speed" in app.log_window.toPlainText()


def test_cli_driver_rejection_returns_nonzero(monkeypatch, capsys):
    monkeypatch.setattr("sys.argv", ["modbus-sniffer", "-p", "COM1", "-b", "14400"])
    with patch("modbus_sniffer.serial_snooper.serial.Serial", side_effect=serial.SerialException("unsupported speed")), pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 1
    assert "COM1 at 14400 baud" in capsys.readouterr().err
