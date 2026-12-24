# Contributing to ModbusSniffer

Thank you for helping improve this Modbus RTU analyzer. For user documentation,
see [English](https://niwciu.github.io/ModbusSniffer/) and
[Polish](https://niwciu.github.io/ModbusSniffer/pl/) guides. The website describes
released versions; development documentation is in the repository's `docs/` directory.

## Report a problem

Open a [GitHub issue](https://github.com/niwciu/ModbusSniffer/issues) with the
ModbusSniffer version and installation method, OS, Python version (if applicable),
serial adapter, baud rate, parity, timeout and reproduction steps. Include a
short, sanitized log or capture if useful. Do not post confidential bus data.

## Develop locally

Clone the repository and work from `develop`. Python 3.12 is recommended;
the CI additionally tests Python 3.10 for legacy compatibility.

```bash
git clone https://github.com/niwciu/ModbusSniffer.git
cd ModbusSniffer
git switch develop
python -m venv .venv
```

Activate on Linux: `source .venv/bin/activate`; on Windows PowerShell:
`.\.venv\Scripts\Activate.ps1`.

```bash
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
modbus-sniffer --help
modbus-sniffer-gui
```

See the [installation guide](https://niwciu.github.io/ModbusSniffer/installation/)
for Qt libraries, serial permissions and packaged binary builds.

## Quality gates

```bash
python -m flake8 src/modbus_sniffer
python -m pytest -q
```

Linux headless: set `QT_QPA_PLATFORM=offscreen` or run
`xvfb-run -a python -m pytest`. Tests use simulated serial data; they do not
require real Modbus hardware. Add regression tests for defects and cover both
interfaces where applicable.

To test a non-editable installed distribution in a fresh virtual environment
on Linux, run `python -m pip install ".[dev]"` (without `-e`), then
`QT_QPA_PLATFORM=offscreen python -I tests/smoke_installed_package.py`. CI runs
lint, unit tests and installed entry-point smoke tests on Python 3.10 and 3.12,
then builds Windows and Linux executables.

## Branches and changes

1. Fork or clone, synchronize `develop`, and create a focused feature or fix branch.
2. Implement the change with tests and update the documentation (EN and PL) and
   the **Unreleased** changelog, without changing the package version.
3. Open a PR targeting `develop`; reference the relevant issue. Confirm CI passes
   before merging. Keep user-reported issues open until their fix is released.
4. Maintain consistent formatting and avoid unrelated changes.

## Documentation

MkDocs generates the bilingual site. The navigation and theme are in
`mkdocs.yaml`; pages use matching English `.md` and Polish `.pl.md` filenames.
Before building, run these commands from the repository root in an isolated
virtual environment:

```bash
python -m pip install -r requirements-docs.txt
python scripts/build_docs.py
```

This stages the root changelog, contributing guide and license, runs
`mkdocs build --strict`, and checks generated local links and images. To preview
locally, first rebuild with `python scripts/build_docs.py --site-url http://localhost:8000/`, then use `python -m http.server 8000 --directory site`
and open `http://localhost:8000/` and `/pl/`. The URL override preserves language switching for the preview; release builds use the official Pages base URL. Check both languages,
mobile widths and light/dark palettes. Use synthetic captures for examples.
Do not publish development documentation.

## Release checklist (maintainers)

- Merge all planned, tested fixes and the documentation PR into `develop`.
- Branch for the release; reconcile the unpublished changelog entries, update
  the package version and metadata, and run tests, package builds and docs validation.
- Merge the release into `main` and back into `develop`. Tag the exact released
  commit with `vX.Y.Z`; tag-triggered workflows build GitHub Release
  artifacts and publish the versioned documentation to GitHub Pages.
- Build and verify the Python distribution; publish the matching version to
  [PyPI](https://pypi.org/project/modbus-sniffer/) through the maintainer's
  authorized publishing process (there is no automatic PyPI publishing workflow).
- Verify binaries, package installation from PyPI, published EN/PL pages and
  release notes. Only then close associated user issues.

## Roadmap

Filtering, sorting and searching captured records, configurable log locations,
Modbus TCP and custom function code decoding are potential future features,
not current capabilities.

See [LICENSE](https://github.com/niwciu/ModbusSniffer/blob/main/LICENSE).
Thanks to [BADAndrea](https://github.com/BADAndrea) and all contributors.
