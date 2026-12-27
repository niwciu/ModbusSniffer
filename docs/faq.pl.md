# FAQ i rozwiązywanie problemów

**Czy każdy adapter USB–RS485 będzie działał?**  
Użyj adaptera udostępniającego port szeregowy, obsługującego prędkość, ramkowanie
oraz podłączenie odbiorcze. Zgodność sterowników i elektryczna nie jest gwarantowana.

**Czy można podsłuchiwać RS232 z osobnymi liniami TX/RX?**
Tak, wybierz tryb RS232 (dual RX), podłącz dwa pasywne wejścia RX do TX
mastera i TX slave'a tego samego połączenia. Szczegóły: [GUI](gui.md).

**Czy ModbusSniffer wysyła dane?**  
Aplikacja nie wysyła zapytań Modbus. Działająca magistrala nadal wymaga
prawidłowego pasywnego podłączenia. Zobacz [ograniczenia](architecture.md).

**Dlaczego widzę raw, ale nie odpowiedź?**  
Sprawdź prędkość, parzystość, ramkę, odstępy i CRC. Różowa linia master informuje
o poprzednim zapytaniu bez zdekodowanej odpowiedzi, ale nie dowodzi braku slave.

**Czy mogę filtrować, sortować lub wyszukiwać w tabeli?**  
Nie obecnie. Parsed Data agreguje rekordy; do analizy offline użyj logów i CSV.

**Dlaczego wartości w jednym wierszu się zmieniają?**  
Ramki o tej samej tożsamości są agregowane z licznikiem wystąpień i ostatnimi
danymi/czasem. Logs to widok chronologiczny.

**Czy mogę wybrać ścieżkę CSV lub użyć Modbus TCP?**  
Nie. Zobacz [lokalizację plików](cli.md#wyjscie-i-lokalizacja-plikow).
Aplikacja analizuje wyłącznie Modbus RTU.

**Jak zgłosić problem?**  
Sprawdź [rozwiązywanie problemów](installation.md#rozwiazywanie-problemow)
i prześlij zanonimizowany przykład w
[GitHub Issues](https://github.com/niwciu/ModbusSniffer/issues).
