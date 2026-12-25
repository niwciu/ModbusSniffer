# Python API

These examples use the actual package modules and run after
`python -m pip install .` or installation from PyPI. Interfaces in the
development branch may differ from earlier releases.

## ModbusParser

`ModbusParser(main_logger, csv_logger, raw_log=False, trashdata=False,
on_parsed=None)` maintains transaction state. `decodeModbus(data)` processes
bytes and returns any remaining bytes. Supply a logger and optional CSV logger;
`on_parsed` receives decoded dictionaries. Use the same parser across reads.

The following example uses two synthetic, CRC-valid frames and no hardware:

```python
import logging
from modbus_sniffer.modbus_parser_new import ModbusParser

frames = []
parser = ModbusParser(logging.getLogger("example"), None, on_parsed=frames.append)

def rtu(payload):
    return payload + parser.calcCRC16(payload, len(payload)).to_bytes(2, "big")

request = rtu(bytes.fromhex("01 03 00 18 00 01"))
response = rtu(bytes.fromhex("01 03 02 00 2A"))

parser.decodeModbus(request)
parser.decodeModbus(response)
assert len(frames) == 2
assert frames[1]["data_address"] == 24
assert frames[1]["data"] == [42]
print(frames[1])
```

`calcCRC16(data, size)` is the parser's CRC helper (its integer maps to the
wire-order two bytes as shown). It is not a standalone standard numeric
CRC API. The parser validates frames internally.

### Parsed dictionary

Common fields: `timestamp`, `slave_id`, `function`, `function_name`,
`message_type`, `direction`, `data_address`, `data_qty`, `byte_cnt`,
`data` and `exception_code`. Fields not applicable to a particular function
can be empty. FC23 uses `read_address`, `read_quantity`, `write_address`,
`write_quantity`. FC23 requests expose the data byte count as `byte_cnt` (legacy alias `byte_count`). A matched FC23 response exposes the read address and returned register count; the address is empty when unmatched.
The actual data representation is function-dependent (bits, bytes or words).

## SerialSnooper

The constructor opens the port. `read_raw(n=1)` reads bytes;
`process_data(data)` feeds the capture (empty data triggers timeout handling);
`close()` releases the port and CSV logger. Use it as a context manager.
The callback `data_handler` receives decoded frames.

```python
import serial
from modbus_sniffer.main_logger import configure_logging
from modbus_sniffer.serial_snooper import SerialSnooper
from modbus_sniffer.sniffer_utils import calcTimeout

logger = configure_logging(log_to_file=False)
with SerialSnooper(
    main_logger=logger, port="/dev/ttyUSB0", baud=9600,
    parity=serial.PARITY_EVEN, timeout=calcTimeout(9600, serial.PARITY_EVEN),
    data_handler=print,
) as sniffer:
    try:
        while True:
            sniffer.process_data(sniffer.read_raw())
    except KeyboardInterrupt:
        pass
```

This example requires a real serial port; replace it with a listen-only port
matching your bus. The API's `timeout` is in seconds; GUI and CLI accept
milliseconds.

## Configuration and logging

`normalize_sniffer_config(port, baudrate, parity_str, timeout_input, ...)`
normalizes GUI/CLI input. `timeout_input` is milliseconds or None for Auto;
the returned `timeout` is seconds.

```python
from modbus_sniffer.sniffer_utils import normalize_sniffer_config

config = normalize_sniffer_config("/dev/ttyUSB0", "4800", "even", None)
assert abs(config["timeout"] - 0.008020833333333333) < 1e-12
print(config)
```

`configure_logging(log_to_file=True, daily_file=False, gui_callback=None,
output_dir="logs")` configures the shared Python logger. Relative output paths use
the executable directory for a portable binary or the working directory for Python;
absolute output paths supplied by API callers are preserved.
`CSVLogger(enable_csv=False, daily_file=False, output_dir=".",
base_filename="modbus_data")` writes decoded records via
`log_data(timestamp, slave_id, operation, start_register, quantity, register_values)`.
Close it with `close()`.

```python
from datetime import datetime
from tempfile import TemporaryDirectory
from modbus_sniffer.csv_logger import CSVLogger

with TemporaryDirectory() as output:
    csv_logger = CSVLogger(enable_csv=True, output_dir=output)
    try:
        csv_logger.log_data(datetime.now().isoformat(), 1, "READ", 24, 1, [42])
    finally:
        csv_logger.close()
```

For file formats and capture limitations see [CLI](cli.md) and
[architecture](architecture.md).


For separate master/slave RX ports, use `modbus_sniffer.dual_rx.DualSerialSnooper` with `port` (master TX tap) and `slave_port` (slave TX tap), both with common serial settings. Use it as a context manager and call `capture_once()` in the capture loop; it polls both ports and invokes the same parsed-data callback. See [RS232 architecture](architecture.md).
