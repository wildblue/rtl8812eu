# Documentation index

This page is the navigation map for the **wb8812xx unified wireless video radio platform**. It is intentionally short so a new AI or developer session can orient itself without loading the full project history.

## Start a new session

Read these in order:

1. **[Platform architecture and roadmap](platform-architecture.md)** — current project mission, implementation strategy, candidate backends, kernel/SoC strategy, WFB-NG integration, validation gates and milestones.
2. **[OpenIPC legacy target profiles](openipc-targets.md)** — audited FH8852V200 and SSC338Q Buildroot, CPU, ABI, kernel and USB configurations.
3. **[Upstream source baseline](upstream-baseline.md)** — exact upstream commits and initial audit observations.
4. **[This index](INDEX.md) — documentation map and context-loading rules.
5. **[GL-AR300M development handoff](development.md) — detailed operational facts for the existing RTL8812EU / OpenWrt 5.10.176 workstream.
6. **[Current build log](build-log.md) — run ledger when continuing that build workstream.

The platform architecture document defines the overall project direction. The GL-AR300M handoff remains the detailed record for that specific legacy workstream; do not treat it as the full project roadmap.

### Preserve context-window capacity

- Do not read the archive during routine startup.
- Do not load complete historical logs into the working context.
- Prefer summaries, exact run IDs, commit SHAs, and short log excerpts.
- Retrieve archived material only when a specific historical decision, regression, or evidence needs verification.
- After a work session, update the handoff only if the current state/next action changed; add one concise build-log entry for a new run. Avoid duplicating facts across documents.
- Keep this index and the handoff small. The archive is cold storage, not a second active documentation set.

## Active documentation

- [Platform architecture and roadmap](platform-architecture.md) — authoritative project mission, userspace/kernel backend strategy, OpenIPC targets, WFB-NG integration and milestones.
- [OpenIPC legacy target profiles](openipc-targets.md) — actual Fullhan FH8852V200 and SigmaStar SSC338Q target configurations.
- [Upstream source baseline](upstream-baseline.md) — exact source pins, licenses, and initial upstream audit findings.
- [Parallel development operating model](parallel-development.md) — active workstreams, isolated branches, scheduling, and integration gates.

| File | Purpose | When to read |
|---|---|---|
| [platform-architecture.md](platform-architecture.md) | Overall project architecture and roadmap | Every new project session |
| [openipc-targets.md](openipc-targets.md) | Audited legacy camera Buildroot profiles and compatibility gates | Before selecting a cross-build target |
| [upstream-baseline.md](upstream-baseline.md) | Pinned upstream commits and source audit notes | Before source imports, updates or integration work |
| [development.md](development.md) | Operational handoff for the existing GL-AR300M RTL8812EU workstream | When continuing that build/package work |
| [sdk-4.3.6-inspection.md](sdk-4.3.6-inspection.md) | GL.iNet 4.3.6 SDK archive, kernel tree, Termux host limits and config-generation findings | When working on the vendor SDK path |
| [abi-reconstruction.md](abi-reconstruction.md) | Kernel package ABI provenance and forensic analysis | When investigating kernel config hashes |
| [build-log.md](build-log.md) | Compact run ledger and immediate build evidence | Before/after reviewing legacy CI |
| [parallel-development.md](parallel-development.md) | Branch/workstream ownership and integration rules | When splitting or integrating work |
| [tools/README.md](tools/README.md) | Termux/Linux ABI and configuration discovery utilities | Installing and using helper scripts |
| [tools/owrt-abi](tools/owrt-abi) | ABI calculator | Checking candidate `.config.set` files |
| [tools/owrt-config-find](tools/owrt-config-find) | Recursive configuration candidate finder | Searching SDK/build trees |
| [external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf](external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf) | Owner-supplied upstream OpenWrt build guide; ABI caveat documented in handoff | General build reference only |
| [../README.md](../README.md) | Repository front page and scope | First-time repository orientation |
| [hardware/gl-ar300m-uboot-environment.md](hardware/gl-ar300m-uboot-environment.md) | Owner-supplied U-Boot environment snapshot, boot/network settings, and recovery-command safety notes | Hardware/bootloader reference only; never treat captured flash commands as instructions |
| [../.github/workflows/build-gl-ar300m-nand.yml](../.github/workflows/build-gl-ar300m-nand.yml) | Actual GitHub Actions build pipeline and completion notifier | When diagnosing legacy CI |
| [../configs/README.md](../configs/README.md) | Provenance, classification, and integration status of the captured kernel configuration | When working on kernel config/ABI integration |
| [../configs/gl-ar300m-nand-kernel.config](../configs/gl-ar300m-nand-kernel.config) | Complete captured Linux 5.10.176 kernel `.config` for the GL-AR300M NAND | Kernel config reference and comparison |
| [../package/rtl8812eu/Makefile](../package/rtl8812eu/Makefile) | OpenWrt package recipe | When diagnosing driver build/package behavior |
| [../scripts/import-firmware-package-selections.py](../scripts/import-firmware-package-selections.py) | Firmware opkg inventory importer | When changing firmware package selection reconstruction |

## External upstream candidates

These repositories are audited as sources; do not copy or modify them until the platform roadmap's provenance and integration gates are satisfied.

- [OpenIPC Devourer](https://github.com/OpenIPC/devourer) — userspace Realtek/MediaTek radio library.
- [rtw88](https://github.com/lwfinger/rtw88) — Realtek Wi-Fi 5 mac80211 backport.
- [rtw89](https://github.com/morrownr/rtw89) — Realtek Wi-Fi 6/7 mac80211 backport.
- [WFB-NG](https://github.com/svpcom/wfb-ng) — low-latency raw-Wi-Fi video/telemetry transport.
- [OpenIPC firmware](https://github.com/OpenIPC/firmware) — camera firmware and Buildroot platform integration.

## Archive

Archived files are retained unchanged as historical evidence. They are not current instructions and may contain superseded status, stale schedules, or obsolete next steps. Always prefer the active platform architecture and the latest workstream-specific run data.

| Archived file | Original purpose | Retrieval reason |
|---|---|---|
| [archive/development-history-through-2026-12-04.md](archive/development-history-through-2026-12-04.md) | Former large development status and accumulated session notes | Historical decisions, technical fixes, or earlier target assessments |
| [archive/build-log-through-2026-12-04.md](archive/build-log-through-2026-12-04.md) | Full chronological build log | Exact evidence from older Actions runs |
| [archive/scheduled-tasks-history-through-2026-12-04.md](archive/scheduled-tasks-history-through-2026-12-04.md) | Former task schedule and completion notes | Audit of prior reminders/automation plans only |
| [archive/feedback-requests-history-through-2026-12-04.md](archive/feedback-requests-history-through-2026-12-04.md) | Former user feedback/decision requests | Historical decision trail only |
| [archive/upstream-driver-readme.md](archive/upstream-driver-readme.md) | Original upstream-oriented driver usage/readme | Chipset features, driver usage, hardware notes |

## File ownership rules

- **README.md:** short public project overview and entry links; no running task diary.
- **platform-architecture.md:** overall project direction, backend decisions and milestones.
- **upstream-baseline.md:** exact upstream pins and source provenance notes.
- **development.md:** operational facts and current state for the GL-AR300M RTL8812EU workstream.
- **build-log.md:** concise run ledger; no duplicated full development narrative.
- **INDEX.md:** navigation and context-loading rules only.
- **archive/**: immutable historical copies; do not edit to represent current state.
