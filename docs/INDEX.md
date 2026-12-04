# Documentation index

This page is the navigation map for the RTL8812EU / GL-AR300M NAND project. It is intentionally short so a new AI or developer session can orient itself without loading the full project history.

## Start a new session

Read these in order:

1. **[Development handoff](development.md)** — authoritative hardware facts, current build state, immediate next action, safety boundaries, and acceptance criteria.
2. **This index** — documentation map and context-loading rules.
3. **[Current build log](build-log.md)** — concise recent run ledger.

Then inspect only the source file, workflow step, or helper script needed for the next task.

### Preserve context-window capacity

- Do not read the archive during routine startup.
- Do not load complete historical logs into the working context.
- Prefer summaries, exact run IDs, commit SHAs, and short log excerpts.
- Retrieve archived material only when a specific historical decision, regression, or evidence needs verification.
- After a work session, update the handoff only if the current state/next action changed; add one concise build-log entry for a new run. Avoid duplicating facts across documents.
- Keep this index and the handoff small. The archive is cold storage, not a second active documentation set.

## Active documentation

| File | Purpose | When to read |
|---|---|---|
| [development.md](development.md) | Single current operational handoff and source of truth | Every new development session |
| [build-log.md](build-log.md) | Compact run ledger and immediate build evidence | Before/after reviewing CI |
| [INDEX.md](INDEX.md) | Documentation navigation and reading policy | When locating project documentation |
| [../README.md](../README.md) | Repository front page and scope | First-time repository orientation |
| [../.github/workflows/build-gl-ar300m-nand.yml](../.github/workflows/build-gl-ar300m-nand.yml) | Actual GitHub Actions build pipeline | When diagnosing or changing CI |
| [../.github/workflows/report-build-status.yml](../.github/workflows/report-build-status.yml) | Completion-event reporter to GitHub issue #1 | When diagnosing build notifications |
| [GitHub issue #1](https://github.com/wildblue/rtl8812eu/issues/1) | Durable success/failure event feed for ChatGPT's scheduled checker | When reviewing new run notifications |
| [../configs/gl-ar300m-nand-kernel.config](../configs/gl-ar300m-nand-kernel.config) | Kernel config fragment | When investigating generated kernel ABI |
| [../package/rtl8812eu/Makefile](../package/rtl8812eu/Makefile) | OpenWrt package recipe | When diagnosing driver build/package behavior |
| [../scripts/import-firmware-package-selections.py](../scripts/import-firmware-package-selections.py) | Firmware opkg inventory importer | When changing firmware package selection reconstruction |

## Archive

Archived files are retained unchanged as historical evidence. They are not current instructions and may contain superseded status, stale schedules, or obsolete next steps. Always prefer the active handoff and latest run data.

| Archived file | Original purpose | Retrieval reason |
|---|---|---|
| [archive/development-history-through-2026-12-04.md](archive/development-history-through-2026-12-04.md) | Former large development status and accumulated session notes | Historical decisions, technical fixes, or earlier target assessments |
| [archive/build-log-through-2026-12-04.md](archive/build-log-through-2026-12-04.md) | Full chronological build log | Exact evidence from older Actions runs |
| [archive/scheduled-tasks-history-through-2026-12-04.md](archive/scheduled-tasks-history-through-2026-12-04.md) | Former task schedule and completion notes | Audit of prior reminders/automation plans only |
| [archive/feedback-requests-history-through-2026-12-04.md](archive/feedback-requests-history-through-2026-12-04.md) | Former user feedback/decision requests | Historical decision trail only |
| [archive/upstream-driver-readme.md](archive/upstream-driver-readme.md) | Original upstream-oriented driver usage/readme | Chipset features, driver usage, hardware notes |

## File ownership rules

- **README.md:** short public repository overview and entry links; no running task diary.
- **development.md:** current facts, status, next action, constraints, and acceptance criteria; no chronological history.
- **build-log.md:** concise run ledger; no duplicated full development narrative.
- **INDEX.md:** navigation and context-loading rules only.
- **archive/**: immutable historical copies; do not edit to represent current state.
