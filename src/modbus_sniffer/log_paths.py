"""Common destination for text and CSV capture logs."""
import sys
from pathlib import Path


def resolve_log_directory(output_dir):
    """Resolve relative outputs against the same base in GUI and CLI.

    A frozen portable executable writes beside the actual executable; a
    Python installation writes in the working directory. Explicit absolute
    directories supplied by API callers remain unchanged.
    """
    directory = Path(output_dir)
    if directory.is_absolute():
        return directory
    base = Path(sys.executable).resolve().parent if getattr(sys, "frozen", False) else Path.cwd()
    return base / directory
