# Development handoff — GL-AR300M NAND RTL8812EU

_Last verified: 2026-12-10. Active branch: `ci/gl-ar300m-nand`._

> Operational source of truth for the next session. Chronological evidence belongs in [build-log.md](build-log.md); detailed SDK and ABI forensics are linked below.

## 1. Target and acceptance gate

| Property | Required value |
|---|---|
| Device | GL.iNet GL-AR300M NAND |
| SoC | Qualcomm Atheros QCA9533 |
| Firmware target | 4.3.31 release1-484 |
| Firmware archive | `ar300m-4.3.31_release1-484-1124-1795455077.tar` |
| Firmware archive SHA-256 | `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b` |
| Board identity | `glinet_gl-ar300m-nand` |
| OpenWrt base | 22.03.4, `r20123-38ccc47687` |
| OpenWrt source revision | `38ccc4768719c4a5f67e04383a299e17b6b825cb` |
| Target / subtarget | `ath79/nand` |
| Kernel | `5.10.176` |
| opkg architecture | `mips_24kc` |
| Required kernel package | `5.10.176-1-bcd3946ab03a646ea54610bdb622252d` |
| Required ABI | `bcd3946ab03a646ea54610bdb622252d` |

The firmware archive identity was validated by the firmware-extraction workflow. The required kernel package version is from the router's installed package metadata.

**Status: NOT YET READY FOR ROUTER INSTALLATION — package ownership correction is being implemented.** Vendor SDK run #64 passed its build and artifact checks, but inspection of the actual IPK showed that it bundles `8812eu.ko`, `cfg80211.ko`, and `compat.ko`. The AP1/AP2 dry-run logs show that the installed `kmod-cfg80211` package already owns `/lib/modules/5.10.176/cfg80211.ko` and `compat.ko`; its installed version is `5.10.176+5.15.92-1-1`. No installation was performed. **Do not install run #64's IPK**: it would duplicate files already owned by the installed wireless stack. Its IPK SHA-256 is `ab96f9cd347c267079a8549469bb0260169ca76f37a12116a98f5d022c4b90a4`; its driver module SHA-256 is `0f9540e568d01bb2c5d469a1b7ba83f2a22a8a80e7ccfc1f6ad4837cac61a90c`.

