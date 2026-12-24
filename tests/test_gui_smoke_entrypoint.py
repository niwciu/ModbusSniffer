"""Run the real GUI smoke mode through its module entry point."""
import os
import subprocess
import sys


def test_gui_smoke_entrypoint():
    result = subprocess.run(
        [sys.executable, "-m", "modbus_sniffer.gui", "--smoke-test"],
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
        timeout=20,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
