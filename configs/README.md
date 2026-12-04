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

## Historical ABI and feed-revision cross-check

A public third-party GL builder archive contains an AR300M NAND 4.3.6 package manifest that independently lists:

- base-files: `1501-r20123-38ccc47687`
- kernel: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`

It therefore corroborates that the router's required kernel ABI was used by an earlier GL-AR300M NAND firmware build on the same OpenWrt revision. This is historical corroboration, not an authoritative build record for firmware 4.3.31.

Reference snapshot: [tiancaiV/glbuilder, board/ar300m/4.3.6](https://github.com/tiancaiV/glbuilder/tree/908be112e070ffcd7f0291af6dcbc01988dfccf9/board/ar300m/4.3.6). Its version metadata records SDK hash `bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9` and ImageBuilder hash `5b9b9aaf6b049c3ec68bd1ff1f6ac5fc6a4e93feb6d8df77aaeead10f57b795d`. Its feed file pins GL feed commits `798f5a1c13dec90d764fffe33073a5169a1fa3b1` (common) and `117cdf8b2e376343bb29c01fc2750b3188d6119e` (22.03).

The 4.3.31 firmware metadata says it was built at `2026-11-24 01:29:40`. The current CI profile selects GL feed branches rather than immutable revisions. As checked on 2026-12-04:

- `common` branch HEAD was `f716125460867346daf7be550cf6cd9cd3f825a2` (2026-12-02), after the firmware build. The latest commit before the firmware timestamp was `768e8e928b77b4f02627560f59ed80265351a3b6` (2026-11-21).
- `22.03.2` branch HEAD was `5419a0025b1e8a3e159e8b9a7a72d1e35e607374` (2026-07-28).

These date-aligned commits are candidate feed revisions only; they are not confirmed as the exact revisions used for 4.3.31. Current CI may therefore be resolving package metadata from a later GL common-feed state than the firmware build. Before changing the ABI inputs, compare the firmware's installed package versions with these feed snapshots or obtain the release's exact feed lock/build metadata. Do not treat the 4.3.6 feed pins as the 4.3.31 pins.
A compare of the post-build common-feed range (`768e8e9` to `f716125`) shows eight commits affecting AdGuardHome/DNS proxy, Go, libwebsockets, and Tailscale; no kernel-module package definitions changed in that range. The 22.03.2 feed's current `5419a002` commit is dated 2026-07-28, before the firmware build. Therefore, although CI should eventually pin feeds for reproducibility, the observed post-build GL feed movement is not currently a strong explanation for the kernel ABI mismatch.

## Run #60 final-config comparison and all-kmods hypothesis

Run #60 ([47358414722](https://github.com/wildblue/rtl8812eu/actions/runs/47358414722), tested commit `cb5bb07900f9a6e471bab693d0ff05243f29527c`) completed the kernel build, uploaded diagnostics, and then correctly failed the strict ABI check:

- Generated `.vermagic`: `6d0055959d5c7570f2f28b14d0a5d9f4`
- Required router ABI: `bcd3946ab03a646ea54610bdb622252d`
- Diagnostic artifact: [gl-ar300m-kernel-abi-diagnostics, ID 15855579146](https://github.com/wildblue/rtl8812eu/actions/runs/47358414722/artifacts/15855579146)
- Artifact SHA-256: `1506be1c2e07df0228e75ac95ba0fbb13563eca6cbe33c3744359644b54056bc`

The report compared the captured router runtime `.config` with CI's final normalized kernel `.config`:

| Metric | Router | CI |
|---|---:|---:|
| Parsed CONFIG symbols | 5,185 | 2,681 |
| Enabled `y/m` symbols | 1,894 | 906 |

There were 2,919 differing or missing values: 998 router-enabled symbols were disabled or absent in CI, while 10 CI-enabled symbols were disabled or absent on the router. Most router-only active entries are kernel modules (`=m`). This is strong evidence that the vendor firmware build selected a much broader kernel-module set than the current CI build, but the final runtime config alone does not prove which top-level build option selected them.

OpenWrt 22.03's `config/Config-build.in` defines `CONFIG_ALL_KMODS` as “Select all kernel module packages by default”. The next controlled test sets `CONFIG_ALL_KMODS=y` before `make defconfig`, without changing the ABI acceptance rule. The workflow also captures the top-level OpenWrt `.config` in the diagnostic artifact. This tests the hypothesis; it must not be described as the vendor's confirmed setting unless the resulting configuration/ABI evidence supports it.

Run #61 ([47363774241](https://github.com/wildblue/rtl8812eu/actions/runs/47363774241), commit `dc77400d94a9591d7d69b624d0da21e08572db95`) contains that test and was in progress at the last status check. The comparison-report writer's escaped newline sequences were also corrected so the next artifact is a readable line-oriented report.

Source inspection then identified OpenWrt 22.03.4's supported kernel configuration injection path. `include/target.mk` appends `$(TOPDIR)/env/kernel-config` to `LINUX_KCONFIG_LIST` when the file exists. `include/kernel-defaults.mk` uses that list to generate `.config.target`, then merges package-derived `.config.override` into `.config.set`. Run #62 ([47364222770](https://github.com/wildblue/rtl8812eu/actions/runs/47364222770), commit `df4ca88e6b05f0efa277a03f87c3665615e65eac`) copies the captured router config to `env/kernel-config` after top-level `make defconfig`. It also retains the all-kmods test from #61. This is the first workflow revision that feeds the captured file into the kernel Kconfig input; the ABI result is still pending.

## How to use it

Do not append this file to the OpenWrt top-level `.config` or directly substitute it for `.config.set`. The previous top-level append was removed in commit `5447b04c1084a5c6a7b48bb5ec449c1ffe3bd29a`; runs #58 and #59 produced identical kernel diagnostic files, confirming that the old append did not affect the kernel ABI input.

The workflow now uses the supported `env/kernel-config` hook to seed `.config.target` from this captured runtime config; OpenWrt still applies its normal package-derived `.config.override` merge and Kconfig normalization. The next safe step is to inspect run #62's generated `.config.target`, `.config.override`, `.config.set`, final `.config`, and `.vermagic`. Compare those results with run #60 and the router reference to determine whether the captured config plus installed package selection reproduces the required ABI. If it does not, trace the remaining delta to package metadata or the original vendor build inputs. Do not substitute the final runtime `.config` directly for `.config.set` or weaken the ABI gate.

## Compatibility and ABI cautions

- The configuration header and architecture symbols are consistent with Linux 5.10.176, MIPS/ath79, 32-bit big-endian.
- The router's required kernel package remains `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`; the strict ABI gate must remain unchanged.
- Kernel release, compiler version, architecture, final `.config`, or module vermagic alone do not prove package compatibility.
- Any future integration must be validated against the generated `.config.set` and exact `.vermagic`; never weaken the ABI gate to make a build pass.


## Direct router metadata re-confirmation — 2026-12-04

A subsequent SSH transcript independently re-confirmed the installed kernel package metadata:

```text
Package: kernel
Version: 5.10.176-1-bcd3946ab03a646ea54610bdb622252d
Architecture: mips_24kc
Status: install user installed
```

The same transcript confirmed `uname -a` reports Linux `5.10.176` on MIPS and `ubus call system board` reports GL.iNet GL-AR300M NAND, QCA9533, OpenWrt `22.03.4` revision `r20123-38ccc47687`, target `ath79/nand`. It also repeated the captured-config facts: 1,894 active `y`/`m` entries and sorted-active MD5 `833b9943aad3be9dfd630b4e35b359ee`.

This is corroborating evidence, not a new ABI calculation. The required ABI remains `bcd3946ab03a646ea54610bdb622252d`; the distinction between final runtime `.config` and OpenWrt's pre-Kconfig `.config.set` remains unchanged. No CI configuration or package metadata should be altered based on the `833b...` hash.
