# cfg80211 provider build experiment — 2026-12-08

## Changes on isolated branch

Branch: `work/vendor-modpost-dec08`

- Package recipe commit `686134770c1583ae75047f5aa1e0a82011f3b686`: added `+kmod-cfg80211` to the RTL8812EU runtime dependency. This matches the target firmware's installed package inventory, which contains both `kmod-cfg80211` and `kmod-mac80211`.
- Workflow commit `bc3ea15f60c41899a7580bb699a0a1ffed042ebd`: explicitly selects `CONFIG_PACKAGE_kmod-cfg80211=m`, builds the pinned OpenWrt 22.03.4 mac80211/backports package before RTL8812EU, then requires the authentic `build_dir/.../symvers/mac80211.symvers` to export `regulatory_set_wiphy_regd_sync_rtnl`. The symbol line is saved as a diagnostic.
- MODPOST remains fatal. The driver build is not permitted to proceed without the provider symvers file and matching export.

## Active validation

Latest validation is run [48082503953](https://github.com/wildblue/rtl8812eu/actions/runs/48082503953), commit `fdc485afccea8aa1574033a8d790a058af60f6c1`. Setup, checkout, dependency installation, SDK cache restore, SDK checksum verification, extraction, and matching backports staging have completed. **Prepare and compile driver package** is active. Live logs are not yet available; no failure is inferred. This run selects cfg80211 as `y` to satisfy the SDK's earlier bool Kconfig declaration while retaining the staged backports package and standard symvers collection.

## Prior evidence

The previous vendor build run [#19](https://github.com/wildblue/rtl8812eu/actions/runs/48037985608) completed the driver C compilation and object link but failed at MODPOST on the same undefined cfg80211 regulatory symbol. Artifact [16158491696](https://github.com/wildblue/rtl8812eu/actions/runs/48037985608/artifacts/16158491696) contains the failure log.

## Acceptance of this experiment

The experiment succeeds only if:
1. the selected cfg80211 package compiles against the pinned SDK kernel;
2. `mac80211.symvers` is produced by OpenWrt's normal package hook;
3. that file contains the exact symbol export (with CRC) expected by the driver;
4. RTL8812EU MODPOST resolves it without warnings or suppression;
5. the package's control metadata includes the proper `kmod-cfg80211` runtime dependency and exact kernel ABI.

No package will be accepted or published merely because the cfg80211 provider build succeeds. The exact kernel ABI, ELF, vermagic, embedded module, checksums and provenance gates remain in force.


## Metadata iterations

Runs [#20](https://github.com/wildblue/rtl8812eu/actions/runs/48080976023), [#21](https://github.com/wildblue/rtl8812eu/actions/runs/48081518853), and [#22](https://github.com/wildblue/rtl8812eu/actions/runs/48082179227) progressively exposed the stale bool/tristate package metadata and earlier bool Kconfig definition. Their exact findings and fixes are recorded in the run-specific notes linked from `docs/INDEX.md`. The active #23 run is the first attempt using the valid `y` selection and source-location diagnostics.
