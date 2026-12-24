"""Policy and ABI audit for the Linux one-file release binary (issue #24)."""
import argparse
from pathlib import Path
import re
import subprocess
from tempfile import TemporaryDirectory

# Keep the entire XKB/X11/XCB/Wayland transport family on the host. In
# particular libxkbcommon and libxkbcommon-x11 share private ABI, despite
# independent SONAMEs. Mixing system and frozen versions may abort in Qt.
_HOST_LIBRARY = re.compile(
    r"^(?:libxkbcommon(?:-x11)?|libxcb(?:-[\w-]+)?|"
    r"libX(?:11(?:-xcb)?|au|dmcp|ext|render|i|randr|fixes|cursor|inerama|ss|tst|composite|damage)|"
    r"libwayland-(?:client|server|cursor|egl))\.so(?:\..*)?$"
)
BASELINE = (2, 39)  # Ubuntu 24.04 LTS


def is_host_library(name):
    return bool(_HOST_LIBRARY.fullmatch(Path(name).name))


def filter_binaries(entries):
    """Filter PyInstaller TOC entries, including root symlinks."""
    return [entry for entry in entries if not is_host_library(entry[0])]


def required_glibc(version_info):
    """Return GNU libc symbol versions required by the ELF, not definitions."""
    needs = version_info.partition("Version needs section")[2]
    return {tuple(map(int, match.split("."))) for match in re.findall(r"Name: GLIBC_(\d+\.\d+)", needs)}


def audit_binary(binary):
    # Import only for the packaging audit; ordinary project tests need no
    # access to PyInstaller internals beyond this release-tool dependency.
    from PyInstaller.archive.readers import CArchiveReader

    archive = CArchiveReader(str(binary))
    host_libs = sorted(name for name in archive.toc if is_host_library(name))
    if host_libs:
        raise ValueError(f"Host libraries accidentally bundled: {host_libs}")

    def check_elf(path, display_name):
        result = subprocess.run(
            ["readelf", "--version-info", str(path)], check=True,
            text=True, capture_output=True,
        )
        versions = required_glibc(result.stdout)
        if versions and max(versions) > BASELINE:
            raise ValueError(f"{display_name} requires GLIBC_{'.'.join(map(str, max(versions)))}; baseline is 2.39")

    check_elf(binary, binary.name)
    with TemporaryDirectory() as workdir:
        candidate = Path(workdir) / "library"
        for name, metadata in archive.toc.items():
            # CArchiveReader typecode is the last tuple entry. All actual
            # binary payloads are ELF; do not extract data or follow symlinks.
            if metadata[-1] != "b":
                continue
            data = archive.extract(name)
            if data.startswith(b"\x7fELF"):
                candidate.write_bytes(data)
                check_elf(candidate, name)
    print(f"Linux ABI audit passed: no bundled host desktop libraries; GLIBC <= {'.'.join(map(str, BASELINE))}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", type=Path)
    args = parser.parse_args()
    audit_binary(args.binary)


if __name__ == "__main__":
    main()
