"""Verify matching PyPI artifact hashes and prepare only unpublished files."""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import time
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from release_metadata import project_version, verify_distributions


def remote_hashes(version):
    url = f"https://pypi.org/pypi/modbus-sniffer/{version}/json"
    try:
        with urlopen(Request(url, headers={"User-Agent": "ModbusSniffer release validation"}), timeout=20) as response:
            result = json.load(response)
    except HTTPError as exc:
        if exc.code == 404:
            return {}
        raise
    return {f["filename"]: f["digests"]["sha256"] for f in result["urls"]}


def expected_hashes(distributions):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in distributions.iterdir()}


def missing_files(expected, actual):
    if set(actual) - set(expected):
        raise ValueError("Unexpected existing PyPI files for this version; investigate before publishing")
    for filename, digest in actual.items():
        if expected[filename] != digest:
            raise ValueError(f"Existing PyPI artifact differs: {filename}. Never overwrite a released version.")
    return set(expected) - set(actual)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("distributions", type=Path)
    parser.add_argument("--pending", type=Path, help="Copy only new artifacts to this directory")
    parser.add_argument("--verify", action="store_true", help="Require all expected hashes to be published")
    args = parser.parse_args()
    verify_distributions(args.distributions)
    version = project_version()["version"]
    expected = expected_hashes(args.distributions)
    attempts = 6 if args.verify else 1
    for attempt in range(attempts):
        try:
            actual = remote_hashes(version)
        except (URLError, TimeoutError) as exc:
            if attempt == attempts - 1:
                parser.exit(1, f"PyPI verification unavailable: {exc}\n")
            time.sleep(10)
            continue
        missing = missing_files(expected, actual)
        if not args.verify or not missing:
            break
        if attempt != attempts - 1:
            time.sleep(10)
    if args.verify and missing:
        parser.exit(1, f"PyPI version incomplete: {sorted(missing)}\n")
    if args.pending:
        args.pending.mkdir(parents=True, exist_ok=True)
        if any(args.pending.iterdir()):
            parser.exit(1, "Pending directory must be empty\n")
        for filename in sorted(missing):
            shutil.copy2(args.distributions / filename, args.pending / filename)
    print(f"PyPI {version}: {len(actual)} matching published artifact(s), {len(missing)} missing.")


if __name__ == "__main__":
    main()
