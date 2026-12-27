# Changelog

## Unreleased

- Added dedicated RS232 dual RX capture mode for one full-duplex Modbus RTU link, with independent frame validation, shared transaction decoding, and GUI/CLI port selection ([#28](https://github.com/niwciu/ModbusSniffer/issues/28)).

# v1.1.1 – What’s Changed 🚀

## 🐛 Bug Fixes
- 🐧 Fixed Linux portable GUI startup on Arch Linux/X11 by using the host XKB, X11/XCB and Wayland libraries, and restored binary compatibility with Ubuntu 24.04 and Debian 13 ([#24](https://github.com/niwciu/ModbusSniffer/issues/24)).
- 📁 Fixed inconsistent text and CSV log destinations: both now use the executable directory for portable binaries or the working directory for Python installations. Explicit absolute API paths remain supported.
- 🛡️ Report log-file creation errors without crashing the GUI or CLI.

## 📚 Documentation Updates
- 📝 Updated English and Polish documentation for Linux binary compatibility, native dependencies, building and log destinations.

## 🧪 Testing & CI/CD Improvements
- 📦 Pinned the Linux build baseline to Ubuntu 24.04 LTS (glibc 2.39), centralized validated binary dependency constraints and added an ELF compatibility audit.
- ✅ Added native startup and log-location regression tests of the exact portable build on Ubuntu 24.04, Debian 13, Arch Linux and Windows.

**Full Changelog**: https://github.com/niwciu/ModbusSniffer/compare/v1.1.0...v1.1.1

# v1.1.0 – What’s Changed 🚀

## 🚀 Feature Enhancements
- 📶 Added low-speed presets (300, 600, 1200, 2400 and 4800 baud), extended high-speed options through 921600, and support for custom baud rates in the GUI and CLI ([#11](https://github.com/niwciu/ModbusSniffer/issues/11)).
- ⏱️ Improved parity-aware automatic RTU timing and configurable serial read timeout in milliseconds.
- 🎛️ Added consistent baud rate and timeout validation, clear serial driver errors and GUI Start/Stop restoration after capture failure.

## 🐛 Bug Fixes
- 🔧 Fixed missing Modbus RTU slave responses after inter-frame timeouts by preserving parser state and validating request/response candidates with CRC ([#13](https://github.com/niwciu/ModbusSniffer/issues/13)).
- 📈 Associated register responses with the matching request address in the parsed GUI data and CSV output.
- 🐍 Corrected the multiline f-string syntax incompatibility with Python 3.10 ([#10](https://github.com/niwciu/ModbusSniffer/issues/10)).
- 🖥️ Fixed FC23 read/write range aggregation, matched response addresses and byte counts, and display of Modbus exception codes in Parsed Data ([#20](https://github.com/niwciu/ModbusSniffer/issues/20)).

## 📚 Documentation Updates
- 📝 Reworked README and bilingual documentation, including the GUI color legend, serial configuration, CLI, logging, architecture and actual Python API examples ([#12](https://github.com/niwciu/ModbusSniffer/issues/12), [#16](https://github.com/niwciu/ModbusSniffer/issues/16)).
- 🖼️ Updated GUI screenshots with simulated RTU captures; localized navigation, fixed links and improved language switching, search index verification and the bilingual 404 page.
- 🧭 Documented serial adapter limitations, the ambiguity of identical FC05/FC06 echoes, and the difference between decoded and absent responses.
- 📋 Added a release procedure and release PR checklist.

## 🧪 Testing & CI/CD Improvements
- ✅ Added regression tests for frame decoding, response association, baud rates, GUI aggregation and exceptions, Python 3.10 syntax, and runnable documentation examples.
- 🧪 Added Python 3.10/3.12 compatibility checks and installed CLI/GUI startup tests; improved cross-platform build workflows.
- 🌐 Added strict non-deploying MkDocs validation for production and preview paths, including both languages, links and search.
- 📦 Added versioned wheel/sdist build, metadata and installation checks, coordinated GitHub Release, PyPI Trusted Publishing and GitHub Pages deployment from a single tag. Manual build validation does not publish.

**Full Changelog**: https://github.com/niwciu/ModbusSniffer/compare/v1.0.3...v1.1.0

# v1.0.3 – What’s Changed 🚀

## ⚙️ CI/CD Improvements
- 🛠️ Added new GitHub Actions workflows:
  - **deploy_app_page.yml** for auto-publishing the documentation site  
  - **ci.yml** steps running lint tests and build on every push/pr with additional manual trigger
  - **build_and_release** for build and release binary files for Windows and Ubuntu

## 📦 PyPI Deployment & Project Restructure
- 📂 Reorganized project into **src/** layout and added **pyproject.toml** per Python Packaging User Guide  
- 🧪 Introduced comprehensive test suite covering core functionality  
- 🏷️ Prepared metadata and packaging config for first PyPI release

## 📚 Documentation
- 📁 Split docs into a dedicated **docs/** folder (MkDocs config) and added **CONTRIBUTING.md**  
- 🌐 Added GitHub Pages deployment instructions and static-site build scripts 

## 🛠️ Installation Scripts
- 📦 Moved all installers into **install_scripts/**:
  - Updated Windows `.bat` and Unix `.sh` scripts with improved error handling  
  - Unified install paths and environment-setup steps 

## 📈 CSV Logger Integration
- 📝 Implemented **csv_logger** module to export captured frames and events to CSV witn hew parser (was a TODO in previous release)  
- 🔄 CSV logging can now be enabled via CLI/GUI flags for post-processing and analytics 

**Full Changelog**: https://github.com/niwciu/ModbusSniffer/compare/v1.0.2...v1.0.3


# v1.0.2 –  What's Changed 🚀

## 📦 Build System
- ⚙️ Added cross-platform build scripts for Windows and Ubuntu using GitHub Actions
- 🖥️ Configured PyInstaller with platform-specific settings and application icon

## 🧾 Documentation
- 📚 Updated README with clearer setup and usage instructions
- 📥 Added instructions on downloading prebuilt executables

## 🖼️ Visual Polish
- 🧊 Added custom application icons for Windows and Linux builds

## 📑 Project Management
- 🆕 Introduced structured `CHANGELOG.md` for tracking changes

**Full Changelog**: https://github.com/niwciu/ModbusSniffer/compare/v1.0.1...v1.0.2

</br></br>

# v1.0.1 – What's Changed 🚀

## 🖥️ GUI Improvements
- 🛠️ Reorganized Settings section and updated to use comboboxes
- 🔌 Added auto-detection for serial devices
- 🧹 Introduced Clear View button for quick UI reset
- 🧾 Added data formatting for improved table data presentation

## ⚙️ Modbus Parser Improvements (New Version)
- 🔧 Refactored the module for better standardization and easier future extensibility
- 🐞 Fixed bugs and applied improvements after validating all functions that the parser can interpret

**Full Changelog**: https://github.com/niwciu/ModbusSniffer/compare/v1.0.0...v1.0.1

</br></br>
# v1.0.0 – Initial Release 🎉

This project is a fork of [BADAndrea ModbusSniffer](https://github.com/BADAndrea/ModbusSniffer)

## This version brings:
- 💻 Code Refactor: Modular architecture with clear separation into modules and classes
- 🛠️ Parser Overhaul: Fully rewritten ModbusParser as a dedicated class
- 🖥️ GUI Added: A basic graphical interface for easier use
- 🔄 CLI → GUI: All command-line functionality integrated into the GUI
- 📋 Frame Table: Real-time view of the latest captured frames
- 🌈 Live Logging: Color-coded request–response pairs; unmatched requests highlighted in red

<div align="center">

---
<img src="https://github.com/user-attachments/assets/f4825882-e285-4e02-a75c-68fc86ff5716" alt="myEmbeddedWayBanerWhiteSmaller"/>

---
</div>