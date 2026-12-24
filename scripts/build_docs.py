"""Build and validate documentation without deploying it."""
import argparse
from html.parser import HTMLParser
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from urllib.parse import unquote, urljoin, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "site"
PRODUCTION_URL = "https://niwciu.github.io/ModbusSniffer/"
LOCALES = ("en", "pl")
PAGES = ("", "installation", "gui", "cli", "architecture", "faq",
         "api", "CONTRIBUTING", "CHANGELOG", "LICENSE")


class Page(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []
        self.ids = set()
        self.lang = None
        self.alternates = {}

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "html":
            self.lang = values.get("lang")
        if values.get("id"):
            self.ids.add(values["id"])
        if tag == "link" and values.get("rel") == "alternate" and values.get("hreflang"):
            self.alternates[values["hreflang"]] = values.get("href")
        for attr in ("href", "src"):
            if values.get(attr):
                self.links.append(values[attr])


def validate(site, site_url=PRODUCTION_URL):
    site = site.resolve()
    base = urlsplit(site_url)
    pages = {}
    for filename in site.rglob("*.html"):
        page = Page()
        page.feed(filename.read_text(encoding="utf-8"))
        pages[filename.resolve()] = page
    errors = set()

    def resolve(filename, link):
        """Apply browser URL resolution using the actual deployment base path."""
        relative = filename.relative_to(site).as_posix()
        if relative.endswith("index.html"):
            relative = relative[:-len("index.html")]
        url = urlsplit(urljoin(urljoin(site_url, relative), link))
        if (url.scheme, url.netloc) != (base.scheme, base.netloc):
            return None, None
        path = unquote(url.path)
        if not path.startswith(base.path):
            return site.parent / "__outside_site__", url.fragment
        resolved = (site / path.removeprefix(base.path)).resolve()
        if resolved.is_dir():
            resolved /= "index.html"
        return resolved, url.fragment

    for filename, page in pages.items():
        for link in page.links:
            resolved, fragment = resolve(filename, link)
            if resolved is None:
                continue
            if not resolved.is_relative_to(site) or not resolved.is_file():
                errors.add((filename.relative_to(site), link, "missing local file"))
            elif fragment and resolved in pages and unquote(fragment) not in pages[resolved].ids:
                errors.add((filename.relative_to(site), link, "missing anchor"))
    # Ensure both locale trees contain every guide and contextual language
    # switching connects the matching pages, not merely an existing file.
    for slug in PAGES:
        for locale in LOCALES:
            directory = site / ("pl" if locale == "pl" else "") / slug
            filename = directory / "index.html"
            page = pages.get(filename)
            if page is None:
                errors.add((filename.relative_to(site), "", "missing locale page"))
                continue
            if page.lang != locale:
                errors.add((filename.relative_to(site), "", "incorrect html language"))
            for alternate in LOCALES:
                link = page.alternates.get(alternate)
                target = site / ("pl" if alternate == "pl" else "") / slug / "index.html"
                if not link or resolve(filename, link)[0] != target:
                    errors.add((filename.relative_to(site), str(link), f"incorrect {alternate} alternate"))

    # Search must index both languages and target valid pages and anchors.
    index_file = site / "search" / "search_index.json"
    if not index_file.is_file():
        errors.add((Path("search/search_index.json"), "", "missing search index"))
    else:
        entries = json.loads(index_file.read_text(encoding="utf-8"))["docs"]
        locations = {entry["location"].split("#")[0] for entry in entries}
        for slug in PAGES:
            for locale in LOCALES:
                expected = ("pl/" if locale == "pl" else "") + (slug + "/" if slug else "")
                if locale == "pl" and slug in ("CHANGELOG", "LICENSE"):
                    # Intentionally shared English source; i18n deduplicates search entries.
                    continue
                if expected not in locations:
                    errors.add((Path("search/search_index.json"), expected, "page missing from search"))
        for entry in entries:
            link = entry["location"]
            target, fragment = resolve(site / "index.html", link)
            if target not in pages or (fragment and unquote(fragment) not in pages[target].ids):
                errors.add((Path("search/search_index.json"), link, "invalid search result"))
    if errors:
        for page, link, reason in sorted(errors):
            print(f"{page}: {link}: {reason}", file=sys.stderr)
        raise SystemExit(1)
    print(f"Validated {len(pages)} rendered HTML pages: links, locale switch, and search index.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--site-url", default=PRODUCTION_URL,
                        help="Deployment base URL (use a root URL for local/private preview)")
    args = parser.parse_args()
    site_url = args.site_url.rstrip("/") + "/"
    base = urlsplit(site_url)
    if base.scheme not in ("http", "https") or not base.netloc or base.query or base.fragment:
        parser.error("--site-url must be an absolute HTTP(S) base URL without query/fragment")
    with tempfile.TemporaryDirectory(prefix="modbus-docs-") as directory:
        stage = Path(directory)
        shutil.copytree(ROOT / "docs", stage / "docs")
        shutil.copytree(ROOT / "docs_overrides", stage / "docs_overrides")
        shutil.copy(ROOT / "mkdocs.yaml", stage)
        for name in ("CHANGELOG.md", "CONTRIBUTING.md"):
            shutil.copy(ROOT / name, stage / "docs" / name)
        license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
        (stage / "docs" / "LICENSE.md").write_text("# License\n\n" + license_text, encoding="utf-8")
        subprocess.run(
            [sys.executable, "-m", "mkdocs", "build", "--strict",
             "--config-file", str(stage / "mkdocs.yaml"), "--site-dir", str(SITE)],
            env={**os.environ, "MKDOCS_SITE_URL": site_url},
            check=True,
        )
    validate(SITE, site_url)


if __name__ == "__main__":
    main()
