"""Dependency-free project management handoff integrity check (Python 3.10+)."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
DOCS = ROOT / "docs" / "project-management"
REQUIRED = ("README.md", "STATUS.md", "ROADMAP.md", "DECISIONS.md", "TESTING.md")
FILES = (ROOT / "AGENTS.md", *(DOCS / name for name in REQUIRED))
LINK = re.compile(r"(?<!!)\[[^\]\n]+\]\(([^\s)]+)\)")
errors: list[str] = []
checked = 0

for path in FILES:
    if not path.is_file():
        errors.append(f"{path.relative_to(ROOT)}: missing required file")
        continue
    content = path.read_text(encoding="utf-8")
    if not content.strip():
        errors.append(f"{path.relative_to(ROOT)}: empty file")
        continue
    if path == FILES[0]:
        for name in REQUIRED:
            if f"docs/project-management/{name}" not in content:
                errors.append(f"AGENTS.md: missing startup reference to {name}")
    elif path.name == "STATUS.md" and not re.search(
            r"\b\d{4}-\d{2}-\d{2}\b", content):
        errors.append("STATUS.md: missing dated snapshot")
    for href in LINK.findall(content):
        parsed = urlsplit(href)
        if parsed.scheme or parsed.netloc or not parsed.path:
            continue  # remote links and same-document anchors are not fetched
        target = (path.parent / unquote(parsed.path)).resolve()
        checked += 1
        if not target.is_relative_to(ROOT) or not target.exists():
            errors.append(f"{path.relative_to(ROOT)}: invalid local link {href}")

if errors:
    print("\n".join(errors), file=sys.stderr)
    raise SystemExit(1)
print(f"Verified {len(FILES)} handoff files and {checked} local link targets.")
