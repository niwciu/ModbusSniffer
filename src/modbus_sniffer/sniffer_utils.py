import math
import os
import sys

import serial


BAUDRATE_PRESETS = (300, 600, 1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200, 230400, 460800, 921600)
DEFAULT_BAUDRATE = 9600
MAX_BAUDRATE = 2_147_483_647


def validate_baudrate(value):
    """Normalize a positive integer baud rate; actual support is port-specific."""
    text = str(value).strip()
    if not text.isascii() or not text.isdecimal():
        raise ValueError("Baud rate must be a positive whole number.")
    baud = int(text)
    if not 1 <= baud <= MAX_BAUDRATE:
        raise ValueError(f"Baud rate must be between 1 and {MAX_BAUDRATE}.")
    return baud


def validate_timeout_ms(value):
    """Validate an explicit serial read timeout in milliseconds."""
    try:
        timeout = float(value)
    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError("Serial timeout must be a positive number in milliseconds.") from exc
    if not math.isfinite(timeout) or timeout <= 0 or timeout / 1000 == 0:
        raise ValueError("Serial timeout must be a positive number in milliseconds.")
    return timeout


def validate_capture_ports(mode, port, slave_port=None):
    if mode not in ("rs485", "rs232"):
        raise ValueError("Invalid capture mode.")
    if not str(port or "").strip():
        raise ValueError("Select the serial port.")
    if mode == "rs485":
        if slave_port:
            raise ValueError("The slave RX port is only valid in RS232 dual RX mode.")
        return
    if not str(slave_port or "").strip():
        raise ValueError("Select both master RX and slave RX ports.")

    def identity(name):
        name = str(name).strip()
        if sys.platform == "win32":
            return name.removeprefix("\\\\.\\").casefold()
        return os.path.realpath(name)

    if identity(port) == identity(slave_port):
        raise ValueError("Master RX and slave RX must use distinct serial ports.")


def normalize_sniffer_config(
    port,
    baudrate,
    parity_str,
    timeout_input,
    log_to_file=False,
    raw=False,
    raw_only=False,
    daily_file=False,
    csv=False,
    GUI=False,
):
    baudrate = validate_baudrate(baudrate)
    if parity_str == "none":
        parity = serial.PARITY_NONE
    elif parity_str == "even":
        parity = serial.PARITY_EVEN
    else:
        parity = serial.PARITY_ODD

    timeout = (
        calcTimeout(baudrate, parity) if timeout_input is None else validate_timeout_ms(timeout_input) / 1000
    )

    if (raw or raw_only) and (not GUI):
        log_to_file = True

    if csv:
        daily_file = True

    return {
        "port": port,
        "baudrate": baudrate,
        "parity": parity,
        "timeout": timeout,
        "raw_log": raw,
        "raw_only": raw_only,
        "csv_log": csv,
        "daily_file": daily_file,
        "log_to_file": log_to_file,
    }


# --------------------------------------------------------------------------- #
# Calculate the default timeout with the baudrate
# --------------------------------------------------------------------------- #
def calcTimeout(baud, parity=serial.PARITY_NONE):
    """RTU frame boundary timeout in seconds for the configured 8-bit, 1-stop-bit port.

    At speeds up to 19200 baud use 3.5 UART characters (10 bits with no
    parity, 11 with even/odd parity). Above 19200 use the RTU recommendation
    of a fixed 1.75 ms. This is a read timeout, not a slave response deadline.
    """
    baud = validate_baudrate(baud)
    if baud <= 19200:
        bits_per_character = 10 if parity == serial.PARITY_NONE else 11
        return 3.5 * bits_per_character / baud
    return 0.001750
