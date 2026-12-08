# Vendor SDK run #19 follow-up — 2026-12-08

Latest vendor build run [#19](https://github.com/wildblue/rtl8812eu/actions/runs/48037985608), branch `work/vendor-sdk`, commit `60db42597d2649c502627d13990a4e688b3e4034`, completed with failure.

All preparation stages succeeded:
- verified cached SDK archive;
- extracted and validated the 5.10.176 kernel tree;
- staged matching OpenWrt mac80211 backports recipe;
- compiled all RTL8812EU translation units and linked `8812eu.o`.

The first actionable failure is unchanged from run #18: MODPOST cannot resolve `regulatory_set_wiphy_regd_sync_rtnl`. No `.ko` or IPK verification occurred. The diagnostic artifact uploaded successfully as [16158491696](https://github.com/wildblue/rtl8812eu/actions/runs/48037985608/artifacts/16158491696).

The duplicate artifact upload problem seen in run #18 is absent in #19: one diagnostics upload step succeeded. The build remains blocked on the missing cfg80211/backports symbol provider, not on source compilation or artifact handling.

Next action is not another full RTL8812EU compile. Add a low-cost diagnostic/provider build that captures the symbol export and CRC from the matching backports package, confirms it is collected into `$KERNEL_BUILD_DIR/symvers/`, and passes it through OpenWrt's normal `KBUILD_EXTRA_SYMBOLS` mechanism.
