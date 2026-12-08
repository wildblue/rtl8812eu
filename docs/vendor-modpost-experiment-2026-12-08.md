# cfg80211 provider build experiment — 2026-12-08

## Changes on isolated branch

Branch: `work/vendor-modpost-dec08`

- Package recipe commit `686134770c1583ae75047f5aa1e0a82011f3b686`: added `+kmod-cfg80211` to the RTL8812EU runtime dependency. This matches the target firmware's installed package inventory, which contains both `kmod-cfg80211` and `kmod-mac80211`.
- Workflow commit `bc3ea15f60c41899a7580bb699a0a1ffed042ebd`: explicitly selects `CONFIG_PACKAGE_kmod-cfg80211=m`, builds the pinned OpenWrt 22.03.4 mac80211/backports package before RTL8812EU, then requires the authentic `build_dir/.../symvers/mac80211.symvers` to export `regulatory_set_wiphy_regd_sync_rtnl`. The symbol line is saved as a diagnostic.
- MODPOST remains fatal. The driver build is not permitted to proceed without the provider symvers file and matching export.

## Active validation

Run [48080976023](https://github.com/wildblue/rtl8812eu/actions/runs/48080976023), commit `bc3ea15f60c41899a7580bb699a0a1ffed042ebd`, is in progress. At the latest check, setup and checkout completed; **Install build dependencies** is active. SDK restore, extraction, backports staging, cfg80211 build, and driver MODPOST have not started yet. No failure is inferred.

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
