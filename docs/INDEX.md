# Documentation index

This page is the navigation map for the RTL8812EU / GL-AR300M NAND project.

## Start a new session

1. **[Development handoff](development.md)** — authoritative hardware facts, current build state, immediate next action, safety boundaries, and acceptance criteria.
2. **This index** — documentation map and context-loading rules.
3. **[Current build log](build-log.md)** — concise recent run ledger.

## Active documentation

| File | Purpose |
|---|---|
| [development.md](development.md) | Current operational handoff and source of truth |
| [build-log.md](build-log.md) | Compact build-run ledger |
| [INDEX.md](INDEX.md) | Documentation navigation |
| [tools/README.md](tools/README.md) | Termux/OpenWrt ABI and config-discovery utilities |
| [tools/owrt-abi](tools/owrt-abi) | Calculate and compare an OpenWrt kernel ABI hash |
| [tools/owrt-config-find](tools/owrt-config-find) | Recursively find and rank likely configuration files |
| [external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf](external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf) | Owner-added external build guide; review before following its build procedure |
| [../README.md](../README.md) | Repository overview |
| [../configs/README.md](../configs/README.md) | Kernel config provenance and integration status |
| [../configs/gl-ar300m-nand-kernel.config](../configs/gl-ar300m-nand-kernel.config) | Captured Linux 5.10.176 kernel configuration |
| [../.github/workflows/build-gl-ar300m-nand.yml](../.github/workflows/build-gl-ar300m-nand.yml) | GitHub Actions build pipeline and notifier |

## Archive

Historical material is cold storage, not current instructions. Do not load it during routine startup.

| File | Purpose |
|---|---|
| [archive/development-history-through-2026-12-04.md](archive/development-history-through-2026-12-04.md) | Historical development notes |
| [archive/build-log-through-2026-12-04.md](archive/build-log-through-2026-12-04.md) | Historical build evidence |
| [archive/scheduled-tasks-history-through-2026-12-04.md](archive/scheduled-tasks-history-through-2026-12-04.md) | Historical task schedule |
| [archive/feedback-requests-history-through-2026-12-04.md](archive/feedback-requests-history-through-2026-12-04.md) | Historical decisions |
| [archive/upstream-driver-readme.md](archive/upstream-driver-readme.md) | Upstream driver reference |

## File ownership

- **README.md:** short public overview and entry links.
- **development.md:** current facts, status, next action, constraints, and acceptance criteria.
- **build-log.md:** concise chronological build evidence.
- **INDEX.md:** navigation only.
- **tools/:** maintained helper scripts and usage documentation.
- **external/:** reference documents supplied from outside the repository's maintained source.
- **archive/:** historical copies; do not edit to represent current state.
