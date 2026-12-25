"""Regression coverage for issue #24: no split native-library families."""
import importlib.util
from pathlib import Path
import pytest

SPEC = importlib.util.spec_from_file_location(
    "linux_bundle", Path(__file__).resolve().parents[1] / "scripts" / "linux_bundle.py"
)
bundle = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(bundle)


@pytest.mark.parametrize("name", [
    "libxkbcommon.so.0", "libxkbcommon-x11.so.0",
    "PyQt6/Qt6/lib/libxkbcommon.so.0.13.3", "libxcb-xkb.so.1",
    "libxcb.so.1", "libX11-xcb.so.1", "libX11.so.6", "libwayland-client.so.0",
])
def test_host_libraries_excluded(name):
    assert bundle.is_host_library(name)


@pytest.mark.parametrize("name", ["libQt6XcbQpa.so.6", "libqxcb.so", "libpython3.12.so.1.0", "libserialport.so"])
def test_qt_and_application_libraries_retained(name):
    assert not bundle.is_host_library(name)


def test_filter_includes_symlinks():
    entries = [
        ("libxkbcommon.so.0", "/lib/libxkbcommon.so.0.13.3", "BINARY"),
        ("libxkbcommon-x11.so.0", "path/libxkbcommon-x11.so.0", "SYMLINK"),
        ("PyQt6/Qt6/lib/libQt6Gui.so.6", "/qt/libQt6Gui.so.6", "BINARY"),
    ]
    assert bundle.filter_binaries(entries) == entries[2:]


def test_glibc_audit_reads_requirements_only():
    sample = """Version definition section '.gnu.version_d':
      Name: GLIBC_2.99
Version needs section '.gnu.version_r':
      Name: GLIBC_2.38
      Name: GLIBC_2.43
      Name: GLIBC_PRIVATE
"""
    versions = bundle.required_glibc(sample)
    assert versions == {(2, 38), (2, 43)}
    assert max(versions) > bundle.BASELINE
