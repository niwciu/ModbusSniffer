# -*- mode: python ; coding: utf-8 -*-
# Build from repository root: pyinstaller --clean packaging/ModbusSniffer-linux.spec
from pathlib import Path
import sys

root = Path(SPECPATH).resolve().parent
sys.path.insert(0, str(root))
from scripts.linux_bundle import filter_binaries

a = Analysis(
    [str(root / "src/modbus_sniffer/gui.py")],
    pathex=[str(root / "src")],
    binaries=[],
    datas=[],
    hiddenimports=["modbus_sniffer.modbus_parser_new"],
    noarchive=False,
)
# PyInstaller collects native dependencies (and corresponding symlinks).
# Do not ship an incomplete system desktop stack with private ABI links.
a.binaries = filter_binaries(a.binaries)
a.datas = filter_binaries(a.datas)
pyz = PYZ(a.pure)
exe = EXE(
    pyz, a.scripts, a.binaries, a.datas, [],
    name="ModbusSniffer",
    console=True,
    upx=False,
)
