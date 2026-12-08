# Vendor SDK run #22 — cfg80211 Kconfig conflict

Run [48082179227](https://github.com/wildblue/rtl8812eu/actions/runs/48082179227), commit `ac0acaec257b3eabd595397f9ec51d3e98262747`, restored the cached SDK and regenerated package metadata. The metadata excerpt artifact [16176003421](https://github.com/wildblue/rtl8812eu/actions/runs/48082179227/artifacts/16176003421) confirms the staged OpenWrt 22.03.4 package metadata contains:

`config PACKAGE_kmod-cfg80211`
`tristate "kmod-cfg80211..."`

However, `make defconfig` still reports that an earlier bool declaration for the same symbol takes precedence over the staged tristate declaration. Consequently `CONFIG_PACKAGE_kmod-cfg80211=m` is rejected as an invalid value. This is a second Kconfig definition conflict, not a missing package recipe or a MODPOST failure.

## Correction

Workflow commit `fdc485afccea8aa1574033a8d790a058af60f6c1` selects `CONFIG_PACKAGE_kmod-cfg80211=y`, a value valid for both bool and tristate Kconfig declarations. It also captures the source locations of all matching Kconfig definitions so the bool origin can be identified. The RTL8812EU package remains selected as `m`; no dependency bypass is introduced.

This is a normal package selection, not `--force-depends`. The workflow still requires a genuine `mac80211.symvers` export before the driver compile.

The next validation is expected in the new vendor SDK run triggered by the workflow update. No cfg80211 compile result is claimed from run #22.
