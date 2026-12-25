# Capture and architecture

In the default RS485 mode, the application opens a serial port for passive capture. It accumulates bytes
until a serial read timeout, then passes data to a persistent RTU parser.
The parser checks candidate request/response lengths and CRC, decodes supported
frames and retains pending transaction state across reads. GUI table updates
use a parsed-frame callback; logger handlers deliver text to console, GUI and
optional files. CSV output associates decoded values with register addresses.

```mermaid
flowchart TD
    G["GUI / CLI"] --> C["Configuration and timing"]
    C --> S["SerialSnooper"]
    P["Listen-only serial adapter"] --> S
    S --> M["Persistent ModbusParser"]
    S -->|raw-only| L["Logging handlers"]
    M --> L
    M -->|parsed callback| T["Parsed Data table"]
    M -->|decoded values| V["CSVLogger"]
    L --> O["Console / GUI Logs / optional file"]
```

| Function code | Operation |
| --- | --- |
| 01, 02 | Read coils / discrete inputs |
| 03, 04 | Read holding / input registers |
| 05, 06 | Write single coil / register |
| 15, 16 | Write multiple coils / registers |
| 23 | Read/write multiple registers |
| 0x80 + function | Modbus exception response |

The parser uses CRC to reject invalid candidates and tracks one outstanding RTU
transaction. Responses are associated with prior requests when possible; a
broadcast to unit 0 has no expected slave reply. The format is RTU, not Modbus
ASCII or TCP. Other standard or vendor-specific functions may appear as raw
or ignored bytes.

## RS232 Dual RX

Two receive-only adapters tap separate master TX and slave TX lines of the
same full-duplex RS232 link. Independent buffers validate frame length and CRC;
a shared decoder knows direction and associates responses with the one
outstanding request using unit ID, function, length or echo. Raw bytes from
different ports are never concatenated. A bounded 50 ms reorder window
helps handle cross-port USB/OS arrival inversions while preserving ordering
on each port. A new request supersedes an unanswered request; broadcasts
expect no reply. Unmatched responses remain visible but are not associated
with guessed register addresses or logged as verified CSV values.

Host arrival times are not precise wire timestamps. Delays beyond the window
and missing frames can make association ambiguous, particularly successive
reads with identical unit, function and response length.

## Limitations

- A two-wire passive tap cannot identify the transmitter electrically from
  data bytes alone. In particular, FC05/FC06 identical requests and echoes are
  indistinguishable; a matching consecutive frame is treated as an echo.
- CRC, incomplete frames, timing and missing capture bytes can prevent decoding.
  A missing **decoded** response does not prove that the slave never transmitted.
- Timing is based on serial read timeouts rather than precise bus timestamps.
  Driver buffering and host scheduling can affect capture.
- Physical safety depends on suitable isolation, voltage levels, termination,
  biasing, grounding and adapter direction control. The application does not
  send requests, but connecting equipment can still affect a live bus.

Use the [API](api.md) for programmatic capture and parser examples.
