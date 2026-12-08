# Vendor SDK run #20 — stale package metadata diagnosis

Run [48080976023](https://github.com/wildblue/rtl8812eu/actions/runs/48080976023), commit `bc3ea15f60c41899a7580bb699a0a1ffed042ebd`, completed with failure during the configuration part of **Prepare and compile driver package**. It did not reach the cfg80211 package build or driver MODPOST.

The first actionable diagnostic was:
`tmp/.config-package.in:... warning: ignoring type redefinition of 'PACKAGE_kmod-cfg80211' from 'bool' to 'tristate'`
followed by
`.config:... warning: symbol value 'm' invalid for PACKAGE_kmod-cfg80211`.

This confirms the stripped SDK's pre-generated package metadata was stale: the old bool declaration shadowed the staged OpenWrt 22.03.4 tristate definition. The build stopped when the explicit config assertion failed. The provider symbol itself has not yet been tested by this run.

## Correction

Workflow commit `080b0d14ee4a103afdec1abb4cf6cbc3a4c38f22` now deletes the stale `tmp/.packageinfo` and `tmp/.config-package.in`, runs `make prepare-tmpinfo`, and asserts that exactly one `PACKAGE_kmod-cfg80211` declaration exists and is `tristate` before setting it to `m`.

The same pinned SDK archive is now cached on this isolated branch. The corrected validation is running as [run 48081518853](https://github.com/wildblue/rtl8812eu/actions/runs/48081518853), commit `080b0d14ee4a103afdec1abb4cf6cbc3a4c38f22`. At the latest check, dependency installation was active; no build result is inferred.

The failed run's small diagnostic artifact is [16176971974](https://github.com/wildblue/rtl8812eu/actions/runs/48080976023/artifacts/16176971974). It contains SDK identity/environment only because configuration stopped before either compile log was created.
