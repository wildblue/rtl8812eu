# Vendor SDK MODPOST investigation — 2026-12-08

## Latest completed build evidence

The latest completed full vendor SDK build located in Actions is run [#18](https://github.com/wildblue/rtl8812eu/actions/runs/48037834111), workflow **Build RTL8812EU with GL.iNet AR300M vendor SDK**, branch `work/vendor-sdk`, commit `a6e28e3f379c6bcc81b093d09b41a91c99899501`.

The pinned SDK archive passed SHA-256 verification:
`bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9`.

SDK inspection reported:
- Kernel tree: Linux `5.10.176`.
- Kernel `Module.symvers`: 11,620 lines.
- The staging-directory scan found no staged mac80211/backports symvers provider.
- Driver objects compiled and linked into `8812eu.o` for the MIPS target.
- MODPOST then failed on the first unresolved external:
  `regulatory_set_wiphy_regd_sync_rtnl`.

The later duplicate artifact upload failed with HTTP 409 because the same artifact name had already been uploaded. This is a secondary workflow defect; it is not the first build failure. The first actionable failure is MODPOST.

Build log evidence is in artifact [16159385772](https://github.com/wildblue/rtl8812eu/actions/runs/48037834111/artifacts/16159385772).

## Symbol-provider analysis

`regulatory_set_wiphy_regd_sync_rtnl` is a cfg80211 regulatory-core API. Its implementation is in the cfg80211 regulatory source (`net/wireless/reg.c`) and is exported for modules. In an OpenWrt build using mac80211 backports, the provider is built as part of the cfg80211 backports package rather than being represented by the stock kernel's own `Module.symvers`.

The expected OpenWrt build chain is:

1. Build the matching `kmod-cfg80211` / mac80211 backports package using the exact same kernel tree, config, compiler and backports patches.
2. Confirm its generated `Module.symvers` exports `regulatory_set_wiphy_regd_sync_rtnl`.
3. Confirm OpenWrt's package hook collects that file under the kernel build's `symvers/` directory.
4. Build RTL8812EU with the matching `KBUILD_EXTRA_SYMBOLS` entry (OpenWrt's `include/kernel.mk` supplies the package symvers wildcard).
5. Preserve normal MODPOST. No `KBUILD_MODPOST_WARN`, `KBUILD_EXTRA_SYMBOLS` pointing at a fabricated file, or unresolved-symbol suppression.

The exact provider file in this SDK remains to be demonstrated: the uploaded build artifact contains the build log and SDK summary, but not the complete kernel `Module.symvers` or package `symvers/` directory. Do not report the expected provider as observed until its export line and CRC have been captured.

## Recipe/workflow findings

The current package recipe checks only `$(LINUX_DIR)/Module.symvers`. That file exists in the SDK (11,620 lines), but the build proves it does not satisfy this backports symbol. The SDK's OpenWrt kernel package infrastructure uses `$(KERNEL_BUILD_DIR)/symvers/*.symvers` through `KBUILD_EXTRA_SYMBOLS`; those package-level symvers are the critical missing evidence.

The workflow stages the matching `package/kernel/mac80211` recipe and patches from OpenWrt revision `38ccc4768719c4a5f67e04383a299e17b6b825cb` (backports version previously identified as `5.15.92-1`). Staging source files alone does not build the provider package or guarantee that its symvers are collected.

## Decisions

- Keep MODPOST fatal.
- Do not use `--force-depends`, `KBUILD_MODPOST_WARN`, or hand-written symbol files.
- Build the provider package first with the same SDK/kernel tree, or consume an authentic matching `mac80211.symvers` produced by that exact build.
- Record the symbol CRC and provider module name, and verify that the driver references the same CRC.
- Keep package runtime dependencies separate from build-time symbol inputs; the latter must be genuine provider outputs.

## Next actions

1. Add a diagnostic step before the RTL8812EU compile to print `CONFIG_CFG80211`, the relevant package config, the stock kernel `Module.symvers` match, and all files under `$KERNEL_BUILD_DIR/symvers/`.
2. Build only the cfg80211/backports provider package in the SDK, with private feeds disabled and only necessary public feed metadata enabled.
3. Capture the generated `mac80211.symvers` and grep the exact symbol plus CRC. If no export is generated, inspect the backports patchset and configured cfg80211 implementation.
4. Ensure the RTL8812EU compile receives the provider symvers through the standard OpenWrt package mechanism.
5. Fix artifact naming so success and failure paths upload exactly one artifact per run (for example, one `if: always()` upload step).
