# Questions and troubleshooting

**Does every USB-to-RS485 adapter work?**  
Use an adapter exposing a serial port and supporting the bus speed, framing and
listen-only wiring. Driver and electrical compatibility are not guaranteed.

**Can I sniff an RS232 link with separate TX/RX lines?**
Yes. Select RS232 (dual RX) mode and tap master TX and slave TX using two
receive-only adapters on the same connection. See the [GUI guide](gui.md).

**Does ModbusSniffer send data?**  
No Modbus requests are transmitted by the application. Using a live bus still
requires a correctly configured passive connection. See [limitations](architecture.md).

**Why do I see raw bytes but no decoded response?**  
Verify baud, parity, framing, timing and CRC. A pink master line only indicates a
previous request without a decoded response. It is not proof of a missing slave.

**Can I filter, sort or search the table?**  
Not currently. Parsed Data aggregates records; use text/CSV logs for offline analysis.

**Why does the same row show changing values?**  
Identical frame identities aggregate occurrences and display the latest cached
timestamp/data, not the entire history. Logs are the chronological view.

**Can I specify a CSV path or use Modbus TCP?**  
No. See [CLI file locations](cli.md#output-and-file-locations) for the current
behavior. ModbusSniffer is a Modbus RTU analyzer only.

**How can I report a bug?**  
See [installation troubleshooting](installation.md#troubleshooting), then use
[GitHub Issues](https://github.com/niwciu/ModbusSniffer/issues) with a sanitized
reproduction.
