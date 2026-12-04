# GL-AR300M NAND kernel configuration

## Authoritative captured runtime configuration

- File: [gl-ar300m-nand-kernel.config](gl-ar300m-nand-kernel.config)
- Source: the project's supplied `/proc/config.gz`, exposed by the running kernel's IKCONFIG support (`configs.ko` reports the `IKCFG_ST` marker; `modinfo` identifies the module as Linux `5.10.176`).
- Type: the complete, final Linux kernel Kconfig `.config` exported by the running kernel. It is **not** OpenWrt's pre-Kconfig `.config.set` ABI input and is not an OpenWrt top-level firmware/package `.config`.
- Kernel: Linux/MIPS `5.10.176`
- Target platform: `CONFIG_ATH79=y`
- CPU mode: 32-bit, big-endian MIPS
- Toolchain recorded in the file: OpenWrt GCC 11.2.0, revision `r20123-38ccc47687`
- Git blob SHA: `8fea76380d25a31fbe971e1450a75f23d4d77f02`
- Size: 6,661 lines (172,294 characters)
- Uploaded compressed file SHA-256: `80338c399995013ccad33616cdd50ea8775e5c68e5dca455282d2cf3ac7ca1ec`

Preserve this file as the original captured runtime evidence; do not silently regenerate, trim, or replace it with a fragment.

## What the OpenWrt kernel ABI actually hashes

OpenWrt 22.03 does not calculate the kernel package ABI by hashing `/proc/config.gz` or the final normalized kernel `.config`. Its kernel configuration process generates three intermediate inputs:

- `.config.target` from target/kernel configuration fragments and `CONFIG_KERNEL_*` selections;
- `.config.override` from package metadata and the OpenWrt top-level package selections;
- `.config.set` by merging those inputs with `scripts/kconfig.pl`.

The kernel build then calculates `.vermagic` from the enabled `=[ym]` entries in `.config.set`, sorted under `LC_ALL=C` and hashed with MD5. Therefore the final `/proc/config.gz` is valuable for comparing the effective kernel configuration, but it does not by itself reveal the exact `.config.set` that generated the router's ABI.

## CI evidence — runs #58 and #59

Both runs completed their kernel build and failed only at the strict ABI comparison. Their diagnostic artifacts contain `.config.set`, `.config.target`, `.config.override`, `.vermagic`, and the imported installed-package inventory.

- Run #58: [47324558699](https://github.com/wildblue/rtl8812eu/actions/runs/47324558699), commit `971bd4aea06a78c873585246f58638f132d54890`.
- Run #59: [47324841324](https://github.com/wildblue/rtl8812eu/actions/runs/47324841324), commit `5447b04c1084a5c6a7b48bb5ec449c1ffe3bd29a`.
- The four kernel diagnostic files from the two runs are byte-for-byte identical.
- CI `.config.set`: 7,752 lines; 944 entries enabled as `y` or `m`.
- CI `.vermagic`: `6d0055959d5c7570f2f28b14d0a5d9f4`.
- Required router ABI: `bcd3946ab03a646ea54610bdb622252d`.

The captured runtime `.config` has 1,894 enabled `y`/`m` entries and its sorted active-entry MD5 is `833b9943aad3be9dfd630b4e35b359ee`. **That MD5 is not expected to equal the router ABI**: it hashes the final exported `.config`, whereas OpenWrt hashes `.config.set`. Comparing those two hashes directly would be a category error.

The run #58 and #59 `.config.set` SHA-256 is `00c723f41f0cc912008ab3058d87c23d712be65415e7866f5f5c2c426d1af003`; `.vermagic` contains `6d0055959d5c7570f2f28b14d0a5d9f4`.

## Identified package-metadata gap in the public CI profile

The pinned GL infrastructure builder revision 54419b12e8cc08116ab8c3138e93de00ccd2afe9 contains:

- profiles/target_ath79_gl-ar300m-nand.yml, which selects the public gl_feed_common and gl_feeds_22_03 feeds.
- profiles/glinet_ar300m.yml, which adds a separate glinet feed at https://gitlab.com/gl.sdk4.0/gl.router/gl-sdk4-collect.git and selects kmod-gl-sdk4-hw-info and kmod-gl-sdk4-tertf.

The CI deliberately uses a kernel-only profile and omits that GitLab feed. However, the extracted firmware package inventory includes both kmod-gl-sdk4-hw-info and kmod-gl-sdk4-tertf, and the router has the corresponding gl-sdk4-hw-info.ko and gl-sdk4-tertf.ko modules installed. The CI log also reports that kmod-gl-sdk4-tertf is an unresolved package dependency.

This is a confirmed package-feed/metadata gap, but its ABI impact is unproven. The publicly available later GL.iNet 4.8.7 package recipes in gl-inet/gl-image (commit 617e1f1d8f3cce672a63a3c59bb15003094652f3) show no explicit KCONFIG setting for either package; the gl-sdk4-tertf module depends on kmod-br-netfilter and kmod-arptables, which are already present in the firmware inventory. Those later recipes are not the exact 4.3.31 recipes, so they cannot conclusively rule out a difference, but the omitted feed should not currently be treated as the leading explanation for the ABI mismatch.

Do not re-enable the private feed by embedding credentials or tokens in the workflow or repository. The next comparison must establish which Kconfig symbols are missing from the CI final .config, and whether the unavailable GL SDK package metadata contributes to those differences. If the required package metadata cannot be obtained safely, document the remaining gap rather than inventing Kconfig selections.

## How to use it

Do not append this file to the OpenWrt top-level `.config` or directly substitute it for `.config.set`. The previous top-level append was removed in commit `5447b04c1084a5c6a7b48bb5ec449c1ffe3bd29a`; runs #58 and #59 produced identical kernel diagnostic files, confirming that the old append did not affect the kernel ABI input.

The next safe step is to compare the CI kernel's final normalized `.config` with this captured runtime `.config`. Use the differences to determine which Kconfig settings are defaults versus explicit target/package selections. Then reconstruct the router's original `.config.target` and `.config.override` inputs (or obtain them from the exact GL.iNet firmware build environment) so that CI can reproduce the exact `.config.set` hash. Do not force the final runtime `.config` into `.config.set` without understanding this distinction.

## Compatibility and ABI cautions

- The configuration header and architecture symbols are consistent with Linux 5.10.176, MIPS/ath79, 32-bit big-endian.
- The router's required kernel package remains `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`; the strict ABI gate must remain unchanged.
- Kernel release, compiler version, architecture, final `.config`, or module vermagic alone do not prove package compatibility.
- Any future integration must be validated against the generated `.config.set` and exact `.vermagic`; never weaken the ABI gate to make a build pass.
