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


def test_gui_smoke_entrypoint_writes_logs_in_working_directory(tmp_path):
    result = subprocess.run(
        [sys.executable, "-m", "modbus_sniffer.gui", "--smoke-test", "--smoke-test-logs"],
        cwd=tmp_path,
        env={**os.environ, "QT_QPA_PLATFORM": "offscreen"},
        timeout=20,
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0, result.stderr
    log_file, = (tmp_path / "logs").glob("*.log")
    csv_file, = (tmp_path / "csv_logs").glob("*.csv")
    assert "Log path smoke test" in log_file.read_text()
    assert "smoke,1,READ,42" in csv_file.read_text()
