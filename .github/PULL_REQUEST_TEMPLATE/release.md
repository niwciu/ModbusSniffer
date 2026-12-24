## Release vX.Y.Z

### 🚀 Feature Enhancements
-

### 🐛 Bug Fixes
-

### 📚 Documentation & CI/CD
-

### Related issues
- Refs #

### Release preparation checklist
- [ ] Branch from green develop and target main.
- [ ] Version, minimum Python and project/package metadata checked.
- [ ] Reconcile Unreleased into the versioned changelog; compare link correct.
- [ ] Verify README links, EN/PL docs and screenshots.
- [ ] Dry-run Build & Release: all CI jobs, wheel/sdist smoke tests and metadata checks pass.
- [ ] Review binary/package/docs artifacts and PyPI Trusted Publisher configuration.
- [ ] Maintainer approval; merge commit into main.
- [ ] Green push CI for the exact main SHA.

### Post-merge release checklist
- [ ] Annotated tag vX.Y.Z identifies the green main SHA.
- [ ] PyPI wheel/sdist published and verified; GitHub Release notes, assets and SHA256SUMS verified.
- [ ] GitHub Pages PL/EN validated.
- [ ] main → develop synchronization merged and CI green.
- [ ] Verify public installation; notify and close fixed external issues only after successful release.
