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

- [Parallel development operating model](parallel-development.md) — active workstreams, isolated branches, scheduling, and integration gates.
- [Vendor SDK MODPOST investigation](vendor-sdk-modpost-2026-12-08.md) — cfg80211 symbol-provider analysis and required symvers chain.
- [Vendor SDK run #19 update](vendor-sdk-run19-update-2026-12-08.md) — last completed build evidence and MODPOST failure.
- [cfg80211 provider experiment](vendor-modpost-experiment-2026-12-08.md) — isolated workflow and package dependency changes.
- [Vendor SDK run #20 metadata failure](vendor-sdk-run20-metadata-failure-2026-12-08.md) — stale bool/tristate package metadata diagnosis and correction.
- [Vendor SDK run #21 metadata rescan](vendor-sdk-run21-metadata-rescan-2026-12-08.md) — regenerated metadata assertion outcome and next diagnostic.
- [Vendor SDK run #22 Kconfig conflict](vendor-sdk-run22-kconfig-conflict-2026-12-08.md) — bool/tristate conflict and package-selection correction.

| File | Purpose | When to read |
|---|---|---|
| [development.md](development.md) | Single current operational handoff and source of truth | Every new development session |
| [build-log.md](build-log.md) | Compact run ledger and immediate build evidence | Before/after reviewing CI |
| [INDEX.md](INDEX.md) | Documentation navigation and reading policy | When locating project documentation |
| [tools/README.md](tools/README.md) | Termux/Linux ABI and configuration discovery utilities | Installing and using helper scripts |\n| [tools/owrt-abi](tools/owrt-abi) | ABI calculator | Checking candidate `.config.set` files |\n| [tools/owrt-config-find](tools/owrt-config-find) | Recursive configuration candidate finder | Searching SDK/build trees |\n| [external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf](external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf) | Owner-supplied upstream OpenWrt build guide; ABI caveat documented in handoff | General build reference only |\n| [../README.md](../README.md) | Repository front page and scope | First-time repository orientation |
| [hardware/gl-ar300m-uboot-environment.md](hardware/gl-ar300m-uboot-environment.md) | Owner-supplied U-Boot environment snapshot, boot/network settings, and recovery-command safety notes | Hardware/bootloader reference only; never treat captured flash commands as instructions |
| [../.github/workflows/build-gl-ar300m-nand.yml](../.github/workflows/build-gl-ar300m-nand.yml) | Actual GitHub Actions build pipeline and completion notifier | When diagnosing CI or status notifications |
| [../configs/README.md](../configs/README.md) | Provenance, classification, and integration status of the captured kernel configuration | When working on kernel config/ABI integration |
| [../configs/gl-ar300m-nand-kernel.config](../configs/gl-ar300m-nand-kernel.config) | Complete captured Linux 5.10.176 kernel `.config` for the GL-AR300M NAND | Kernel config reference and comparison |
| [../package/rtl8812eu/Makefile](../package/rtl8812eu/Makefile) | OpenWrt package recipe | When diagnosing driver build/package behavior |
| [../scripts/import-firmware-package-selections.py](../scripts/import-firmware-package-selections.py) | Firmware opkg inventory importer | When changing firmware package selection reconstruction |

## Tools and external references\n\nHelper scripts are documented in [tools/README.md](tools/README.md). The external build guide is stored unchanged under [external/](external/).\n\n## Archive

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
