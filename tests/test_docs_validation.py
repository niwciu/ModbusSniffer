"""Regression tests for the documentation build's deployment-base checks."""
import importlib.util
import json
from pathlib import Path

import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_docs.py"
SPEC = importlib.util.spec_from_file_location("build_docs", SCRIPT)
build_docs = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(build_docs)


def make_site(root, base_path):
    entries = []
    for slug in build_docs.PAGES:
        for locale in build_docs.LOCALES:
            route = ("pl/" if locale == "pl" else "") + (slug + "/" if slug else "")
            path = root / route / "index.html"
            path.parent.mkdir(parents=True, exist_ok=True)
            en = base_path + (slug + "/" if slug else "")
            pl = base_path + "pl/" + (slug + "/" if slug else "")
            path.write_text(
                f'<html lang="{locale}"><head>'
                f'<link rel="alternate" hreflang="en" href="{en}">'
                f'<link rel="alternate" hreflang="pl" href="{pl}">'
                '</head><body><h1 id="heading">Heading</h1></body></html>',
                encoding="utf-8",
            )
            entries.append({"location": route + "#heading"})
    search = root / "search" / "search_index.json"
    search.parent.mkdir()
    search.write_text(json.dumps({"docs": entries}), encoding="utf-8")


@pytest.mark.parametrize("base_path", ["/", "/ModbusSniffer/"])
def test_correct_deployment_base(tmp_path, base_path):
    make_site(tmp_path, base_path)
    build_docs.validate(tmp_path, "https://example.test" + base_path)


def test_wrong_language_switch_rejected_for_root_preview(tmp_path):
    make_site(tmp_path, "/ModbusSniffer/")
    with pytest.raises(SystemExit):
        build_docs.validate(tmp_path, "https://example.test/")


def test_invalid_search_anchor_rejected(tmp_path):
    make_site(tmp_path, "/")
    index = tmp_path / "search" / "search_index.json"
    data = json.loads(index.read_text())
    data["docs"].append({"location": "pl/gui/#missing"})
    index.write_text(json.dumps(data))
    with pytest.raises(SystemExit):
        build_docs.validate(tmp_path, "https://example.test/")
