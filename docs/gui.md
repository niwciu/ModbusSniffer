# Graphical user interface

Start `modbus-sniffer-gui` or the downloaded GUI executable.

![Logs with sample decoded transactions](img/gui-logs.png)

*Actual application screenshot using synthetic test traffic.*

## Serial settings

| Control | Description |
| --- | --- |
| Mode | RS485 (single RX, default) or RS232 (dual RX). |
| Port / Master RX | Select or type the port; master TX tap in RS232 mode. |
| Slave RX | Second, distinct port visible only in RS232 mode (slave TX tap). |
| Baudrate | Default 9600. Choose a preset or type a custom positive integer. |
| Parity | none (GUI default), even, odd. Match the monitored bus. |
| Serial Timeout | Blank = Auto; otherwise enter a positive finite number in milliseconds, including fractional values. |

Presets: **300, 600, 1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200,
230400, 460800, 921600**. Custom values from 1 to 2,147,483,647 pass input
validation; usable rates depend on the serial adapter, OS and driver.
For example, type 14400 or 500000 if the adapter supports it.

The port uses 8 data bits and 1 stop bit. Auto timeout uses 3.5 UART characters
at rates up to and including 19200 baud:

- No parity: 10 bits per character: timeout = 35000 / baudrate (ms).
- Even/odd: 11 bits per character: timeout = 38500 / baudrate (ms).
- Above 19200 baud: fixed 1.75 ms.

At 4800 baud, Auto is approximately 7.29 ms for 8N1 or 8.02 ms for 8E1/8O1.
The read/inter-frame timeout is **not** a slave response deadline. USB latency,
OS scheduling and buffering can affect frame boundaries.

For RS232, connect two passive receive-only adapters to the master TX and
slave TX lines of the same RTU link. Do not short the transmit lines together.
Both ports use identical baud, parity and timing settings. The decoded
frames share one Logs and Parsed Data view and one set of files. FC05/FC06
requests and echoes are distinguished by direction. Unmatched responses are
logged as Unmatched RX and do not produce unverified CSV register values.

## Logging controls

| Control | Effect |
| --- | --- |
| Log to File | Save text logs (in addition to GUI display). |
| Show Raw Message | Include raw hexadecimal frame data alongside decoded messages. |
| Raw Data Only | Show raw received bytes without Modbus decoding. |
| Daily File Rotation | Rotate enabled text logs at midnight. |
| CSV Log | Export decoded register data; enables daily rotation. |

See [file locations and format](cli.md#output-and-file-locations). Both text and CSV
logs use the same base: next to the portable executable, or the working
directory for a Python installation.
Unlike CLI raw options, GUI raw options do not automatically enable text-file
logging. The raw-only mode bypasses decoding, so the parsed table and decoded
CSV records are not populated by received raw bytes.

Click **Start** to begin; **Stop** ends capture. If the driver rejects a rate
or the capture fails, check Logs; Start becomes available again. **Clear View**
clears the visible log and aggregated table, not existing log files.

## Logs: color legend

| Appearance | Meaning |
| --- | --- |
| Green (#22F583) | One normal request/response group. |
| Blue (#227EF5) | Alternating group, to separate transactions visually. |
| Pink/red (#FFABAB) | New master request while a previous request has no decoded response yet; not proof of no slave transmission. |
| Default text | Raw bytes or other unclassified messages. |
| Yellow | GUI start/stop informational messages. |

An exception is still a decoded slave response, e.g. FC 0x83, exception code
0x02 (illegal data address). The colors do not assign exception severity.
If pink appears repeatedly, inspect raw messages, CRC, port settings and timing.
Qt/system light/dark palettes influence contrast, not the coded RGB values.

![Parsed data with sample transactions](img/gui-parsed.png)

## Parsed Data

Each row aggregates a frame identity (slave ID, function code, address, quantity,
message type and exception code). It is not a full chronological history.
Repeated frames update timestamp and data and increment **Occurrences**.
Use Logs for chronology. Some fields are blank when not applicable.

| Column | Meaning |
| --- | --- |
| Timestamp | Timestamp of the latest occurrence |
| Fn Code | Modbus function code |
| Function name | Decoded operation name (or exception) |
| Msg Type | Request or response |
| Slave ID | Unit identifier |
| Data Address | Register/coil starting address as hexadecimal when available |
| Data Qty | Number of registers or coils when available |
| Byte Count | Data byte count where provided |
| Data | Hexadecimal values or the decoded exception code |
| Occurrences | Count of frames grouped in the row |

FC23 request rows distinguish their read and write address/quantity pairs.
Response rows identify the matched read address and returned register count; an
unmatched response leaves the address blank, without guessing. Exception rows
show the exception code in Data. Filtering, sorting and searching are not implemented.
