# wb8812xx — unified wireless video radio platform

**Goal:** make a broad range of USB Wi-Fi adapters usable for low-latency video links on OpenIPC cameras and embedded Linux SBCs, including platforms with older kernels.

The project is moving beyond a single RTL8812EU kernel module. The long-term design is one application-facing radio platform with multiple chipset backends: userspace USB where that avoids fragile kernel backports, mac80211 drivers where they are the better fit, and legacy vendor drivers where necessary.

## Start here

- **[Platform architecture and roadmap](docs/platform-architecture.md)** — mission, candidate backends, kernel/SoC strategy, WFB-NG integration, validation gates and milestones.
- [Documentation index](docs/INDEX.md) — project documentation map.
- [GL-AR300M development handoff](docs/development.md) — historical/current operational details for the existing RTL8812EU + OpenWrt 5.10.176 workstream.
- [Parallel development model](docs/parallel-development.md) — branch ownership and integration rules.

## Initial candidate backends

| Path | Role |
|---|---|
| [OpenIPC Devourer](https://github.com/OpenIPC/devourer) | First userspace USB radio candidate; audit for older toolchains and WFB-NG integration |
| [rtw88](https://github.com/lwfinger/rtw88) | Wi-Fi 5 mac80211 path for supported chipsets and kernels |
| [rtw89](https://github.com/morrownr/rtw89) | Newer Wi-Fi 6/7 mac80211 path |
| Legacy vendor drivers | Compatibility/fallback path where modern backends do not cover the hardware or kernel |

The objective is a common radio interface, **not an assumption that all chipsets can share one kernel module**. Monitor reception and packet injection are independent acceptance tests.

## Development branch model

- `main`: public entry point and release branch.
- `wb8812xx`: active project development and integration.
- `rtl8812au-svpcom` and `rtl8812eu-svpcom`: pristine upstream reference branches; do not modify them.
- Other historical/work branches remain available for recovery and evidence.

All project changes should be made on `wb8812xx` or a clearly scoped development branch and integrated deliberately. Do not rewrite or merge upstream reference branches.

## Existing hardware baseline

The GL.iNet GL-AR300M NAND / OpenWrt 22.03.4 / Linux 5.10.176 work is retained as a known embedded build and ABI investigation target. Its required kernel package ABI is:

`5.10.176-1-bcd3946ab03a646ea54610bdb622252d`

This is one target, not a substitute for the wider OpenIPC kernel and SoC compatibility matrix. Consult [the platform roadmap](docs/platform-architecture.md) before extending the architecture.

## Scope and safety

- Do not claim a chipset is supported solely because its source compiles.
- Do not bypass kernel ABI, architecture, dependency, module or firmware checks.
- Do not force-install packages or change router firmware as part of CI.
- Preserve upstream source provenance, licenses and firmware attribution.
- Test raw TX only on authorized channels, power levels and controlled links.

