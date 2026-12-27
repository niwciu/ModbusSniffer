# ModbusSniffer

![Logo ModbusSniffer](img/icon-4.png){ width="100" }

ModbusSniffer to wieloplatformowy analizator istniejącej komunikacji Modbus RTU
o otwartym kodzie źródłowym. Pomaga diagnozować komunikację szeregową pomiędzy
sterownikami, panelami HMI i urządzeniami polowymi bez wysyłania zapytań.

[Pobierz najnowsze wydanie](https://github.com/niwciu/ModbusSniffer/releases){ .md-button .md-button--primary }
[Instalacja z PyPI](installation.md){ .md-button }

![Widok logów GUI z przykładowymi transakcjami](img/gui-logs.png)

## Pierwsze kroki

1. Podłącz pasywny odczep lub prawidłowo skonfigurowany interfejs odbiorczy.
2. Wybierz [sposób instalacji](installation.md) dla Windows lub Linux.
3. Ustaw port, prędkość transmisji i parzystość zgodnie z monitorowaną magistralą.
4. Rozpocznij przechwytywanie w [GUI](gui.md) lub użyj [CLI](cli.md).

## Możliwości

- Dekodowanie zapytań, odpowiedzi i wyjątków Modbus RTU dla typowych kodów funkcji.
- Pasywny nasłuch jednym portem RS485 lub dwoma portami RX jednej komunikacji RS232.
- Chronologiczne logi w **Logs** i agregowane ramki w **Parsed Data**.
- Konfiguracja portu, niestandardowej prędkości i odstępu między ramkami.
- Zapis logów tekstowych, opcjonalnych danych HEX i wartości rejestrów do CSV.
- Integracja parsera i przechwytywania z Pythonem za pomocą [API](api.md).

Filtrowanie, sortowanie, wyszukiwanie i Modbus TCP nie są zaimplementowane.
Plan rozwoju znajduje się w [przewodniku dla współtwórców](CONTRIBUTING.md).

## Przewodniki

- [Instalacja i rozwiązywanie problemów](installation.md)
- [Interfejs graficzny](gui.md)
- [Wiersz poleceń](cli.md)
- [Architektura i dekodowanie](architecture.md)
- [FAQ i ograniczenia](faq.md)
- [Przykłady API w Pythonie](api.md)

Oficjalna strona jest generowana z kodu oznaczonego tagiem wydania; prywatny podgląd może zawierać jeszcze nieopublikowane zmiany. Aktualną publiczną wersję znajdziesz w
[najnowszym wydaniu](https://github.com/niwciu/ModbusSniffer/releases), a opis zmian
w [changelogu](CHANGELOG.md).

[Repozytorium](https://github.com/niwciu/ModbusSniffer) ·
[Zgłoś problem](https://github.com/niwciu/ModbusSniffer/issues) ·
[Licencja MIT](https://github.com/niwciu/ModbusSniffer/blob/main/LICENSE)
