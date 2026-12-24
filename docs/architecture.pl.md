# Przechwytywanie i architektura

Aplikacja otwiera port szeregowy do pasywnego podsłuchu. Gromadzi bajty do
timeoutu odczytu, następnie przekazuje dane do trwałego parsera RTU.
Parser weryfikuje możliwe długości zapytań/odpowiedzi oraz CRC, dekoduje
obsługiwane ramki i zachowuje stan oczekującej transakcji pomiędzy odczytami.
Tabela GUI otrzymuje dane z callbacku, a handlery logów przekazują tekst
do konsoli, GUI i opcjonalnych plików. CSV wiąże wartości z adresami rejestrów.

```mermaid
flowchart TD
    G["GUI / CLI"] --> C["Konfiguracja i timing"]
    C --> S["SerialSnooper"]
    P["Pasywny adapter szeregowy"] --> S
    S --> M["Trwały ModbusParser"]
    S -->|raw-only| L["Handlery logów"]
    M --> L
    M -->|callback| T["Tabela Parsed Data"]
    M -->|wartości| V["CSVLogger"]
    L --> O["Konsola / Logs GUI / opcjonalny plik"]
```

| Kod funkcji | Operacja |
| --- | --- |
| 01, 02 | Odczyt cewek / wejść dyskretnych |
| 03, 04 | Odczyt rejestrów holding / input |
| 05, 06 | Zapis pojedynczej cewki / rejestru |
| 15, 16 | Zapis wielu cewek / rejestrów |
| 23 | Odczyt i zapis wielu rejestrów |
| 0x80 + funkcja | Odpowiedź wyjątku Modbus |

Parser odrzuca błędne kandydaty CRC i śledzi jedną oczekującą transakcję RTU.
Gdy dostępne jest zapytanie, odpowiedź jest z nim kojarzona. Broadcast do
jednostki 0 nie powinien otrzymać odpowiedzi. Format to RTU, nie ASCII ani TCP.
Inne funkcje standardowe lub producenta mogą być widoczne jako raw lub
ignorowane bajty.

## Ograniczenia

- Pasywny podsłuch dwuprzewodowy samymi bajtami nie rozpoznaje nadajnika
  elektrycznie. Identyczne zapytania i echo FC05/FC06 są niejednoznaczne;
  dopasowana kolejna ramka jest traktowana jako echo.
- CRC, niekompletna ramka, odstępy lub utracone bajty mogą uniemożliwić dekodowanie.
  Brak **zdekodowanej** odpowiedzi nie dowodzi braku transmisji slave.
- Timing wynika z timeoutu odczytu, nie z precyzyjnych znaczników czasu magistrali.
  Buforowanie sterownika i harmonogram systemu wpływają na przechwytywanie.
- Bezpieczeństwo elektryczne zależy od izolacji, napięć, terminacji, biasingu,
  masy i sterowania kierunkiem adaptera. Aplikacja nie wysyła zapytań, ale
  podłączenie sprzętu może wpłynąć na pracującą magistralę.

Przykłady programistyczne znajdziesz w [API](api.md).
