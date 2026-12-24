"""Smoke-test pip-installed console scripts with an isolated Python process."""
import os
from pathlib import Path
import runpy
import subprocess
import sys
import sysconfig
from tempfile import TemporaryDirectory

from PyQt6.QtCore import QTimer
from PyQt6.QtWidgets import QApplication

import modbus_sniffer
from modbus_sniffer.gui import GUIApp


def main():
    package = Path(modbus_sniffer.__file__).resolve()
    site_packages = Path(sysconfig.get_path("purelib")).resolve()
    assert package.is_relative_to(site_packages), f"Not testing installed package: {package}"
    scripts = Path(sysconfig.get_path("scripts"))

    # Launch from outside the checkout so no repository files mask a
    # missing package module or broken entry point.
    with TemporaryDirectory() as workdir:
        subprocess.run(
            [str(scripts / "modbus-sniffer"), "--help"],
            cwd=workdir,
            check=True,
            timeout=30,
        )
        os.chdir(workdir)
        original_exec = QApplication.exec
        event_loop_reached = False

        def exec_and_quit():
            nonlocal event_loop_reached
            app = QApplication.instance()
            assert any(
                isinstance(window, GUIApp) and window.isVisible()
                for window in app.topLevelWidgets()
            ), "GUI entry point did not display its main window"
            event_loop_reached = True
            QTimer.singleShot(0, app.quit)
            return original_exec()

        QApplication.exec = staticmethod(exec_and_quit)
        try:
            gui_script = scripts / "modbus-sniffer-gui"
            sys.argv = [str(gui_script)]
            try:
                runpy.run_path(str(gui_script), run_name="__main__")
            except SystemExit as error:
                assert error.code == 0, f"GUI exited with {error.code}"
            assert event_loop_reached, "GUI entry point did not reach the Qt event loop"
        finally:
            QApplication.exec = original_exec

    print(f"Installed CLI and GUI startup passed on Python {sys.version.split()[0]}")


if __name__ == "__main__":
    main()
