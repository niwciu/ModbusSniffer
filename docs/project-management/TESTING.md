# ModbusSniffer — validation runbook

Commands follow the `develop` v1.1.1 baseline on 2026-12-27.
The [contributing guide](../../CONTRIBUTING.md), [CI](../../.github/workflows/ci.yml),
`pyproject.toml`, and the tested branch remain authoritative; record branch,
exact commit, OS and Python/Qt versions.

## Local development and regression

Use Python 3.12 when possible; CI additionally covers 3.10. Create a fresh
venv and use the repository's dependencies. On Linux, install the Qt/X11 and
graphics dependencies from the CI or installation guide and use Xvfb/offscreen
for headless UI tests.

```bash
python -m venv .venv
source .venv/bin/activate
# Windows PowerShell: .\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
modbus-sniffer --help
python -m flake8 src/modbus_sniffer
QT_QPA_PLATFORM=offscreen xvfb-run -a python -m pytest -q
```

Test both interfaces where changed. Before packaging or releases, use a
separate **non-editable** installation (`python -m pip install ".[dev]"`)
and the actual installed CLI/GUI smoke:
```bash
QT_QPA_PLATFORM=offscreen xvfb-run -a python -I tests/smoke_installed_package.py
```

Do not require physical hardware for automated regression tests. For dual RX,
use the feature branch's tests with direction-framed data, CRC/fragmentation,
back-to-back frames, missing/stray/exception responses, reversed arrival,
shared logging/CSV, distinct-port validation, partial connection failure and
stop cleanup. Exercise real POSIX PTYs where supported; record OS limitations.
Physical RS232 validation remains a separate release gate.

## Documentation build

```bash
python -m pip install -r requirements-docs.txt
python scripts/build_docs.py
python scripts/build_docs.py --site-url http://localhost:8000/
python -m http.server 8000 --directory site
```

Check English and Polish pages, rendered links/images, locale switching and
search. The two build commands run strict validation without publication.
Use only sanitized/synthetic captures in documentation.

## Binary and distribution gates

CI packages Linux on Ubuntu 24.04 and uses
[`packaging/binary-constraints.txt`](../../packaging/binary-constraints.txt).
Validate the exact archive's ELF compatibility using
[`scripts/linux_bundle.py`](../../scripts/linux_bundle.py) and the existing
[Linux distribution smoke script](../../packaging/smoke-linux.sh)
on Ubuntu 24.04, Debian 13 and Arch. CI also packages and verifies Windows
startup/log paths. Use the actual workflow commands, not a local untracked
rebuild with different dependencies. Verify logs are text/CSV and paths match
the distribution type. See [CI](../../.github/workflows/ci.yml).

Follow [RELEASE.md](../../RELEASE.md) for version metadata, CI, dry runs,
tag, wheel/sdist, GitHub Release, PyPI Trusted Publishing and Pages. This
runbook authorizes no release. Only close related issues after approved,
verified publication; keep stable release history and develop synchronized.

## Record actual results

For each task, record the test commands/tool versions, commit, OS,
pass/fail/skip counts, CI run and artifact link, and physical-device test
limitations in [STATUS.md](STATUS.md) or the linked PR. Mark test packages as
unreleased. Never call a physical test performed if only logs or simulation
are available.
