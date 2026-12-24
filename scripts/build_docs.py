"""Build the released docs source with no deployment; validate local links."""
from html.parser import HTMLParser
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if values.get("id"):
            self.ids.add(values["id"])
        for attr in ("href", "src"):
            if values.get(attr):
                self.links.append(values[attr])


def validate(site):
    pages = {}
    for filename in site.rglob("*.html"):
        page = Page()
        page.feed(filename.read_text(encoding="utf-8"))
        pages[filename.resolve()] = page
    assert (site / "index.html").resolve() in pages
    assert (site / "pl" / "index.html").resolve() in pages
    errors = set()
    for filename, page in pages.items():
        for link in page.links:
            target = urlsplit(link)
            if target.scheme or target.netloc:
                continue
            path = unquote(target.path)
            if path.startswith("/ModbusSniffer/"):
                resolved = (site / path.removeprefix("/ModbusSniffer/")).resolve()
            elif path:
                resolved = (filename.parent / path).resolve()
            else:
                resolved = filename
            if resolved.is_dir():
                resolved /= "index.html"
            if not resolved.is_relative_to(site.resolve()) or not resolved.exists():
                errors.add((filename.relative_to(site), link, "missing local file"))
            elif target.fragment and resolved in pages and unquote(target.fragment) not in pages[resolved].ids:
                errors.add((filename.relative_to(site), link, "missing anchor"))
    if errors:
        for page, link, reason in sorted(errors):
            print(f"{page}: {link}: {reason}", file=sys.stderr)
        raise SystemExit(1)
    print(f"Validated {len(pages)} rendered HTML pages and their local links.")


def main():
    with tempfile.TemporaryDirectory(prefix="modbus-docs-") as directory:
        stage = Path(directory)
        shutil.copytree(ROOT / "docs", stage / "docs")
        shutil.copy(ROOT / "mkdocs.yaml", stage)
        for name in ("CHANGELOG.md", "CONTRIBUTING.md"):
            shutil.copy(ROOT / name, stage / "docs" / name)
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        (stage / "docs" / "LICENSE.md").write_text("# License\n\n" + license_text, encoding="utf-8")
        subprocess.run(
            [sys.executable, "-m", "mkdocs", "build", "--strict",
             "--config-file", str(stage / "mkdocs.yaml"), "--site-dir", str(SITE)],
            check=True,
        )
    validate(SITE)


if __name__ == "__main__":
    main()
