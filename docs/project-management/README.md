# Project management

This folder is the repository's working handoff for maintainers and contributors,
including automated coding agents. It records public engineering facts,
decisions, priorities, and reproducible verification. It is not a product
release announcement or a commitment to implement every idea.

| File | Purpose |
| --- | --- |
| [STATUS.md](STATUS.md) | Dated snapshot: released baseline, active work, acceptance gates, and next actions |
| [ROADMAP.md](ROADMAP.md) | Prioritized lanes and dependency/release gates; links to detailed plans |
| [DECISIONS.md](DECISIONS.md) | Durable technical/process decisions, rationale, and constraints |
| [TESTING.md](TESTING.md) | Reproducible validation and release runbook; links to authoritative workflows |

Start here for every new or resumed task. See the [startup and handoff
instructions](../../AGENTS.md), then read the current snapshot and decisions,
and verify live GitHub issue/PR and CI state. Follow the relevant roadmap and
runbook sections rather than duplicating their detailed technical plans.

## Maintenance rule

Update the affected records as part of the task/PR (or a linked, focused
documentation PR). Include date, issue/PR, branch or exact commit, actual test
results, gaps, and actionable next step. Changes to enduring decisions should
retain their rationale and note any superseding decision; historical status
changes are available through Git history. Do not copy entire issue threads,
build logs, private conversations, credentials or confidential user artifacts.

A draft or individually green PR, test artifact, and published release are
different states. The links in these files are evidence; GitHub Issues, PRs,
Actions, tags, and published release assets remain authoritative. Refresh
those before making consequential decisions.

## Handoff checklist

- [ ] Status reflects the actual release and open PR / issue state.
- [ ] Scope, decisions, limitations, and next action are recorded.
- [ ] Test commands executed, tested commit, CI/artifact links, skips and failures are documented.
- [ ] Any unverified assumptions or external-feedback gates remain explicit.
- [ ] No unrelated/private changes; no release or merge without approval.

The [contributing guide](../../CONTRIBUTING.md), [user-facing
architecture guide](../architecture.md), [changelog](../../CHANGELOG.md),
and [release procedure](../../RELEASE.md) remain authoritative for
contributor workflow, product behavior and release history. This
repository-only folder is excluded from the generated bilingual
user documentation site, avoiding misleading unreleased features in
published product documentation.

## Definition of done

- Reproduce the reported behavior where relevant; use a minimal, sanitized
  representative fixture and add regression coverage before claiming a fix.
- Ground important assertions in repository files, exact commits, actual
  test output or linked primary evidence. Mark uncertain or unverified
  conclusions; do not infer missing data or success.
- Run relevant lint, tests, production build, security/dependency audit and
  CI from the tested branch. Record exact scope/results and explain skips,
  failures and environmental limits; do not claim a check that did not run.
- For material risk or complex changes, obtain an independent review focused
  on regressions, assumptions, security and acceptance criteria.
- Refresh the affected handoff records, then run the deterministic
  documentation integrity check:
  `python .github/scripts/check-project-management.py` (Python 3.10+).
  A minor change that does not alter project status/decisions need not rewrite
  them. Keep context small: start from these records, open only relevant
  files and revisit past analysis only when new evidence or scope requires it.
