# Interfejs graficzny

Uruchom `modbus-sniffer-gui` lub pobrane binarium GUI.

![Logi przykładowych zdekodowanych transakcji](img/gui-logs.png)

*Zrzut rzeczywistej aplikacji z syntetycznym ruchem testowym.*

## Ustawienia portu

| Pole | Znaczenie |
| --- | --- |
| Mode | Domyślny RS485 (single RX) lub RS232 (dual RX). |
| Port / Master RX | Wybierz port lub wpisz nazwę; w RS232 odczep TX mastera. |
| Slave RX | Drugi, odrębny port widoczny tylko w trybie RS232 (odczep TX slave'a). |
| Baudrate | Domyślnie 9600. Wybierz wartość z listy albo wpisz dodatnią liczbę całkowitą. |
| Parity | none (domyślnie GUI), even, odd; ustaw zgodnie z magistralą. |
| Serial Timeout | Puste = Auto; w przeciwnym razie dodatnia skończona liczba w milisekundach, również ułamkowa. |

Presety: **300, 600, 1200, 2400, 4800, 9600, 19200, 38400, 57600, 115200,
230400, 460800, 921600**. Walidacja akceptuje własne wartości od 1 do
2 147 483 647; rzeczywiste prędkości zależą od adaptera, systemu i sterownika.
Przykładowo 14400 lub 500000, jeśli adapter je obsługuje.

Port używa 8 bitów danych i 1 bitu stopu. Auto do 19200 baud włącznie
przyjmuje 3,5 znaku UART:

- Bez parzystości: 10 bitów na znak, timeout = 35000 / baudrate (ms).
- Even/odd: 11 bitów na znak, timeout = 38500 / baudrate (ms).
- Powyżej 19200 baud: stałe 1,75 ms.

Przy 4800 baud Auto to około 7,29 ms dla 8N1 lub 8,02 ms dla 8E1/8O1.
Timeout odczytu/odstępu między ramkami **nie jest** limitem czasu odpowiedzi
slave. Opóźnienia USB, systemu i buforowanie wpływają na granice ramek.

W RS232 użyj dwóch pasywnych adapterów odbiorczych w tej samej komunikacji
RTU; nie łącz ze sobą linii TX/RX. Oba porty mają identyczne ustawienia
prędkości, parzystości i odstępu ramek. Aplikacja łączy zdekodowane ramki
w jednym widoku Logs i Parsed Data oraz zapisuje wspólne pliki. Kierunek
FC05/FC06 jest znany dzięki osobnym portom. Niezidentyfikowane odpowiedzi
są oznaczane jako Unmatched RX, bez zgadywania adresu i bez zapisu
niepotwierdzonych wartości do CSV.

## Opcje logowania

| Pole | Działanie |
| --- | --- |
| Log to File | Zapis logu tekstowego obok widoku GUI. |
| Show Raw Message | Dodaje surowe ramki HEX obok zdekodowanych komunikatów. |
| Raw Data Only | Surowe odebrane bajty bez dekodowania Modbus. |
| Daily File Rotation | Rotacja włączonych logów tekstowych o północy. |
| CSV Log | Eksport danych rejestrów; włącza rotację dzienną. |

Zobacz [lokalizację i format plików](cli.md#wyjscie-i-lokalizacja-plikow). Log
tekstowy i CSV używają tej samej bazy: obok przenośnej binarki albo względem
katalogu roboczego dla instalacji Python.
W GUI opcje raw w odróżnieniu od CLI nie włączają automatycznie logu tekstowego.
Tryb raw-only nie dekoduje danych, więc nie zasila tabeli ani dekodowanego CSV.

**Start** rozpoczyna przechwytywanie, **Stop** kończy. Jeśli sterownik odrzuci
prędkość lub przechwytywanie zakończy się błędem, sprawdź Logs; Start ponownie
staje się dostępny. **Clear View** czyści widoczny log i tabelę agregacji,
nie usuwa istniejących plików z dysku.

## Logs: legenda kolorów

| Wygląd | Znaczenie |
| --- | --- |
| Zielony (#22F583) | Jedna grupa zapytanie/odpowiedź. |
| Niebieski (#227EF5) | Naprzemienna grupa, oddzielająca wizualnie transakcje. |
| Różowy/czerwony (#FFABAB) | Kolejne zapytanie master, kiedy poprzednie nie ma jeszcze zdekodowanej odpowiedzi. Nie dowodzi braku transmisji slave. |
| Domyślny tekst | Dane surowe lub pozostałe komunikaty. |
| Żółty | Komunikaty informacyjne Start/Stop GUI. |

Wyjątek jest również zdekodowaną odpowiedzią slave, np. FC 0x83, kod 0x02
(niedozwolony adres danych). Kolor nie oznacza poziomu błędu. Przy powtarzającym
się różowym kolorze sprawdź raw, CRC, ustawienia i odstępy. Motyw jasny/ciemny
Qt i systemu zmienia kontrast, a nie zaprogramowane wartości RGB.

![Tabela z przykładowymi transakcjami](img/gui-parsed.png)

## Parsed Data

Wiersz agreguje tożsamość ramki (ID slave, funkcja, adres, ilość, typ komunikatu
i kod wyjątku), nie jest pełną chronologiczną historią. Powtórzenie aktualizuje
czas i dane oraz zwiększa **Occurrences**. Chronologię sprawdzaj w Logs.
Niektóre pola pozostają puste, jeśli nie dotyczą danej ramki.

| Kolumna | Znaczenie |
| --- | --- |
| Timestamp | Czas ostatniego wystąpienia |
| Fn Code | Kod funkcji Modbus |
| Function name | Nazwa operacji albo wyjątku |
| Msg Type | Zapytanie lub odpowiedź |
| Slave ID | Identyfikator jednostki |
| Data Address | Adres początkowy rejestru/cewki w HEX, jeśli dostępny |
| Data Qty | Liczba rejestrów lub cewek, jeśli dostępna |
| Byte Count | Liczba bajtów danych, jeśli dostępna |
| Data | Wartości HEX lub zdekodowany kod wyjątku |
| Occurrences | Liczba ramek zgrupowanych w wierszu |

Wiersze zapytań FC23 rozróżniają oddzielne pary adresu i ilości odczytu/zapisu.
Wiersz odpowiedzi wskazuje dopasowany adres odczytu i liczbę zwróconych
rejestrów; przy braku dopasowania adres pozostaje pusty. Wiersze wyjątków
pokazują kod wyjątku w Data. Filtrowanie, sortowanie i wyszukiwanie nie są zaimplementowane.
