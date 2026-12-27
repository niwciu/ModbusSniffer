# ModbusSniffer

![ModbusSniffer logo](img/icon-4.png){ width="100" }

ModbusSniffer is a cross-platform, open-source analyzer for existing Modbus RTU
traffic. Use it to diagnose serial communication between controllers, HMIs and
field devices without sending requests.

[Download the latest release](https://github.com/niwciu/ModbusSniffer/releases){ .md-button .md-button--primary }
[Install from PyPI](installation.md){ .md-button }

![GUI log view with sample transactions](img/gui-logs.png)

## Get started

1. Connect a passive tap or correctly configured listen-only serial adapter.
2. Choose the [installation method](installation.md) for Windows or Linux.
3. Select the port, baud rate and parity used by the monitored devices.
4. Start capture in the [GUI](gui.md) or use the [CLI](cli.md).

## Capabilities

- Decode Modbus RTU requests, responses and exceptions for common function codes.
- Capture from one RS485 RX port or two RX ports on one RS232 link.
- See chronological messages in **Logs** and grouped frames in **Parsed Data**.
- Configure serial parameters, including custom baud rates and inter-frame timeout.
- Save text logs, optional raw hexadecimal data and decoded register CSV data.
- Integrate the parser and serial capture with Python via the [API](api.md).

Filtering, sorting, search and Modbus TCP are not implemented. See the
[contributor guide](CONTRIBUTING.md) for the roadmap.

## Learn more

- [Installation and troubleshooting](installation.md)
- [Graphical interface](gui.md)
- [Command-line usage](cli.md)
- [How capture and decoding work](architecture.md)
- [FAQ and limitations](faq.md)
- [Python API examples](api.md)

The official website is rebuilt from tagged release source; a private preview may contain unreleased changes. Check the
[latest release](https://github.com/niwciu/ModbusSniffer/releases) for the public
version and [change history](CHANGELOG.md) for details.

[Repository](https://github.com/niwciu/ModbusSniffer) ·
[Report a problem](https://github.com/niwciu/ModbusSniffer/issues) ·
[MIT license](https://github.com/niwciu/ModbusSniffer/blob/main/LICENSE)
