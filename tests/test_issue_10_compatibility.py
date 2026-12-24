"""Regression coverage for syntax errors on Python 3.10 (#10)."""
import ast
from pathlib import Path

import modbus_sniffer
import pytest


PACKAGE_ROOT = Path(modbus_sniffer.__file__).parent


@pytest.mark.parametrize(
    "source",
    sorted(PACKAGE_ROOT.rglob("*.py")),
    ids=lambda source: str(source.relative_to(PACKAGE_ROOT)),
)
def test_package_source_is_python310_compatible(source):
    """Check all package modules against the oldest tested Python grammar."""
    ast.parse(source.read_bytes(), filename=str(source), feature_version=(3, 10))
