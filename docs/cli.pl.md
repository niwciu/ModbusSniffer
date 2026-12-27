# Wiersz poleceń (CLI)

Po [instalacji](installation.md) uruchom `modbus-sniffer --help`.
Podaj port i rzeczywiste parametry magistrali. Zatrzymanie: Ctrl+C.

| Opcja | Znaczenie |
| --- | --- |
| `-p, --port PORT` | Wymagany port (w RS232: odczep TX mastera) |
| `--mode rs485\|rs232` | Jeden port RS485 (domyślnie) lub dwa wejścia RX RS232 |
| `--slave-port PORT` | Drugi port RX, odczep TX slave'a; wymagany w RS232 |
| `-b, --baudrate RATE` | Dodatnia liczba całkowita, domyślnie 9600; zależna od adaptera i sterownika |
| `-r, --parity` | none, even (domyślnie w CLI), odd |
| `-t, --timeout MS` | Dodatni skończony timeout odczytu w milisekundach; pomiń dla Auto |
| `-l, --log-to-file` | Zapis logu tekstowego obok wyświetlania na konsoli |
| `-R, --raw` | Dodaj surowe dane HEX; w CLI włącza zapis logu tekstowego |
| `-X, --raw-only` | Tylko surowe odebrane bajty, bez dekodowania; w CLI włącza zapis tekstowy |
| `-D, --daily-file` | Rotacja włączonych logów tekstowych o północy, do 7 kopii |
| `-C, --csv` | Eksport zdekodowanych danych rejestrów do CSV; włącza rotację dzienną |
| `-h, --help` | Lista opcji |

Port używa 8 bitów danych, wybranej parzystości i 1 bitu stopu.
Automatyczny timeout opisano w [konfiguracji portu](gui.md#ustawienia-portu).

## Przykłady

```bash
modbus-sniffer -p /dev/ttyUSB0 -b 4800 -r even
modbus-sniffer -p /dev/ttyUSB0 -b 4800 -r even -t 8.02 --log-to-file --csv
modbus-sniffer -p COM3 -b 14400 -r none --raw
modbus-sniffer -p COM3 -b 9600 -r even --raw-only
modbus-sniffer --mode rs232 -p /dev/ttyUSB0 --slave-port /dev/ttyUSB1 -b 9600 -r even --csv --log-to-file
```

Podstaw rzeczywisty port i parametry. Brak obsługi prędkości lub błąd otwarcia
portu skutkuje komunikatem i niezerowym kodem zakończenia. Tryb raw-only
nie dekoduje danych rejestrów.

W trybie RS232 porty muszą być różne i podsłuchiwać TX mastera oraz TX slave'a
tego samego połączenia. Parametry transmisji są wspólne. Tryb generuje jeden
log, jeden strumień CSV i zweryfikowane kierunkowo ramki; surowy log
rozróżnia oba źródła. Nie zmieniaj połączeń na pracującej magistrali bez
uwzględnienia parametrów elektrycznych.

## Wyjście i lokalizacja plików

Konsola pokazuje znaczniki czasu, zapytania/odpowiedzi i ostrzeżenia.
GUI i CLI używają wspólnego katalogu bazowego dla plików tekstowych i CSV:

- **Gotowy plik wykonywalny:** obok właściwej binarki, niezależnie od katalogu roboczego.
- **Instalacja Python/PyPI lub kod źródłowy:** bieżący katalog roboczy, nie katalog zainstalowanego pakietu.

Log tekstowy trafia do `logs/log_YYYY-MM-DD_HH-MM-SS.log`. Rotacja dzienna
zachowuje siedem kopii. CSV trafia do `csv_logs/log_YYYY-MM-DD_HH-MM-SS.csv`
w tym samym katalogu bazowym; zawiera czas, ID slave, operację oraz dynamiczne kolumny
`Reg_<slave>_<address>`. Puste komórki oznaczają brak zapisanej wartości
dla tej operacji. Wartości rejestrów są surowymi liczbami bez znaku;
skalowanie, znak i kolejność słów interpretuj zgodnie z mapą urządzenia.
CSV rotuje przy kolejnym zapisanym zdarzeniu po zmianie daty.
Tryb raw-only nie daje zdekodowanych rekordów CSV. CLI nie pozwala obecnie
wybierać ścieżki ani nazwy pliku.
