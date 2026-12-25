"""Keep runnable documentation examples synchronized with the public API."""
from pathlib import Path
import re
import shlex

import pytest

from modbus_sniffer.cli import parse_args

DOCS = Path(__file__).resolve().parents[1] / "docs"


@pytest.mark.parametrize("filename", ["api.md", "api.pl.md"])
def test_api_examples(filename):
    examples = re.findall(r"```python\n(.*?)\n```", (DOCS / filename).read_text(encoding="utf-8"), re.S)
    assert len(examples) == 4
    for example in examples:
        code = compile(example, filename, "exec")
        # Hardware-dependent SerialSnooper example is syntax-checked only.
        if "with SerialSnooper(" not in example:
            exec(code, {})


@pytest.mark.parametrize("filename", ["cli.md", "cli.pl.md"])
def test_cli_examples(filename):
    examples = [line for line in (DOCS / filename).read_text(encoding="utf-8").splitlines()
                if line.startswith("modbus-sniffer ")]
    assert len(examples) == 5
    for example in examples:
        args = parse_args(shlex.split(example)[1:])
        assert args.port
        assert args.baudrate > 0
