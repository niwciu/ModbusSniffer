# Repository working instructions

These instructions apply throughout the repository. Codex loads root-level
`AGENTS.md` automatically for work in this checkout; other contributors and
automation should use the same startup and handoff checklist.

## Start every task or resumed task

1. Read [project-management index](docs/project-management/README.md),
   [status](docs/project-management/STATUS.md),
   [decisions](docs/project-management/DECISIONS.md) and
   [roadmap](docs/project-management/ROADMAP.md). Read the relevant sections
   of [testing and release runbook](docs/project-management/TESTING.md)
   before making changes.
2. Check the current branch and working tree, and verify live issue, PR,
   release and CI state relevant to the task. The dated snapshot is context,
   not authorization or a replacement for live evidence.
3. Establish scope and acceptance criteria; preserve unrelated changes.
   Use a focused working branch targeting the appropriate development lane.
   Follow the existing release procedure and contribution rules.

## During work

- Record significant decisions, evidence, assumptions, limitations and open questions.
  Use `DECISIONS.md` for durable choices and `STATUS.md` for current state.
- Keep confidential captures, unpublished proprietary artifacts, credentials
  and personal/internal information out of public repository records.
- Do not silently change project scope, claim verification without evidence,
  or treat a green test run as approval to merge or publish.

## Before handoff / PR

- Run relevant tests using `TESTING.md`; record the actual commands, result,
  tested commit, test coverage/limitations and CI or artifact links.
- Update `STATUS.md` and any affected `DECISIONS.md`, `ROADMAP.md` or
  `TESTING.md` in the focused PR or a corresponding documentation-only PR.
  If a record is unaffected, leave it unchanged. Update the snapshot date
  only when the recorded facts have actually been verified.
- Keep unresolved issues and acceptance gates visible. Report outstanding
  checks; do not merge, publish, tag, or close release-dependent issues
  without maintainer approval.

A durable handoff is one that another contributor can resume from these files
and linked evidence without needing the previous chat history.


Apply the [definition of done](docs/project-management/README.md#definition-of-done):
reproduction/regression, evidence or stated uncertainty, relevant test/lint/build/audit/CI,
independent review for significant risk and handoff update/check. Keep task context
small: consult the relevant sources, not obsolete analyses or every project file.
