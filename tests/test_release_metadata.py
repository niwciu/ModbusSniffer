"""Release metadata and collision protection regression tests."""
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from release_metadata import release_notes  # noqa: E402
from pypi_guard import missing_files  # noqa: E402


@pytest.fixture
def checkout(tmp_path):
    (tmp_path / "pyproject.toml").write_text(
        '[project]\nname="modbus-sniffer"\nversion="1.1.0"\nrequires-python=">=3.10"\n',
        encoding="utf-8",
    )
    (tmp_path / "CHANGELOG.md").write_text(
        "# Changelog\n\n# v1.1.0 – What’s Changed\n\n## Features\n"
        "- New feature\n\n**Full Changelog**: https://github.com/niwciu/ModbusSniffer/compare/v1.0.3...v1.1.0\n"
        "\n# v1.0.3 – What’s Changed\n- Old change\n", encoding="utf-8"
    )
    return tmp_path


def test_release_notes_exact_section(checkout):
    notes = release_notes("v1.1.0", checkout)
    assert notes.startswith("# v1.1.0")
    assert "New feature" in notes
    assert "Old change" not in notes


@pytest.mark.parametrize("tag", ["v1.0.4", "1.1.0", "v1.1.00"])
def test_version_mismatch(checkout, tag):
    with pytest.raises(ValueError):
        release_notes(tag, checkout)


def test_duplicate_heading(checkout):
    changelog = checkout / "CHANGELOG.md"
    changelog.write_text(changelog.read_text() + "\n# v1.1.0 duplicate\n")
    with pytest.raises(ValueError):
        release_notes("v1.1.0", checkout)


def test_unreleased_changes_rejected(checkout):
    changelog = checkout / "CHANGELOG.md"
    changelog.write_text("## Unreleased\n\n- Not reconciled\n\n" + changelog.read_text())
    with pytest.raises(ValueError):
        release_notes("v1.1.0", checkout)


def test_pypi_guard_partial_and_complete():
    expected = {"wheel": "abc", "sdist": "xyz"}
    assert missing_files(expected, {}) == {"wheel", "sdist"}
    assert missing_files(expected, {"wheel": "abc"}) == {"sdist"}
    assert missing_files(expected, expected) == set()
    with pytest.raises(ValueError):
        missing_files(expected, {"wheel": "different"})
    with pytest.raises(ValueError):
        missing_files(expected, {"unexpected": "abc"})
