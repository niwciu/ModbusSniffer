# Instalacja i rozwiązywanie problemów

## Wybierz sposób instalacji

| Metoda | Zastosowanie | Wymagania |
| --- | --- | --- |
| [GitHub Releases](https://github.com/niwciu/ModbusSniffer/releases) | Uruchamianie GUI | Windows lub zgodny Linux |
| [PyPI](https://pypi.org/project/modbus-sniffer/) | GUI i CLI | Python, pip i sterownik interfejsu |
| Kod źródłowy | Rozwój, testy, własne modyfikacje | Git, Python i odpowiednie narzędzia budowania |

Zalecany jest Python 3.12. CI testuje Python 3.10 i 3.12 na Linuxie;
Python 3.10 osiągnął [koniec wsparcia upstream](https://devguide.python.org/versions/).
Do nowych instalacji wybierz utrzymywaną wersję Pythona. Nie zakładaj zgodności
ze wszystkimi wersjami i dystrybucjami.

## Gotowa aplikacja

Pobierz archiwum ZIP (Windows) lub TAR.GZ (Linux) z
[Releases](https://github.com/niwciu/ModbusSniffer/releases). Rozpakuj je do
katalogu z prawem zapisu. Na Windows uruchom `ModbusSniffer.exe`, na Linuxie:

```bash
chmod +x ModbusSniffer
./ModbusSniffer
```

Gotowe pliki uruchamiają GUI, nie są instalatorem ani osobnym programem CLI.
Binaria Linuksa wymagają zgodnego systemu (m.in. glibc i bibliotek Qt).
Jeśli nie działają w starszej dystrybucji, skorzystaj z instalacji Pythonowej.

## Instalacja z PyPI

Linux (przykład Ubuntu/Debian):

```bash
sudo apt install python3 python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install modbus-sniffer
```

Windows: zainstaluj Pythona z [python.org](https://www.python.org/downloads/)
i w PowerShell wykonaj:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install modbus-sniffer
```

Jeśli PowerShell blokuje aktywację, użyj bezpośrednio
`.\.venv\Scripts\python.exe` i plików wykonywalnych w `.venv\Scripts`.

Po aktywacji środowiska:

```bash
modbus-sniffer-gui
modbus-sniffer --help
```

Przykład Linux: `modbus-sniffer -p /dev/ttyUSB0 -b 9600 -r even`.
Windows: `modbus-sniffer -p COM3 -b 9600 -r even`.
CLI kończy pracę po Ctrl+C; środowisko opuścisz poleceniem `deactivate`.

Aktualizacja: `python -m pip install --upgrade modbus-sniffer`.
Sprawdzenie wersji: `python -m pip show modbus-sniffer`.

## Instalacja z kodu źródłowego

```bash
git clone https://github.com/niwciu/ModbusSniffer.git
cd ModbusSniffer
```

Przełącz się na tag wydania dla wersji stabilnej albo `develop` dla wersji
rozwojowej. Utwórz i aktywuj venv jak wyżej:

```bash
python -m pip install .
modbus-sniffer-gui
modbus-sniffer --help
```

Dla rozwoju zainstaluj `python -m pip install -e ".[dev]"`. Po instalacji można
też użyć `python -m modbus_sniffer.gui` i `python -m modbus_sniffer.cli --help`.
Nie uruchamiaj pojedynczych skryptów bezpośrednio z katalogu pakietu.

## Budowanie GUI z kodu

Po instalacji deweloperskiej (`.[dev]`), z katalogu głównego repozytorium
wykonaj polecenie zgodne z konfiguracją CI.

Linux:

```bash
pyinstaller --onefile --name ModbusSniffer --paths=src --hidden-import modbus_sniffer.modbus_parser_new src/modbus_sniffer/gui.py
./dist/ModbusSniffer
```

Windows PowerShell:

```powershell
pyinstaller --onefile --noconsole --name ModbusSniffer --paths=src --hidden-import modbus_sniffer.modbus_parser_new --icon=images/icon.ico src/modbus_sniffer/gui.py
.\dist\ModbusSniffer.exe
```

Pliki wynikowe znajdziesz w `dist/`; polecenia nie instalują programu w katalogach
systemowych. Możesz utworzyć własne skróty. Starsze skrypty `install_scripts/`
nie stanowią wspieranej procedury budowania.

## Rozwiązywanie problemów

| Objaw | Rozwiązanie |
| --- | --- |
| Port niewidoczny | Otwórz ponownie listę portów. Sprawdź Menedżer urządzeń w Windows lub `ls /dev/ttyUSB* /dev/ttyACM*` w Linuxie. Możesz wpisać port ręcznie. |
| Brak uprawnień (Linux) | Sprawdź właściciela `ls -l /dev/ttyUSB0`. Jeśli urządzenie należy do grupy `dialout`, wykonaj `sudo usermod -aG dialout "$USER"` i zaloguj się ponownie. Nie uruchamiaj GUI jako root. |
| Port zajęty | Zamknij inne narzędzia korzystające z tego portu. |
| Qt nie uruchamia się | Sprawdź sesję graficzną i biblioteki systemowe Qt. Na Ubuntu może brakować m.in. `libegl1`, `libgl1`, `libxkbcommon-x11-0`, `libxcb-cursor0`, `libxcb-xinerama0`. Zainstaluj brakujące biblioteki przez menedżer pakietów. |
| SyntaxError | Ustal wersję interpretera i pakietu: `python --version`, `python -m pip show modbus-sniffer`. W wersji 1.0.3 występował błąd składni f-string dla Python 3.10; zaktualizuj do wydania zawierającego poprawkę. |
| Niestandardowa prędkość odrzucona | Wybierz wartość obsługiwaną przez sterownik i adapter; sprawdź komunikat błędu. |
| Brak zdekodowanych ramek | Sprawdź okablowanie, ruch, parametry portu i timeout. Włącz dane surowe, aby sprawdzić, czy bajty docierają. |
| Brak prawa zapisu logów | Uruchamiaj z lokalizacji z prawem zapisu. Log tekstowy trafia do katalogu aplikacji/pakietu, CSV względem katalogu roboczego. |

W zgłoszeniu podaj wersję, system, wersję Pythona, adapter, ustawienia portu
i zanonimizowany log. [GitHub Issues](https://github.com/niwciu/ModbusSniffer/issues).
