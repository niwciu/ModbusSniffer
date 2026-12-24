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
Binaria Linuksa x86-64 budujemy na Ubuntu 24.04 LTS (bazowa glibc 2.39).
Archiwum wydania testujemy w X11 na Ubuntu 24.04, Debianie 13 i Arch Linux.
Biblioteki systemowe XKB, X11/XCB i Wayland pochodzą z systemu użytkownika.
Zainstaluj zależności środowiska graficznego z menedżera pakietów dystrybucji.
Jeśli binarka nie działa w starszej dystrybucji, skorzystaj z instalacji Pythonowej.

Przykład dla minimalnego Ubuntu/Debiana:

```bash
sudo apt install libegl1 libgl1 libgl1-mesa-dri libfontconfig1 libdbus-1-3 \
  libx11-xcb1 libxkbcommon0 libxkbcommon-x11-0 libxcb-cursor0 \
  libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0 \
  libxcb-xkb1 libxcb-xinerama0 libxcb-util1 libwayland-client0
```

W Arch Linux użyj zgodnej pary systemowych bibliotek XKB (`libxkbcommon`
i `libxkbcommon-x11`) oraz bibliotek XCB (`xcb-util`, `xcb-util-cursor`,
`xcb-util-image`, `xcb-util-keysyms`, `xcb-util-renderutil`, `xcb-util-wm`).
Nie kopiuj pojedynczych bibliotek współdzielonych z innej dystrybucji.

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
python -m pip install -c packaging/binary-constraints.txt -e ".[dev]"
pyinstaller --clean packaging/ModbusSniffer-linux.spec
python scripts/linux_bundle.py dist/ModbusSniffer
./dist/ModbusSniffer
```

Windows PowerShell:

```powershell
python -m pip install -c packaging/binary-constraints.txt -e ".[dev]"
pyinstaller --onefile --noconsole --name ModbusSniffer --paths=src --hidden-import modbus_sniffer.modbus_parser_new --icon=images/icon.ico src/modbus_sniffer/gui.py
.\dist\ModbusSniffer.exe
```

Przenośne archiwum Linux buduj na Ubuntu 24.04; nowszy system może wymagać
nowszej glibc i nie przejść kontroli ABI. Opcja `--smoke-test` uruchamia
natywną platformę Qt, otwiera okno i zwraca zero dopiero po jego wyświetleniu.
CI dodatkowo używa opcji `--smoke-test-logs`, aby zapisać i sprawdzić próbne
logi podczas startu z innego katalogu roboczego.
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
| Brak prawa zapisu logów | Dla gotowej binarki zapewnij prawo zapisu w jej katalogu. Dla instalacji Python uruchamiaj z zapisywalnego katalogu roboczego. Log tekstowy i CSV używają tego samego katalogu bazowego. |

W zgłoszeniu podaj wersję, system, wersję Pythona, adapter, ustawienia portu
i zanonimizowany log. [GitHub Issues](https://github.com/niwciu/ModbusSniffer/issues).
