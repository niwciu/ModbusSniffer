"""
Python modbus sniffer implementation
---------------------------------------------------------------------------

The following is a modbus RTU sniffer program,
made without the use of any modbus-specific library.
"""

import argparse
import signal
import sys
import serial
from modbus_sniffer.sniffer_utils import DEFAULT_BAUDRATE, normalize_sniffer_config, validate_baudrate, validate_timeout_ms
from modbus_sniffer.serial_snooper import SerialSnooper
from modbus_sniffer.dual_rx import DualSerialSnooper
from modbus_sniffer.sniffer_utils import validate_capture_ports
from modbus_sniffer.main_logger import configure_logging


def signal_handler(sig, frame):
    print("\nGoodbye\n")
    sys.exit(0)


def _parse_baudrate(value):
    try:
        return validate_baudrate(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def _parse_timeout_ms(value):
    try:
        return validate_timeout_ms(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError(str(exc)) from exc


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        description="Modbus RTU sniffer that logs decoded frames and optionally raw data."
    )
    parser.add_argument(
        "-p",
        "--port",
        required=True,
        help="Select the serial port; master TX tap in RS232 mode (e.g. COM3, /dev/ttyUSB0).",
    )
    parser.add_argument(
        "--mode", choices=["rs485", "rs232"], default="rs485",
        help="Capture mode: single-port RS485 (default) or dual-port RS232 RX.",
    )
    parser.add_argument(
        "--slave-port", help="Second serial port, tapping slave TX; required in RS232 mode.",
    )
    parser.add_argument(
        "-b",
        "--baudrate",
        type=_parse_baudrate,
        default=DEFAULT_BAUDRATE,
        help="Set a positive integer baud rate (default: 9600; supported rates depend on the serial adapter).",
    )
    parser.add_argument(
        "-r",
        "--parity",
        default="even",
        choices=["none", "even", "odd"],
        help="Select parity: none, even, or odd (default: even).",
    )
    parser.add_argument(
        "-t",
        "--timeout",
        type=_parse_timeout_ms,
        default=None,
        help="Serial read/inter-frame timeout in milliseconds. If not set, an automatic calculation is used.",
    )
    parser.add_argument(
        "-l",
        "--log-to-file",
        action="store_true",
        default=False,
        help="Write console log to a file as well (default: False).",
    )
    parser.add_argument(
        "-R",
        "--raw",
        action="store_true",
        default=False,
        help="Additional logging of raw messages in hex. (implies --log-to-file for CLI app)",
    )
    parser.add_argument(
        "-X",
        "--raw-only",
        action="store_true",
        default=False,
        help="Log only raw traffic in hex, skip decode (implies --log-to-file for CLI app).",
    )
    parser.add_argument(
        "-D",
        "--daily-file",
        action="store_true",
        default=False,
        help="Rotate logs daily at midnight (default: False).",
    )
    parser.add_argument(
        "-C",
        "--csv",
        action="store_true",
        default=False,
        help="Log decoded register data to a CSV file (implies daily rotation).",
    )

    args = parser.parse_args(argv)
    try:
        validate_capture_ports(args.mode, args.port, args.slave_port)
    except ValueError as exc:
        parser.error(str(exc))
    return args


def main():
    # Initialize Ctrl+C handler
    signal.signal(signal.SIGINT, signal_handler)

    args = parse_args()

    sniffer_config = normalize_sniffer_config(
        port=args.port,
        baudrate=args.baudrate,
        parity_str=args.parity,
        timeout_input=args.timeout,
        log_to_file=args.log_to_file or args.raw or args.raw_only,
        raw=args.raw,
        raw_only=args.raw_only,
        daily_file=args.daily_file,
        csv=args.csv,
    )

    try:
        log = configure_logging(
            log_to_file=sniffer_config["log_to_file"],
            daily_file=sniffer_config["daily_file"],
            output_dir="./logs",
        )
    except OSError as exc:
        print(f"Cannot create log file: {exc}", file=sys.stderr)
        sys.exit(1)

    dual = args.mode == "rs232"
    port_options = {"slave_port": args.slave_port} if dual else {}
    snooper_class = DualSerialSnooper if dual else SerialSnooper
    try:
        with snooper_class(
            main_logger=log,
            port=sniffer_config["port"],
            baud=sniffer_config["baudrate"],
            parity=sniffer_config["parity"],
            timeout=sniffer_config["timeout"],
            raw_log=sniffer_config["raw_log"],
            raw_only=sniffer_config["raw_only"],
            csv_log=sniffer_config["csv_log"],
            daily_file=sniffer_config["daily_file"],
            **port_options,
        ) as sniffer:
            while True:
                if dual:
                    sniffer.capture_once()
                else:
                    data = sniffer.read_raw()
                    sniffer.process_data(data)

    except KeyboardInterrupt:
        signal_handler(signal.SIGINT, None)
    except (serial.SerialException, ValueError, OSError) as exc:
        log.error(f"Serial capture failed on {sniffer_config['port']} at {sniffer_config['baudrate']} baud: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()
