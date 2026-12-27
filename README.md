# ModbusSniffer

A lightweight, open-source Modbus RTU traffic analyzer for Linux and Windows.
Monitor existing Modbus RTU serial communication, decode requests and responses, and
inspect live logs or aggregate parsed frames using the PyQt6 GUI or CLI.

[![GitHub release](https://img.shields.io/github/v/release/niwciu/ModbusSniffer)](https://github.com/niwciu/ModbusSniffer/releases)
[![PyPI](https://img.shields.io/pypi/v/modbus-sniffer)](https://pypi.org/project/modbus-sniffer/)
[![CI](https://github.com/niwciu/ModbusSniffer/actions/workflows/ci.yml/badge.svg?branch=develop)](https://github.com/niwciu/ModbusSniffer/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://github.com/niwciu/ModbusSniffer/blob/v1.1.1/LICENSE)

**Documentation:** [English](https://niwciu.github.io/ModbusSniffer/) |
[Polski](https://niwciu.github.io/ModbusSniffer/pl/)

![ModbusSniffer GUI showing decoded RTU transactions](https://raw.githubusercontent.com/niwciu/ModbusSniffer/v1.1.1/docs/img/gui-logs.png)

## Features

- Passive serial capture and CRC-validated Modbus RTU decoding.
- Development branch: optional RS232 dual RX capture of one link with separate master and slave transmit lines. Released v1.1.1 retains single-port capture.
- GUI log view with transaction colors and a parsed-data table with occurrence counts.
- CLI with configurable port, baud rate, parity and inter-frame timeout.
- Decoded logs, optional raw hexadecimal logging and register CSV export.
- Preset and custom baud rates (adapter and driver support required).
- Function codes 01, 02, 03, 04, 05, 06, 15, 16, 23 and Modbus exceptions.

The application does not transmit Modbus requests. Use a properly configured
listen-only adapter or passive tap; electrical loading and wiring still matter.

## Install and run

**Option 1:** Download and extract the desktop executable from
[GitHub Releases](https://github.com/niwciu/ModbusSniffer/releases).

**Option 2:** Install the Python package in a virtual environment. Python 3.12
is recommended; development CI also verifies Python 3.10 compatibility.
See [installation and troubleshooting](https://niwciu.github.io/ModbusSniffer/installation/)
for OS-specific setup and permissions.

```bash
python -m pip install modbus-sniffer
modbus-sniffer-gui
modbus-sniffer --help
```

Example CLI capture (replace the port and serial settings with those of your bus):

```bash
modbus-sniffer -p /dev/ttyUSB0 -b 115200 -r none
```

The PyPI package, GitHub Release and published website track released versions;
the `develop` branch contains newer, unreleased changes. If you are browsing a
development checkout, see the [documentation sources](https://github.com/niwciu/ModbusSniffer/tree/main/docs) and
[CHANGELOG](https://github.com/niwciu/ModbusSniffer/blob/main/CHANGELOG.md) for what is not yet released.

## Contributing and support

Read [CONTRIBUTING.md](https://github.com/niwciu/ModbusSniffer/blob/main/CONTRIBUTING.md) for source installation, tests, builds and
the release workflow. Report bugs or suggest features via
[GitHub Issues](https://github.com/niwciu/ModbusSniffer/issues).

MIT licensed; see [LICENSE](https://github.com/niwciu/ModbusSniffer/blob/v1.1.1/LICENSE). Based on
[BADAndrea/ModbusSniffer](https://github.com/BADAndrea/ModbusSniffer), maintained
by [niwciu](https://github.com/niwciu).
