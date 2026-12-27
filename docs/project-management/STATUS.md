# ModbusSniffer — current status

**Verified snapshot: 2026-12-27.** Verify live links before resuming; see
[roadmap](ROADMAP.md) and [decisions](DECISIONS.md).

## Baselines

- Stable: [v1.1.1](https://github.com/niwciu/ModbusSniffer/releases/tag/v1.1.1), with log destination and Linux
  binary compatibility fixes (#24). See [changelog](../../CHANGELOG.md).
- `develop` at `43821f7` is synchronized after v1.1.1 ([#27](https://github.com/niwciu/ModbusSniffer/pull/27));
  feature branches normally target `develop`.
- Released functionality is passive single-port RTU capture (GUI and CLI);
  the RS232 dual-RX implementation below is not published.

## Open work

| Item / branch | Observed state | Evidence / next action |
| --- | --- | --- |
| [#28 dedicated RS232 dual-port RX](https://github.com/niwciu/ModbusSniffer/issues/28), [PR #29](https://github.com/niwciu/ModbusSniffer/pull/29), `feature/28-rs232-dual-rx` → `develop` | Implementation and regression tests pass. Open, not merged; real hardware feedback pending. | 260 local tests including 40 new cases, two actual POSIX PTYs exercised, strict bilingual docs passed. [CI #51845040715](https://github.com/niwciu/ModbusSniffer/actions/runs/51845040715): 9 jobs passed. [Linux](https://github.com/niwciu/ModbusSniffer/actions/runs/51845040715/artifacts/17871004317) and [Windows](https://github.com/niwciu/ModbusSniffer/actions/runs/51845040715/artifacts/17871354313) test artifacts. See [discussion #14](https://github.com/niwciu/ModbusSniffer/discussions/14#discussioncomment-20746563) for physical-test request. Do not release or merge on simulation alone. |

All other issues are closed at the snapshot. Check live [issues](https://github.com/niwciu/ModbusSniffer/issues)
and [pull requests](https://github.com/niwciu/ModbusSniffer/pulls) before acting. Test artifacts are not stable releases.

## Recent completed work

- v1.1.1 validated Linux binary startup on Ubuntu 24.04/Debian 13/Arch
  and Windows; text/CSV destinations consistent with portable executable
  location or Python working directory. History: [#24](https://github.com/niwciu/ModbusSniffer/issues/24),
  [CHANGELOG](../../CHANGELOG.md).
- v1.1.0 introduced low/custom baud presets, parity-aware timing,
  Python 3.10 compatibility, missing-response parser handling and FC23/exception
  fixes, GUI/doc improvements, CI and reproducible release pipeline.
  Exact issue links and distribution history are in the changelog.
- Bilingual Docs / GitHub Pages describe released behavior; development docs
  remain branch-specific until publication.

## Immediate handoff

1. Await feedback from a physical RS232 system using the test package.
   Confirm adapter topology, serial parameters and actual transaction
   results; do not substitute PTY simulation for hardware.
2. If feedback finds defects, fix on a focused branch, add regression
   coverage and re-run CI. Preserve default single-port RS485 and passive
   behavior. Review and obtain approval before merge/release.
3. Follow the [release runbook](TESTING.md) and [root release procedure](../../RELEASE.md)
   to verify all required outputs; keep issue #28 open until its verified release.
4. Maintain [decisions](DECISIONS.md) and [roadmap](ROADMAP.md) as work advances.

A missing decoded response does not prove no reply was sent on the wire;
USB/host arrival ordering is not calibrated bus timing.
