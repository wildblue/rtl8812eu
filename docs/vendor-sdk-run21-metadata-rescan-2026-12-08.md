# Vendor SDK run #21 — package metadata rescan follow-up

Run [48081518853](https://github.com/wildblue/rtl8812eu/actions/runs/48081518853), commit `080b0d14ee4a103afdec1abb4cf6cbc3a4c38f22`, restored the SDK cache, validated the SDK, and staged the pinned mac80211 backports recipe. It then failed during package metadata configuration before either cfg80211 compilation or RTL8812EU MODPOST.

The first new diagnostic assertion did not find the expected literal Kconfig declaration in `tmp/.config-package.in`; the log contains no explicit error because the shell assertion terminated the step. The previous bool/tristate warning was not repeated in the visible tail, but the generated metadata file was not preserved, so its exact contents remain unverified.

## Next correction

Workflow commit `ac0acaec257b3eabd595397f9ec51d3e98262747` removes the over-specific grep/awk assertion and captures the regenerated cfg80211 metadata excerpt as an artifact. It then relies on the existing `.config` assertion to prove whether `CONFIG_PACKAGE_kmod-cfg80211=m` survives `make defconfig`.

The next run will show the actual generated Kconfig declaration and resolved selection rather than failing on an assumed formatting/type layout. Only after the package selection is confirmed will the workflow compile the cfg80211 provider and inspect `mac80211.symvers`.

The run #21 artifact is [16177094004](https://github.com/wildblue/rtl8812eu/actions/runs/48081518853/artifacts/16177094004); it contains only SDK identity/environment because the package metadata assertion stopped the build before logs were created.
