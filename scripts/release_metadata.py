"""Validate release metadata and extract the exact release notes from CHANGELOG."""
from email.parser import BytesParser
from pathlib import Path
import argparse
import re
import sys
import tarfile
import zipfile

try:
    import tomllib
except ModuleNotFoundError:  # Python 3.10 development tests
    import tomli as tomllib

ROOT = Path(__file__).resolve().parents[1]
VERSION = re.compile(r"\d+\.\d+\.\d+")
HEADING = re.compile(r"^# v(\d+\.\d+\.\d+)(?:\s|$)", re.MULTILINE)


def project_version(root=ROOT):
    with (root / "pyproject.toml").open("rb") as f:
        project = tomllib.load(f)["project"]
    version = project["version"]
    if not VERSION.fullmatch(version):
        raise ValueError(f"Expected a stable X.Y.Z package version, got {version!r}")
    if project["name"] != "modbus-sniffer" or not project.get("requires-python"):
        raise ValueError("Missing or incorrect project name or Python requirement")
    return project


def release_notes(tag, root=ROOT):
    project = project_version(root)
    if tag != f"v{project['version']}":
        raise ValueError(f"Tag {tag!r} does not match pyproject version {project['version']}")
    changelog = (root / "CHANGELOG.md").read_text(encoding="utf-8")
    headings = list(HEADING.finditer(changelog))
    matches = [i for i, heading in enumerate(headings) if f"v{heading.group(1)}" == tag]
    if len(matches) != 1 or matches[0] != 0:
        raise ValueError(f"Expected exactly one topmost CHANGELOG release section for {tag}")
    if re.search(r"^## Unreleased\s*\n\s*[-*]", changelog, re.MULTILINE):
        raise ValueError("Unreleased changes must be reconciled before publishing")
    end = headings[1].start() if len(headings) > 1 else len(changelog)
    notes = changelog[headings[0].start():end].strip()
    if not notes or "\n- " not in notes:
        raise ValueError("Release notes are empty")
    if len(headings) > 1:
        previous = f"v{headings[1].group(1)}"
        if f"/compare/{previous}...{tag}" not in notes:
            raise ValueError("Release notes are missing the matching Full Changelog link")
    return notes + "\n"


def verify_distributions(directory, root=ROOT):
    project = project_version(root)
    files = sorted(Path(directory).iterdir())
    wheels = [p for p in files if p.suffix == ".whl"]
    sdists = [p for p in files if p.name.endswith(".tar.gz")]
    if len(files) != 2 or len(wheels) != 1 or len(sdists) != 1:
        raise ValueError("Expected exactly one wheel and one source distribution")
    version = project["version"]
    if wheels[0].name != f"modbus_sniffer-{version}-py3-none-any.whl":
        raise ValueError(f"Unexpected wheel: {wheels[0].name}")
    if sdists[0].name != f"modbus_sniffer-{version}.tar.gz":
        raise ValueError(f"Unexpected source archive: {sdists[0].name}")
    with zipfile.ZipFile(wheels[0]) as archive:
        metadata = [p for p in archive.namelist() if p.endswith(".dist-info/METADATA")]
        if len(metadata) != 1:
            raise ValueError("Missing wheel metadata")
        wheel_info = archive.read(metadata[0])
    with tarfile.open(sdists[0], "r:gz") as archive:
        member = archive.extractfile(f"modbus_sniffer-{version}/PKG-INFO")
        if member is None:
            raise ValueError("Missing top-level source package metadata")
        source_info = member.read()
    for data in (wheel_info, source_info):
        info = BytesParser().parsebytes(data)
        if info["Name"] != project["name"] or info["Version"] != version:
            raise ValueError("Distribution name/version mismatch")
        if info["Requires-Python"] != project["requires-python"]:
            raise ValueError("Distribution Python requirement mismatch")
    print(f"Verified the wheel and sdist metadata for {project['name']} {version}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="Tag to validate; defaults to v<pyproject version>")
    parser.add_argument("--notes", type=Path, help="Write exact release notes to this file")
    parser.add_argument("--distributions", type=Path, help="Check packaged wheel/sdist metadata")
    args = parser.parse_args()
    try:
        version = project_version()["version"]
        tag = args.tag or f"v{version}"
        notes = release_notes(tag)
        if args.notes:
            args.notes.write_text(notes, encoding="utf-8")
        if args.distributions:
            verify_distributions(args.distributions)
        print(f"Release metadata validated: {tag}")
    except (ValueError, KeyError, OSError) as exc:
        parser.exit(1, f"Release validation failed: {exc}\n")


if __name__ == "__main__":
    main()
