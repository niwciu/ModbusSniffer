# ModbusSniffer — roadmap

**Snapshot: 2026-12-27.** Priorities are not release commitments or dates.
See [STATUS.md](STATUS.md) for verified execution state.

## Current development priority

Review [#28 / PR #29](https://github.com/niwciu/ModbusSniffer/pull/29) for the dedicated dual RX architecture:
explicit master/slave taps on one full-duplex RS232 link; independent framing,
direction-aware shared decoding, shared serial settings and one output/log
stream. Preserve the default single-port RS485 path and never transmit.

- [x] Local regressions, two POSIX PTYs, docs, Linux/Windows CI.
- [ ] Actual physical RS232 system feedback and corresponding corrections, if any.
- [ ] Review/approval, integration CI, and separately approved release.
- [ ] Verify distribution channels, close resolved issues, synchronize develop.

Issue [#28](https://github.com/niwciu/ModbusSniffer/issues/28), [discussion #14](https://github.com/niwciu/ModbusSniffer/discussions/14), and PR
acceptance/validation sections hold detailed evidence. Keep limitations about
cross-port arrival order, missing captures and timing honest.

## Future candidates (uncommitted)

The existing [contributor roadmap](../../CONTRIBUTING.md#roadmap) identifies
potential filtering, sorting/searching, configurable log locations,
Modbus TCP and custom function code decoding. These are not current
capabilities or approved work. A future feature needs its own issue/branch,
clear user-facing scope, supported hardware/protocol assumptions and tests.
Do not infer a delivery version/date.

## Cross-cutting gates

- Keep backward-compatible GUI/CLI behavior and documented parsing/logging
  semantics, including accurate exception and register association.
- Treat regression fixtures, PTY simulations, installed package smoke tests
  and physical-device observations as distinct evidence (see [TESTING.md](TESTING.md)).
- Keep English and Polish documentation aligned with the actual version.
- Require green CI at the correct commit, verified packages and approval
  before merging, tagging, publishing to PyPI/GitHub/Pages, or closing a
  release-dependent issue.

Follow [RELEASE.md](../../RELEASE.md) to coordinate the stable channels.
