# Command-line interface (CLI)

After [installation](installation.md), run `modbus-sniffer --help`.
Supply the serial port and match the actual bus settings. Stop with Ctrl+C.

| Option | Meaning |
| --- | --- |
| `-p, --port PORT` | Required serial port (master TX tap in RS232 mode) |
| `--mode rs485\|rs232` | Single RX RS485 (default) or dual RX RS232 |
| `--slave-port PORT` | Second RX port tapping slave TX; required in RS232 mode |
| `-b, --baudrate RATE` | Positive whole number, default 9600; adapter/driver dependent |
| `-r, --parity` | none, even (CLI default), odd |
| `-t, --timeout MS` | Positive finite read timeout in milliseconds; omit for Auto |
| `-l, --log-to-file` | Save text log as well as print it |
| `-R, --raw` | Include raw hexadecimal frame data; enables text-file logging in CLI |
| `-X, --raw-only` | Log raw received bytes without decoding; enables text-file logging in CLI |
| `-D, --daily-file` | Rotate enabled text logs at midnight, keeping up to 7 backups |
| `-C, --csv` | Export decoded register data to CSV; enables daily rotation |
| `-h, --help` | Show available options |

The port always uses 8 data bits, configured parity and 1 stop bit. Auto
timeout is calculated as described in [serial configuration](gui.md#serial-settings).

## Examples

```bash
modbus-sniffer -p /dev/ttyUSB0 -b 4800 -r even
modbus-sniffer -p /dev/ttyUSB0 -b 4800 -r even -t 8.02 --log-to-file --csv
modbus-sniffer -p COM3 -b 14400 -r none --raw
modbus-sniffer -p COM3 -b 9600 -r even --raw-only
modbus-sniffer --mode rs232 -p /dev/ttyUSB0 --slave-port /dev/ttyUSB1 -b 9600 -r even --csv --log-to-file
```

These examples require a suitable port; replace it with your actual device.
An unsupported custom rate or serial-open failure produces an error and a
nonzero exit code. Raw-only mode does not produce decoded register records.

In RS232 mode, use distinct receive-only ports tapping master TX and slave TX
on the same link. Both ports share serial parameters. There is one decoded
log and CSV stream; raw output identifies the source direction.

## Output and file locations

Console logs show timestamps, request/response messages and warnings.
Both GUI and CLI use the same base directory for text and CSV capture files:

- **Portable executable:** beside the actual executable (independent of the working directory).
- **Python/PyPI/source installation:** the current working directory, never the installed package directory.

Text logs use `logs/log_YYYY-MM-DD_HH-MM-SS.log`. Daily rotation keeps seven
backups. CSV logs use `csv_logs/log_YYYY-MM-DD_HH-MM-SS.csv` in the same base,
with timestamp, slave ID, operation and dynamically
created `Reg_<slave>_<address>` columns. Empty cells mean no value recorded
for that operation. Register values are unsigned decimal raw values; interpret
scaling, signedness and multi-register byte/word order using the device's map.
CSV rotates on the next recorded event after the date changes. Do not expect
decoded CSV data in raw-only mode. There is no CLI switch to choose a custom
output path or filename.
