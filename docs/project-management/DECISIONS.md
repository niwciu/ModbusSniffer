# Decisions and engineering constraints

**Recorded: 2026-12-27.** Decisions reflect repository behavior and documented
PR proposals. Pending proposals remain pending.

| ID | Decision and rationale | Evidence / status |
| --- | --- | --- |
| MS-001 | Keep passive RTU monitoring receive-only; the application sends no requests. Default single-port RS485 remains intact. A decoded missing response is not proof of absent transmission. | [Architecture](../architecture.md), [#28](https://github.com/niwciu/ModbusSniffer/issues/28). Existing behavior. |
| MS-002 | Serial baud/parity/timeout choices affect RTU framing, so validate settings and expose actionable connection errors. Persist request state across reads; CRC validity and context govern decoding. | [CHANGELOG](../../CHANGELOG.md), [architecture](../architecture.md). Existing behavior. |
| MS-003 | Dual RX is one RS232 full-duplex link, not two independent networks. Frame each direction independently with CRC and correlate complete frames using one shared parser and bounded cross-port lookahead (50 ms in PR #29). Do not concatenate raw bytes or invent register/address values for unmatched responses. | [#28](https://github.com/niwciu/ModbusSniffer/issues/28), [#29](https://github.com/niwciu/ModbusSniffer/pull/29). Tested proposal, not released; physical feedback outstanding. |
| MS-004 | USB/OS scheduling can reorder observations; timing is not hardware bus observation. Beyond the correlation window or with lost frames, valid-looking same-shape reads may be ambiguous. No claim of perfect correlation or physical isolation. | [#29](https://github.com/niwciu/ModbusSniffer/pull/29), [architecture](../architecture.md). Preserve limitation. |
| MS-005 | Consistent portable binary destinations (executable directory) or installed Python destinations (working directory); explicit absolute API log paths remain supported. Report file creation errors. | [v1.1.1 changelog](../../CHANGELOG.md), [#24](https://github.com/niwciu/ModbusSniffer/issues/24). Released. |
| MS-006 | Python floor 3.10, CI Python 3.10 and 3.12. Linux binary baseline Ubuntu 24.04/glibc 2.39; verify native startup on Ubuntu/Debian/Arch with host graphics libraries and Windows on its own runner. | [pyproject](../../pyproject.toml), [CI](../../.github/workflows/ci.yml). Existing policy. |
| MS-007 | Keep user-facing EN/PL docs and release history synchronized. Build strict MkDocs and links in both hosting and root-preview paths without deploying from feature PRs. | [CONTRIBUTING](../../CONTRIBUTING.md), [docs builder](../../scripts/build_docs.py). Existing policy. |
| MS-008 | Focus feature PRs into `develop`; release branches and approved tag-based CI coordinate exact distribution versions. Keep user issues open until verified publication; simulation/test artifacts alone are not release approval. | [RELEASE](../../RELEASE.md), [fixture and release workflow](../../.github/workflows/build_and_release.yaml). |

Append a dated superseding decision rather than silently deleting old
rationale. Include what changed, context/evidence, trade-offs, constraints,
and which earlier decision is superseded. Never store private user captures,
credentials, personal communications or unsupported assertions here.
