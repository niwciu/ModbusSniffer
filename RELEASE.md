# Release procedure

ModbusSniffer releases use a lightweight GitFlow model. Feature and fix PRs
target `develop`; tagged, published releases live in `main`.

## Versioning

Follow [Semantic Versioning](https://semver.org/): PATCH for backward-compatible
bug fixes, MINOR for backward-compatible features, MAJOR for breaking public
API changes. The PyPI version is `X.Y.Z`; the Git tag and GitHub Release name
are `vX.Y.Z`. Never reuse a published version for different files.

## Prerequisites (one-time setup)

- GitHub Actions must be enabled, and GitHub Pages must use GitHub Actions
  as its publishing source.
- In the existing [PyPI project](https://pypi.org/project/modbus-sniffer/),
  configure a [Trusted Publisher](https://docs.pypi.org/trusted-publishers/adding-a-publisher/):
  owner `niwciu`, repository `ModbusSniffer`, workflow filename
  `build_and_release.yaml`, environment `pypi`. No long-lived PyPI token is
  needed. Set suitable deployment protections for the `pypi` environment;
  the workflow on a release tag is the only publisher. Enable 2FA and keep
  account credentials private.
- Only trusted maintainers may create release tags or change release workflows.

## 1. Prepare the release branch

Wait for green CI on the latest `develop`. Resolve release blockers, then
branch `release/X.Y.Z` from that commit. Do not mix unrelated feature work
with release preparation.

- Set `[project].version` in `pyproject.toml` to `X.Y.Z`; review Python
  requirements, metadata, project URLs, dependencies and compatibility.
- Consolidate the unreleased changes in CHANGELOG.md into exactly one
  topmost heading `# vX.Y.Z – What’s Changed 🚀`. Preserve historical entries,
  meaningful emoji categories, issue links and the
  `**Full Changelog**: .../compare/vPREVIOUS...vX.Y.Z` line.
- Ensure README links/images resolve from PyPI. Update version-pinned README
  image and license links to the new tag. Review EN/PL docs and screenshots.
- Use `python scripts/release_metadata.py --tag vX.Y.Z --notes release-notes.md`
  to validate version and generate the exact release notes. Do not commit the
  generated notes file; CHANGELOG.md is authoritative.
- Open a PR `release/X.Y.Z → main` with the release PR template and title
  `Release vX.Y.Z`. Do not use squash/rebase for this merge.

## 2. Dry run and review

Run **Build & Release** manually against `release/X.Y.Z`, leaving
`publish_tag` empty. This mode never publishes, creates a tag or deploys
Pages. It runs the same CI, builds and smoke-tests the exact Linux/Windows archives,
builds the Python wheel and sdist, validates their metadata and README
(`twine check --strict`), tests installing both packages on Python 3.10
and 3.12 and verifies docs in both deployment layouts.

For native binaries, keep the Linux build pinned to Ubuntu 24.04 LTS and review
`packaging/binary-constraints.txt` before updating Qt/PyInstaller. The Linux
ABI audit rejects newer GLIBC requirements and bundled XKB/X11/XCB/Wayland
transport libraries. The required Linux check succeeds only when the exact
archive opens its native X11 GUI in all three distribution containers
(Ubuntu 24.04, Debian 13, Arch Linux); Windows checks the extracted ZIP
with its native Qt platform. Both tests also verify text/CSV destinations
when starting from an unrelated working directory. A build or offscreen test alone cannot replace
these checks.

For local verification:

```bash
python -m pip install -e ".[dev]"
python -m pip install build twine -r requirements-docs.txt
python scripts/release_metadata.py
python -m pytest -q
python -m flake8 src/modbus_sniffer
python -m build --outdir dist/python
python -m twine check --strict dist/python/*
python scripts/release_metadata.py --distributions dist/python
python scripts/build_docs.py
```

All required checks, artifact review and approval must pass before merging
the release PR. After merge, wait for the **push CI on the exact main commit**.

## 3. Publish one immutable tag

Create an annotated tag `vX.Y.Z` on that exact green main commit. Either use
ordinary authenticated Git, or run the explicit **Start Versioned Release**
workflow from `main` with the version tag, full expected main SHA and checked
confirmation. It validates metadata, current main and push CI before creating
the tag. It never moves an existing tag. A GITHUB_TOKEN tag push does not
trigger a second push workflow, so it dispatches the same Build & Release
workflow at the verified tag.

An ordinary tag push also triggers **Build & Release**. A manually dispatched
publication is permitted only from the actual matching tag and with an exact
`publish_tag` input; a release-branch/main dry-run is always nonpublishing.
The workflow validates the tag is reachable from main and matches package
version and changelog, then follows this order:

1. All CI tests, binary builds, documentation builds and package checks.
2. Build and verify wheel and sdist, smoke-test each on Python 3.10 and 3.12.
3. Publish missing artifacts using OIDC; verify **both** PyPI file SHA-256
   hashes against the tested artifacts. Refuse any mismatched existing files.
4. Create GitHub Release using the exact changelog section, Linux TAR.GZ,
   Windows ZIP, wheel, sdist and SHA256SUMS.txt.
5. Publish the exact validated documentation artifact to GitHub Pages,
   only after PyPI and GitHub Release succeed.

These services cannot be updated in one atomic operation. If anything fails,
stop and inspect the failed job. Re-run failed jobs from the **same workflow
run** so it reuses tested artifacts. If PyPI succeeded partially, the guard
skips only files whose hashes match and publishes missing files; any mismatch
requires investigation and a new version if contents have changed. Never delete
or move a publicly released tag or overwrite a package version. Do not run
uncoordinated publication workflows.

## 4. Verify and synchronize

- Verify the newly published [GitHub Release](https://github.com/niwciu/ModbusSniffer/releases),
  archive names and checksums, linked notes and exact tag/commit.
- Verify PyPI version and files. Install with
  `python -m pip install modbus-sniffer==X.Y.Z` in a fresh environment and smoke-test CLI/GUI.
- Verify the published [English](https://niwciu.github.io/ModbusSniffer/) and
  [Polish](https://niwciu.github.io/ModbusSniffer/pl/) docs, navigation and changelog.
- Open and merge a `main → develop` synchronization PR (merge commit);
  keep the released version and history in both branches. A fresh empty
  `## Unreleased` section can be added on develop for the next cycle.
- Confirm CI on develop, then notify and close user-reported issues fixed by
  this verified release. Do not close them merely because a fix was merged.
- Remove the temporary release branch only after all checks succeed.

Record the release, tag SHA and relevant workflow runs in the release PR.
