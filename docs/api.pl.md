# API Python

Przykłady korzystają z rzeczywistych modułów po instalacji z PyPI lub
`python -m pip install .`. Interfejs gałęzi rozwojowej może różnić się od
starszych wydań.

## ModbusParser

`ModbusParser(main_logger, csv_logger, raw_log=False, trashdata=False,
on_parsed=None)` zachowuje stan transakcji. `decodeModbus(data)` dekoduje
bajty i zwraca pozostałe bajty. Podaj logger i opcjonalny logger CSV;
`on_parsed` otrzymuje słowniki z ramkami. Używaj tego samego parsera
pomiędzy odczytami.

Przykład bez sprzętu, z dwiema syntetycznymi ramkami i poprawnym CRC:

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

`calcCRC16(data, size)` to pomocnicza metoda parsera (zwracaną liczbę
przekształcamy do kolejności bajtów na magistrali jak wyżej). Nie stanowi
ogólnego API liczbowego CRC. Parser wewnętrznie sprawdza poprawność ramek.

### Słownik z ramką

Typowe pola: `timestamp`, `slave_id`, `function`, `function_name`,
`message_type`, `direction`, `data_address`, `data_qty`, `byte_cnt`,
`data` i `exception_code`. Pola nieistotne dla danej funkcji mogą być puste.
FC23 używa `read_address`, `read_quantity`, `write_address`,
`write_quantity`; zapytanie udostępnia liczbę bajtów w `byte_cnt` (starszy alias `byte_count`). Dopasowana odpowiedź FC23 udostępnia adres odczytu i liczbę zwróconych rejestrów; przy braku dopasowania adres pozostaje pusty. Reprezentacja
danych zależy od funkcji (bity, bajty lub słowa).

## SerialSnooper

Konstruktor otwiera port. `read_raw(n=1)` odczytuje bajty;
`process_data(data)` przekazuje je do przechwytywania (puste dane wywołują
obsługę timeoutu); `close()` zamyka port i logger CSV.
Użyj menedżera kontekstu. Callback `data_handler` otrzymuje ramki.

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

Przykład wymaga rzeczywistego portu. Podstaw pasywny port i ustawienia magistrali.
`timeout` API jest w sekundach, natomiast GUI i CLI przyjmują milisekundy.

## Konfiguracja i logowanie

`normalize_sniffer_config(port, baudrate, parity_str, timeout_input, ...)`
normalizuje ustawienia. `timeout_input` jest w ms lub None dla Auto;
zwrócony `timeout` jest w sekundach.

```python
from modbus_sniffer.sniffer_utils import normalize_sniffer_config

config = normalize_sniffer_config("/dev/ttyUSB0", "4800", "even", None)
assert abs(config["timeout"] - 0.008020833333333333) < 1e-12
print(config)
```

`configure_logging(log_to_file=True, daily_file=False, gui_callback=None,
output_dir="logs")` konfiguruje wspólny logger Pythona. Ścieżki względne
liczone są od binarki przenośnej lub katalogu roboczego dla Pythona;
bezwzględne ścieżki przekazane przez API pozostają bez zmian.
`CSVLogger(enable_csv=False, daily_file=False, output_dir=".",
base_filename="modbus_data")` zapisuje zdekodowane rekordy przez
`log_data(timestamp, slave_id, operation, start_register, quantity, register_values)`.
Na koniec wywołaj `close()`.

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

Format plików oraz ograniczenia przechwytywania opisano w [CLI](cli.md)
i [architekturze](architecture.md).


Dla osobnych portów RX mastera i slave'a użyj `modbus_sniffer.dual_rx.DualSerialSnooper` z argumentami `port` (odczep TX mastera) oraz `slave_port` (odczep TX slave'a) i wspólnymi ustawieniami szeregowymi. Użyj menedżera kontekstu i wywołuj `capture_once()` w pętli; oba porty zasilają wspólny callback zdekodowanych danych. Zobacz [architekturę RS232](architecture.md).
