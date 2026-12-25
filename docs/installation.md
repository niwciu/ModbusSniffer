# Installation and troubleshooting

## Choose an installation method

| Method | Intended use | Requirements |
| --- | --- | --- |
| [GitHub Releases](https://github.com/niwciu/ModbusSniffer/releases) | Run the desktop GUI | Windows or compatible Linux system |
| [PyPI](https://pypi.org/project/modbus-sniffer/) | Run GUI or CLI | Python, pip, serial adapter driver |
| Source checkout | Develop, test or customize | Git, Python, compiler/build tools as needed |

Python 3.12 is recommended. CI tests Python 3.10 and 3.12 on Linux; Python 3.10
has reached [upstream end of life](https://devguide.python.org/versions/).
Use a maintained Python version for new installations. Do not assume every
Python version or Linux distribution is supported.

## Run a prebuilt executable

Download the Windows ZIP or Linux TAR.GZ for the desired version from
[Releases](https://github.com/niwciu/ModbusSniffer/releases). Extract it into a
directory where you have write permission. Start `ModbusSniffer.exe` on Windows
or on Linux:

```bash
chmod +x ModbusSniffer
./ModbusSniffer
```

Executables are GUI builds, not installers or CLI executables. Linux builds
are built for x86-64 on Ubuntu 24.04 LTS (glibc 2.39 baseline). The release
archive is tested with X11 on Ubuntu 24.04, Debian 13 and Arch Linux. Native
desktop libraries (XKB, X11/XCB and Wayland) come from the host, so install
the graphical-session dependencies using your distribution's package manager.
If a binary fails on an older distribution, use the Python installation method.

Ubuntu/Debian example for a minimal installation:

```bash
sudo apt install libegl1 libgl1 libgl1-mesa-dri libfontconfig1 libdbus-1-3 \
  libx11-xcb1 libxkbcommon0 libxkbcommon-x11-0 libxcb-cursor0 \
  libxcb-icccm4 libxcb-image0 libxcb-keysyms1 libxcb-render-util0 \
  libxcb-xkb1 libxcb-xinerama0 libxcb-util1 libwayland-client0
```

On Arch Linux use the matching system XKB pair (`libxkbcommon` and
`libxkbcommon-x11`) and XCB utilities (`xcb-util`, `xcb-util-cursor`,
`xcb-util-image`, `xcb-util-keysyms`, `xcb-util-renderutil`, `xcb-util-wm`).
Do not copy individual shared libraries from a different distribution.

## Install from PyPI

Linux (Ubuntu/Debian example):

```bash
sudo apt install python3 python3-venv python3-pip
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install modbus-sniffer
```

Windows: install Python from [python.org](https://www.python.org/downloads/)
and open PowerShell:

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install modbus-sniffer
```

If PowerShell prevents script activation, run commands using
`.\.venv\Scripts\python.exe` and the executables in `.venv\Scripts` directly.

With the environment active:

```bash
modbus-sniffer-gui
modbus-sniffer --help
```

Linux example: `modbus-sniffer -p /dev/ttyUSB0 -b 9600 -r even`.
Windows example: `modbus-sniffer -p COM3 -b 9600 -r even`.
Stop CLI capture with Ctrl+C. Run `deactivate` when done.

Upgrade within the same environment with
`python -m pip install --upgrade modbus-sniffer`. Check the installed version
using `python -m pip show modbus-sniffer`.

## Install from source

```bash
git clone https://github.com/niwciu/ModbusSniffer.git
cd ModbusSniffer
```

Check out a release tag for a stable version, or `develop` for current
development. Create and activate a virtual environment as shown above, then:

```bash
python -m pip install .
modbus-sniffer-gui
modbus-sniffer --help
```

For development use `python -m pip install -e ".[dev]"` instead. Module
entry points after installation: `python -m modbus_sniffer.gui` and
`python -m modbus_sniffer.cli --help`. Do not run individual source files
from inside the package directory.

## Build a GUI executable from source

Use the development installation (`.[dev]`) above and run from the repository root.
These commands follow CI's build configuration:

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

Build the portable Linux archive on Ubuntu 24.04; building on a newer OS may
require a newer glibc and fail the release ABI audit. For a graphical startup
diagnostic run the executable with `--smoke-test`; it loads the native Qt
platform, opens the main window and returns zero only once exposed. CI also
uses the additional `--smoke-test-logs` option to write and verify sample logs
from an unrelated working directory.
These builds create files in `dist/`; they do not install into system directories.
You can create your own shortcuts to the executable. The repository's
legacy `install_scripts/` are not the supported build procedure.

## Troubleshooting

| Symptom | Action |
| --- | --- |
| Port not listed | Reopen the port dropdown to refresh. Check Device Manager on Windows or `ls /dev/ttyUSB* /dev/ttyACM*` on Linux. Enter the port manually if needed. |
| Permission denied (Linux) | Check device ownership with `ls -l /dev/ttyUSB0`; if the device belongs to `dialout`, run `sudo usermod -aG dialout "$USER"` and sign out and back in. Don't run the GUI as root. |
| Port busy | Close other serial tools and applications using it. |
| Qt cannot start | Ensure the graphical session and Qt platform dependencies are present. On Ubuntu common missing libraries include `libegl1`, `libgl1`, `libxkbcommon-x11-0`, `libxcb-cursor0`, `libxcb-xinerama0`. Install missing libraries via the OS package manager. |
| SyntaxError in installed package | Check the version and interpreter with `python --version` and `python -m pip show modbus-sniffer`. Version 1.0.3 had a multiline f-string incompatibility with Python 3.10; upgrade to a release containing the fix. |
| Custom baud rate rejected | Use a speed supported by the adapter and driver; check the error in Logs or CLI. |
| No decoded frames | Confirm wiring, serial settings, traffic and timeout. Enable raw data to see whether bytes reach the application. |
| Log file permissions | For a portable binary, ensure its directory is writable. For Python installations, launch from a writable working directory. Both text and CSV use that same base. |

For a report include version, OS, Python version, adapter, serial settings
and a sanitized capture. See [GitHub Issues](https://github.com/niwciu/ModbusSniffer/issues).