The next vendor SDK run (#66, commit `26508b8cbefd36333796ee7d2242cff81131b460`) compiled the driver but failed package assembly because the SDK could not resolve `cfg80211.ko` as a package-provided dependency. The backports modules themselves built successfully. Run #70 (commit `dce3f41270324292228f2786007a372fb3a580b0`) then confirmed that the vendor SDK's existing `CONFIG_PACKAGE_kmod-cfg80211` symbol is boolean: selecting it as `m` is rejected. Backports compilation succeeded, but the job stopped at package configuration before the provider package was built. The next correction selects this SDK symbol as `y` and removes unavailable `iw`/`iwinfo`/`wireless-regdb` dependencies from the build-only provider recipe. Run #71 (commit `f8a6b35c493cd4a473b7b3d06fc56c0005b536d3`) accepted the boolean `y` selection and reached the provider package's install-stamp step, but failed because the minimal SDK had no `staging_dir/target-mips_24kc_musl/pkginfo` directory; creating `kmod-cfg80211.version` therefore failed with `No such file or directory`. The next correction creates that standard package metadata directory before building the provider. The corrective design is to build a genuine `kmod-cfg80211` provider package inside the SDK from the pinned OpenWrt 22.03.4 backports `5.15.92-1` modules, solely to establish real package metadata; the delivered RTL8812EU IPK must contain **only `8812eu.ko`** and depend on the router's already-installed `kmod-cfg80211 (=5.10.176+5.15.92-1-1)`, `kmod-usb-core`, and the exact kernel package. The provider package is not part of the driver artifact and must not be installed over the router's existing package.

The old run #64 artifact proves the driver ELF target and vermagic, but not compatibility with the router's already-installed cfg80211 binaries. Before installation, compare the CI-built `cfg80211.ko` and `compat.ko` SHA-256 values with the router's installed files. Never use `--force-depends` or `--force-architecture`.

Acceptance for the replacement IPK:
1. Exact kernel dependency: `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`.
2. Exact wireless provider dependency: `kmod-cfg80211 (=5.10.176+5.15.92-1-1)`.
3. Architecture `mips_24kc`.
4. The payload contains `8812eu.ko` only; it must not contain `cfg80211.ko` or `compat.ko`.
5. Driver module is ELF32 MIPS big-endian, has Linux 5.10.176 vermagic, and declares `usbcore,cfg80211` module dependencies.
6. CI-built `cfg80211.ko` and `compat.ko` hashes match the modules owned by the router's installed `kmod-cfg80211`.
7. Downloaded IPK and artifact contents/checksums are independently verified.

## 2. Current workstreams

See [parallel-development.md](parallel-development.md) for branch ownership and integration rules.

| Path | Issue / branch | Current state | Next action |
|---|---|---|---|
| A — ABI reconstruction | [#3](https://github.com/wildblue/wb8812xx/issues/3), `ci/gl-ar300m-nand` | Full OpenWrt run #74 ([48097721695](https://github.com/wildblue/wb8812xx/actions/runs/48097721695)) failed during kernel compilation; its diagnostic artifact was analyzed successfully by ABI-analysis run #2 ([48239233831](https://github.com/wildblue/wb8812xx/actions/runs/48239233831)). Generated CI ABI is `9d1155fa43593e4e80624b5d3e9933b3`, not the router ABI. | Continue source-level reconstruction. Do not start another expensive full build until the cause is corrected. |
| B — Vendor SDK | [#4](https://github.com/wildblue/rtl8812xx/issues/4), vendor workflow on `ci/gl-ar300m-nand` | Run #64 builds a valid driver module but its IPK duplicates `cfg80211.ko` and `compat.ko` already owned by installed `kmod-cfg80211`; run #66 fails because the SDK lacks provider package metadata for `cfg80211.ko`. | Build a real `kmod-cfg80211` provider from the pinned backports tree, then produce a driver-only IPK and compare provider-module hashes with the router. |
| C — Driver/source audit | [#5](https://github.com/wildblue/wb8812xx/issues/5) | Read-only compatibility audit; no speculative source patch. | Continue checking Linux 5.10 API compatibility, USB IDs and runtime assumptions. |
| D — Artifact verifier | [#7](https://github.com/wildblue/wb8812xx/issues/7), `work/package-verification` | Draft PR #8 adds strict IPK/module verification; 11 unit tests passed previously. No real IPK has been tested. | Keep isolated until review and a real candidate package exist. |
| E — ABI forensic tooling | `ci/gl-ar300m-nand` | Analyzer run #2 succeeds and reports 134 active config differences; no single-symbol substitution reproduces the router ABI. Separate validator workflow still needs investigation. | Trace the differences to exact source inputs; do not guess at config changes. |

## 3. Verified technical findings
### Follow-up correction — archive member matcher

- The first dynamic-member matcher committed for run #60 contained over-escaped dots in its extended regular expression. I caught this by inspecting the committed workflow text before relying on its result.
- Corrected the matcher to use bracket expressions (`[.]`) in commit [048ff2fdb08f64120da3d02f190fecba8539757c](https://github.com/wildblue/wb8812xx/commit/048ff2fdb08f64120da3d02f190fecba8539757c). Run #60 was already launched from the preceding commit; run #61 is the first run containing this corrected matcher.

## Vendor SDK run #59 — embedded payload member extraction (2026-12-09)

- Run [#59](https://github.com/wildblue/wb8812xx/actions/runs/48404232287), commit `e79d87dfa17099fbf43477f2a1a2c8011ff1c957`, completed with failure in `Verify and stage package`; diagnostic artifact [16334727420](https://github.com/wildblue/wb8812xx/actions/runs/48404232287/artifacts/16334727420) uploaded successfully.
- Driver compilation and IPK creation succeeded. Control metadata again reports `Architecture: mips_24kc` and exact dependency `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`.
- The artifact contains the control file and build logs, but not `rtl8812eu-data.tar.gz`, the extracted payload tree, or module-candidate report. The verifier therefore failed before payload inspection. The previous code assumed the embedded archive's exact member path was `./data.tar.gz`; the available job log does not conclusively expose the failing tar diagnostic, so record the member-path mismatch as the leading hypothesis, not a proven fact.
- Updated the verifier in commit [9e2bf1f6903ee46a245f20a20992ab328d5bf1ea](https://github.com/wildblue/wb8812xx/commit/9e2bf1f6903ee46a245f20a20992ab328d5bf1ea): stage the IPK before validation, record its file type and magic bytes, save the full outer archive member list, identify the actual `data.tar*` member name, and extract using that exact name. The archive index will also be uploaded even if later validation fails.
- Next: run #60 must get through payload extraction, locate the actual module, and complete ELF32/MIPS/big-endian and vermagic validation. The package remains **unverified**.


### Latest vendor SDK package verification — runs #54–#58

- Runs #54–#58 successfully compile the RTL8812EU driver and create `kmod-rtl8812eu_5.10.176+5.15.0.1-1_mips_24kc.ipk`. Run #58's control metadata confirms `Architecture: mips_24kc` and the exact dependency `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`.
- Run #58 ([48403029819](https://github.com/wildblue/wb8812xx/actions/runs/48403029819), commit `3d85878417daebe95aa32edc0d1ca5f7e263c35c`) failed before payload extraction. The first inspection command was `tar -tvf "$ipk"`; it omitted `-z` even though the IPK is a gzip-compressed tar archive. The preceding `tar -xzOf` control extraction succeeded, and the absence of `rtl8812eu-data.tar.gz`, payload-tree and module-candidate files in artifact [16333834333](https://github.com/wildblue/wb8812xx/actions/runs/48403029819/artifacts/16333834333) confirms the script stopped at that listing command.
- Corrected the listing to `tar -tzvf "$ipk"` in commit [e79d87dfa17099fbf43477f2a1a2c8011ff1c957](https://github.com/wildblue/wb8812xx/commit/e79d87dfa17099fbf43477f2a1a2c8011ff1c957). This is a verifier-command correction only; no build or compatibility gate was relaxed.
- Next: inspect run #59's outer archive and embedded `data.tar.gz`, locate the packaged `8812eu.ko`, and complete ELF32/MIPS/big-endian plus vermagic checks. Do not call the IPK installable until the artifact itself passes those checks.


### A. Vendor SDK build result and current blocker

- Latest inspected driver build is vendor workflow run #9, [run ID 47616130949](https://github.com/wildblue/wb8812xx/actions/runs/47616130949), commit `46116925df8c09938c3ab5d14d4163f17d45cc7a`.
- SDK archive checksum verification and extraction succeeded; Linux kernel 5.10.176 was found; RTL8812EU C source objects compiled.
- MODPOST failed because cfg80211 exports were absent from the symbol inputs. Examples: `cfg80211_external_auth_request`, `cfg80211_rx_mgmt_khz`, `cfg80211_mgmt_tx_status`, `wiphy_new_nm`, and `wiphy_register`.
- The kernel `Module.symvers` contains 11,620 lines. The run's staging-directory scan found no mac80211/backports development files. This is a wireless backports/symbol-input integration problem, not a driver C compilation failure.
- No `.ko` passed MODPOST and no IPK was produced.
- The current [vendor workflow](../.github/workflows/build-glinet-sdk-rtl8812eu.yml) verifies/caches the SDK, copies the RTL8812EU package Makefile, normalizes `feeds.conf.default`, runs `make defconfig`, selects the driver and invokes the package build. **It does not currently stage or build mac80211/cfg80211 backports.**
- Feed normalization removes the recursive `src-include defaults feeds.conf.default` and byte-identical duplicate feed declarations; conflicting definitions cause a hard failure. This exact current workflow revision has not yet been run, so the normalizer is not yet CI-verified.
- Do not suppress MODPOST, invent/fabricate exports, or treat a successful C compile as a successful module build.

### B. Matching OpenWrt wireless backports recipe

The official OpenWrt source revision pinned for the target is `38ccc4768719c4a5f67e04383a299e17b6b825cb` (22.03.4, Linux 5.10.176 target). Its `package/kernel/mac80211/Makefile` specifies:

- Backports release `5.15.92-1`.
- Source archive `backports-5.15.92-1.tar.xz`.
- SHA-256 `d518e3614a0a8b635e7b7febf2a3ee1645a95d953fd353920ceee22f159f26f1`.
- Separate `kmod-cfg80211` and `kmod-mac80211` kernel packages.
- `cfg80211` and `mac80211` are compiled from the backports tree against `KLIB_BUILD=$(LINUX_DIR)`; cfg80211 package files include `compat.ko` and `cfg80211.ko`.

This recipe is a source/build reference, not yet integrated into the vendor SDK workflow. Next engineering task: adapt the matching recipe and required patches/configuration to the vendor SDK kernel 5.10.176 tree, build the required wireless stack modules, and make their genuine symbol data available to the RTL8812EU MODPOST step. Verify package dependency/runtime implications before packaging; do not blindly copy the entire OpenWrt package recipe.

### C. Local Termux / vendor SDK inspection

- Original archive: `sdk-ar300m-4.3.6.tar.xz`, SHA-256 `bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9`; reported size 114,838,756 bytes.
- Extracted full SDK: `~/glinet/ar300m-sdk-full`.
- Separate package builder: `~/glinet/sdk_glinet_GL-AR300M`.
- Evidence directory: `~/glinet/Analysis`.
- Kernel tree: `build_dir/target-mips_24kc_musl/linux-ath79_nand/linux-5.10.176` (about 194 MB).
- Kernel release files both identify `5.10.176`. The tree contains `.config`, `Module.symvers`, generated autoconfiguration headers, `include/config/kernel.release`, `include/generated/utsrelease.h`, `scripts/Makefile.modpost`, and prebuilt host helper launchers/binaries. No `.ko` was found.
- Key SHA-256 values: kernel `.config` `e10291e5a463ccc59e8cd3197146b2ff558f466104c6c36084f7767475cbebb6`; `Module.symvers` `6af70f19b62c56eea233222d9f8daebd3ce15826c952f1b250c5024b43779e97`; `include/config/kernel.release` `7fc243f31769d191a8cbdbf0ca28de419ed54d18e3ebca526043edf94ad8b4ee`; `include/generated/utsrelease.h` `e423fa99fa270ac711f2e879f8860a332fae3d53a57a18f336637eeecae7d2d1`.
- Kernel config has `CONFIG_MIPS=y`, `CONFIG_CPU_MIPS32_R2=y`, `CONFIG_MODULES=y`, `CONFIG_MODULE_UNLOAD=y`; `CONFIG_MODVERSIONS` is disabled. Module.symvers CRCs are zero, but the exported-symbol set still matters for MODPOST.
- Missing `include/asm`, `include/linux/compiler-version.h`, and root `Kbuild` were observed. Do not manually create these or declare the tree unusable from these observations alone; establish their preparation requirements in the x86-64 build environment.

### D. Termux cannot execute the SDK's x86-64 host tools

- Termux host is Android ARM64 (`aarch64-unknown-linux-android24`); the SDK is an x86-64 Linux SDK.
- The MIPS compiler entry point is a 272-byte Bash wrapper that invokes the SDK's x86-64 `ld-linux-x86-64.so.2`; `runas.so`, `.modpost.bin`, and `.fixdep.bin` are also x86-64.
- Executing the SDK compiler wrapper in Termux fails with `Exec format error` (exit 126). This is a host-architecture mismatch; the compiler's target output is MIPS, but the compiler itself must run on x86-64 Linux.
- A local `make ARCH=mips kernelrelease` printed the recorded release but emitted unsupported MIPS GCC flags against the Termux aarch64 compiler. It does **not** prove that the SDK toolchain works or that a kernel/module build succeeded.
- GitHub Actions `ubuntu-22.04` x86-64 is the build host. Termux remains the archive inspection, evidence collection and control environment.

### E. Kernel config / ABI reconstruction

- SDK config generation in `include/target.mk` uses these fragments: `target/linux/generic/config-5.10`, `target/linux/ath79/config-5.10`, and `target/linux/ath79/nand/config-default`. The previously suspected `target/linux/ath79/generic/config-default` is **not** part of the active merge sequence identified in this SDK. Do not include it merely because the file exists.
- Fragment merge commands inspected: base merge `perl kconfig.pl + + F1 F2 F3`; package override merge `perl kconfig.pl 'm+' '+' .config.target /dev/null .config.override`.
- `kconfig.pl` performs fragment merging; it does not itself run Kconfig normalization. `Kernel/Configure/Default` generates `.config.target`, appends kernel options from the top-level config, creates package-derived `.config.override`, merges to `.config.set`, then removes INITRAMFS entries and appends the no-initramfs settings.
- No `oldconfig`, `olddefconfig`, `syncconfig`, or `silentoldconfig` invocation was found in the searched SDK configuration paths.
- Builder `.config` contains 355 `CONFIG_PACKAGE_*` entries and no `CONFIG_KERNEL_*` entries. The builder's `tmp/customer.tmp/.packageinfo` is empty because `sdk/prepare` failed on Termux hardlink `EPERM`; do not rerun `sdk/prepare` as a workaround. A host-only `confdata.c` bcmp-to-memcmp edit exists in the builder and must not be confused with a kernel source change.
- SDK `include/kernel.mk` reads `LINUX_DIR/.vermagic` when present; otherwise it falls back to `bcd3946ab03a646ea54610bdb622252d`. The router manifest's required ABI equals this fallback. No `.vermagic` was found in the inspected SDK/archive/builder trees. Therefore the matching manifest/fallback is not proof that the SDK calculated the expected ABI.
- A provisional reconstructed `.config.set` hash `c27c1f0f14e493115dc32eb4b83f7ea7` is not reliable because package metadata was empty. Do not use it as the router ABI.
- Full detail and exact hashes/commands: [sdk-4.3.6-inspection.md](sdk-4.3.6-inspection.md) and [abi-reconstruction.md](abi-reconstruction.md).

### F. Full OpenWrt ABI analysis

- Run #74 diagnostics produced CI `.config.set` hash `9d1155fa43593e4e80624b5d3e9933b3`, compared with required router ABI `bcd3946ab03a646ea54610bdb622252d`.
- ABI-analysis run #2 ([48239233831](https://github.com/wildblue/wb8812xx/actions/runs/48239233831)) completed successfully and uploaded forensic artifact [16255706066](https://github.com/wildblue/wb8812xx/actions/runs/48239233831/artifacts/16255706066).
- Corrected report: 134 active-symbol differences between router runtime config and CI `.config.set`; no one-symbol substitution toward runtime values reproduces the required hash. Report attributes 108 differing active values to `.config.target` and 22 to `.config.override`.
- The runtime `/proc/config.gz` is a post-configuration snapshot, not the original pre-normalization `.config.set`. It cannot by itself reconstruct the package ABI. See [abi-reconstruction.md](abi-reconstruction.md).
- Separate validator workflow has failed without job records exposed by the Actions API; investigate its workflow-level configuration separately. This does not invalidate the successful ABI analyzer run.

## 4. Key files and workflows

- Full OpenWrt build: [build-gl-ar300m-nand.yml](../.github/workflows/build-gl-ar300m-nand.yml)
- Vendor SDK build: [build-glinet-sdk-rtl8812eu.yml](../.github/workflows/build-glinet-sdk-rtl8812eu.yml)
- ABI analyzer: [analyze-gl-ar300m-abi.yml](../.github/workflows/analyze-gl-ar300m-abi.yml)
- ABI reconstruction: [abi-reconstruction.md](abi-reconstruction.md)
- SDK inspection: [sdk-4.3.6-inspection.md](sdk-4.3.6-inspection.md)
- Package recipe: [package/rtl8812eu/Makefile](../package/rtl8812eu/Makefile)
- Build ledger: [build-log.md](build-log.md)
- Documentation map: [INDEX.md](INDEX.md)

## 5. Operating boundaries

- Keep the main GL-AR300M work on `ci/gl-ar300m-nand`; keep independent experiments on their documented branches.
- Run separate workstreams concurrently, but integrate shared build inputs serially and review one focused change at a time.
- Use one active expensive run per workflow/branch; batch changes and avoid redundant cold builds.
- Do not modify the original kernel tree in Termux or run the x86-64 SDK binaries there.
- No router installation, firmware change, merge to the default branch, tag or release without explicit owner approval.
- Never claim package readiness until every acceptance check in section 1 passes.
- Do not suppress MODPOST or fabricate exported symbols.

## 6. Session startup

1. Read this handoff and [parallel-development.md](parallel-development.md).
2. Inspect the latest GitHub Actions run and full terminal log before editing build logic.
3. Do not install vendor SDK run #64's IPK: it bundles `cfg80211.ko` and `compat.ko`, already owned by the router's installed `kmod-cfg80211`. Wait for the replacement driver-only IPK, verify its exact package dependencies and compare the CI-built cfg80211/compat hashes with the router before preparing a controlled install and rollback procedure.
4. Keep ABI reconstruction independent; do not weaken the required kernel package hash.
5. Update this handoff and [build-log.md](build-log.md) after each material result.
