## Vendor SDK run #71 — missing SDK pkginfo directory (2026-12-10)

- Run [#71](https://github.com/wildblue/wb8812xx/actions/runs/48576275244), commit `f8a6b35c493cd4a473b7b3d06fc56c0005b536d3`, completed with failure in **Prepare and compile driver package**. SDK download/checksum, extraction, backports source verification, and backports module compilation all succeeded.
- The boolean selection `CONFIG_PACKAGE_kmod-cfg80211=y` was accepted; the previous invalid-`m` configuration failure is resolved. The build-only provider package reached its install-stamp rule and attempted to write `staging_dir/target-mips_24kc_musl/pkginfo/kmod-cfg80211.version`, but the stripped SDK had not created the `pkginfo` directory. The exact error was `No such file or directory`. The provider IPK and RTL8812EU IPK were not created.
- Run #71 reproduced the same backports hashes as #70: `cfg80211.ko` `16c874b04265f8aa658c217a5de3f4dc4570731326a7437b0d3efdc2bb746f17`; `compat.ko` `6fa5fe8c2a9f7e4573063ab50f818d318680abbaab7163ef2a685d3126b09fb0`.
- Corrective change: create the SDK's standard `staging_dir/target-mips_24kc_musl/pkginfo` directory before compiling the provider package. This creates no fake package metadata; it allows the normal OpenWrt package rules to write the package's version/provides records.
- The package is still not ready for installation. Next run must complete the provider IPK build, generate `kmod-cfg80211.provides`, compile the driver package, and pass the exact kernel/provider dependency and driver-only payload checks.

---

## Vendor SDK run #70 — SDK package symbol type mismatch (2026-12-10)

- Run [#70](https://github.com/wildblue/wb8812xx/actions/runs/48575837556), commit `dce3f41270324292228f2786007a372fb3a580b0`, completed with failure in **Prepare and compile driver package**. SDK download/checksum, extraction, kernel-tree checks, OpenWrt backports source verification, and the backports build all succeeded.
- The actual failure occurred at the second `make defconfig`: the vendor SDK's existing `CONFIG_PACKAGE_kmod-cfg80211` symbol is a boolean, while the new `KernelPackage` definition tries to make it tristate. Kconfig reported `symbol value 'm' invalid for PACKAGE_kmod-cfg80211`; the workflow's `grep` expecting `=m` then failed. The same configuration output warned that `iw`, `iwinfo`, and `wireless-regdb` are not available in this stripped SDK.
- The pinned backports modules did build. Run #70 hashes: `cfg80211.ko` `16c874b04265f8aa658c217a5de3f4dc4570731326a7437b0d3efdc2bb746f17`; `compat.ko` `6fa5fe8c2a9f7e4573063ab50f818d318680abbaab7163ef2a685d3126b09fb0`. These are CI-built candidate hashes, not yet compared with the router's installed files.
- Corrective change: select the existing SDK package symbol as `y` rather than `m`, and remove the unavailable user-space dependencies from this **build-only** provider package. It remains built from the real `cfg80211.ko` and `compat.ko` files, creates the actual `kmod-cfg80211.provides` metadata, and is not included in the delivered RTL8812EU artifact.
- No driver IPK was produced in run #70. The package is not ready for installation. Next run must prove that the provider package builds, that the driver-only package resolves its `cfg80211.ko` dependency, and that the final control metadata contains the exact installed provider version.

---

## Vendor SDK package ownership review — run #64 and #66 (2026-12-10)

- Downloaded and inspected run [#64](https://github.com/wildblue/wb8812xx/actions/runs/48412945294), commit `6f9e32b754e0413320b4698c5907b5bacde13a08`, artifact [16339452174](https://github.com/wildblue/wb8812xx/actions/runs/48412945294/artifacts/16339452174). The IPK control metadata reports `Architecture: mips_24kc` and exact kernel dependency `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`. Its payload contains `8812eu.ko`, `cfg80211.ko`, and `compat.ko`; module vermagic is `5.10.176 mod_unload MIPS32_R2 32BIT`.
- The package control description says cfg80211/compat are included, but the control `Depends` field contains only the exact kernel and `kmod-usb-core`. The embedded module metadata is: `8812eu.ko` depends on `usbcore,cfg80211`; `cfg80211.ko` depends on `compat`.
- AP1/AP2 dry-run logs show that the router's installed `kmod-cfg80211` version `5.10.176+5.15.92-1-1` already owns `/lib/modules/5.10.176/cfg80211.ko` and `compat.ko`. No installation was performed. Therefore run #64's IPK is **not accepted for installation**: it duplicates files already owned by the installed wireless stack. Its IPK SHA-256 is `ab96f9cd347c267079a8549469bb0260169ca76f37a12116a98f5d022c4b90a4`; the driver module SHA-256 is `0f9540e568d01bb2c5d469a1b7ba83f2a22a8a80e7ccfc1f6ad4837cac61a90c`.
- Vendor SDK run [#66](https://github.com/wildblue/wb8812xx/actions/runs/48531116254), commit `26508b8cbefd36333796ee7d2242cff81131b460`, successfully verified/extracted the SDK and built the pinned backports `compat.ko` and `cfg80211.ko`. RTL8812EU compiled and linked, but package creation failed with: `Package kmod-rtl8812eu is missing dependencies for the following libraries: cfg80211.ko`. The failure is package-provider metadata: the backports modules were compiled as loose modules, but the SDK did not have a built `kmod-cfg80211.provides` entry for the driver's strict dependency check. This is not a kernel ABI or driver C compilation failure.
- Corrective implementation: add a separate SDK package recipe that packages the actual pinned backports `compat.ko` and `cfg80211.ko` as a genuine `kmod-cfg80211` provider with version `5.10.176+5.15.92-1-1`. Build that provider first to generate real package metadata. The final RTL8812EU IPK must contain only `8812eu.ko` and declare `kmod-cfg80211 (=5.10.176+5.15.92-1-1)`, `kmod-usb-core`, and the exact kernel dependency. The provider IPK is a build-time dependency artifact only; do not install it over the router's already-installed package.
- Before a router test, compare the CI-built backports module hashes from `backports-sha256.txt` against the installed router files. The matching package version and vermagic are necessary but do not alone prove byte identity.
- Full OpenWrt build run [#109](https://github.com/wildblue/wb8812xx/actions/runs/48531116235) independently failed during matching kernel compilation; its RTL8812EU compile and artifact steps were skipped. This remains separate from the vendor SDK packaging path.

---

## Vendor SDK build run #57 — package payload lookup failure (2026-12-09)

- Run [#57](https://github.com/wildblue/wb8812xx/actions/runs/48396388742), commit `33ff884f49e3c4a6755d073a7075369ad6e2ef7a`, completed with failure at **Verify and stage package**.
- SDK checksum verification/extraction succeeded. The pinned OpenWrt 22.03.4 backports stage built `compat.ko`, `cfg80211.ko` and `Module.symvers`; the RTL8812EU driver compiled and the OpenWrt package recipe created `kmod-rtl8812eu_5.10.176+5.15.0.1-1_mips_24kc.ipk`.
- The package control metadata was successfully extracted and checked. It reports architecture `mips_24kc` and exact dependency `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`, matching the router's required kernel package ABI.
- The verifier then extracted the embedded `data.tar.gz` into a temporary directory, but `find "$package_data" -type f -name 8812eu.ko` returned no match. The job exited at `test -n "$module"`; ELF inspection and vermagic checks were not reached.
- The driver build log independently shows the package staging operation for `.../ipkg-mips_24kc/kmod-rtl8812eu/lib/modules/5.10.176/8812eu.ko` and reports the file as relocatable. Therefore compilation and package assembly are established, but the reason the verifier cannot see the module after payload extraction is not yet known. Do not assume it is a symlink, compression suffix, or archive-format issue without inspecting the actual members.
- Diagnostic artifact [16333030782](https://github.com/wildblue/wb8812xx/actions/runs/48396388742/artifacts/16333030782) contains the SDK/backports/driver logs and control metadata, but no staged IPK or module because the verifier failed before copying them to `output/`.
- **Next:** run #58 should preserve the embedded data archive and print: outer IPK member names; embedded data archive member names; every extracted path with file type/symlink target; and all entries matching `*8812eu*`. Then adjust lookup/extraction to the observed payload structure. Keep the MIPS big-endian ELF, vermagic, and exact kernel dependency checks unchanged. No installable artifact is accepted yet.

---

## Vendor SDK build run #44 — stale package source pin (2026-12-09)

- Run [#44](https://github.com/wildblue/wb8812xx/actions/runs/48346268950), commit `ee861c39382b800947d7fd818b8b8c7dae813f2f`, completed with failure. SDK checksum verification/extraction and the pinned OpenWrt backports download/configuration/build all succeeded. The driver C objects compiled and linked into `8812eu.o`; MODPOST failed on the single undefined symbol `regulatory_set_wiphy_regd_sync_rtnl`.
- The build command did contain `-DRTW_CFG80211_BACKPORT`, and the current branch's `os_dep/linux/wifi_regd.c` selects `regulatory_set_wiphy_regd_sync` when that macro is defined. The actual package source, however, is fetched separately using `PKG_SOURCE_VERSION:=28078dffec12d709906b0ea14108545287530ab4`. Inspecting that exact pinned revision showed its source still had only the Linux-version conditional and selected the old `_sync_rtnl` API on kernel 5.10. This explains why the previous code fix was not present in the compiled source; the flag itself was present.
- Corrective change: advance `PKG_SOURCE_VERSION` to `ee861c39382b800947d7fd818b8b8c7dae813f2f`, which includes both the API-selection fix and the package build-flag change. This change is now committed on `ci/gl-ar300m-nand`; the next vendor build must verify that the source tarball contains the corrected conditional and that MODPOST resolves it.
- No MODPOST bypass, fabricated symbol, module or IPK was produced. Keep the strict kernel ABI gate and all ELF/vermagic/package checks unchanged.

# Build log — current run ledger

## ABI forensic tooling created — 2026-12-09

- Inspected run #74 diagnostic artifact [16187943747](https://github.com/wildblue/wb8812xx/actions/runs/48097721695/artifacts/16187943747) directly. It contains the exact CI `.config.set`, `.config.target`, `.config.override`, final `.config`, and `.vermagic`.
- Run #74 `.vermagic` is `9d1155fa43593e4e80624b5d3e9933b3`; expected router package ABI remains `bcd3946ab03a646ea54610bdb622252d`.
- CI `.config.set` contains 2,019 active y/m entries. Against final normalized CI `.config`, 132 active entries do not survive normalization. Source overlap check: 110 of those entries are active in `.config.target`, 24 are active in `.config.override`. This is a source-tracing lead, not a basis for blindly deleting options: vermagic is calculated from `.config.set` before final Kconfig normalization.
- Added `scripts/analyze-kernel-abi.py` to reproduce the hash and generate differences, single-option sensitivity candidates, and optional source attribution. Added `.github/workflows/analyze-gl-ar300m-abi.yml` to analyze the full build's diagnostic artifact without rebuilding the kernel; added `.github/workflows/validate-abi-analysis.yml` for Python smoke tests and actionlint.
- Added `docs/abi-reconstruction.md` and updated `docs/development.md`.
- Validation run #6 ([48237271051](https://github.com/wildblue/wb8812xx/actions/runs/48237271051)) is in progress on commit `6a2645d`; check its terminal result before relying on the new workflow.
- Next: classify the 132 pre-normalization entries against the pinned Linux 5.10.176 Kconfig definitions and trace them to exact generic/ath79 fragments and package override generation. Do not remove entries merely because they disappear from final `.config`. Obtain original router build `.config.set` or reproduce it from exact source/profile inputs if possible.

---

## Current GitHub state — 2026-12-08 23:35 Europe/Berlin

### Full OpenWrt ABI build (path A)
- Branch head: [`224ddf33b4fb66ccf5b0aca84d00c91a36e75c12`](https://github.com/wildblue/wb8812xx/commit/224ddf33b4fb66ccf5b0aca84d00c91a36e75c12), “Capture feed commit provenance and key build cache by feed state”.
- Run #74 ([48097721695](https://github.com/wildblue/wb8812xx/actions/runs/48097721695)) completed with failure. Checkout, dependencies, source preparation, target configuration, feed revision capture, cache restore, host tools/MIPS toolchain and kernel compile step were reached; the kernel compile step failed. ABI diagnostics upload, cache save and notification succeeded. RTL8812EU module compilation, ABI/module verification and package upload were skipped.
- The precise failure details and generated ABI value have not yet been extracted from run #74's log/diagnostic artifact. Do not reuse the hashes from runs #69–#73 as if they were run #74 evidence.
- Runs #84 ([48175231891](https://github.com/wildblue/wb8812xx/actions/runs/48175231891)) and #93 ([48175493927](https://github.com/wildblue/wb8812xx/actions/runs/48175493927)) were both active on the same branch head and same workflow at inspection. Both had completed configuration, feed revision capture and cache restore, and were still building host tools/MIPS toolchain. This is redundant concurrent work; do not dispatch another full build. Inspect both outcomes and their cache effects before the next dispatch.
- The new commit records resolved package-feed commit provenance and keys the cache by feed state. Configuration, feed capture, cache restore and cache save worked in run #74; ABI success remains unproven.

### Vendor SDK path (B)
- SDK build run #32 ([48175748851](https://github.com/wildblue/wb8812xx/actions/runs/48175748851)) was active at inspection.
- Probe runs #125 ([48176641004](https://github.com/wildblue/wb8812xx/actions/runs/48176641004)) and #126 ([48176775628](https://github.com/wildblue/wb8812xx/actions/runs/48176775628)) completed with failure on commit `60db42597d2649c502627d13990a4e688b3e4034`. Their exact terminal step/error has not yet been retrieved; inspect logs before modifying the probe or SDK workflow.

### Acceptance state
- No compatible RTL8812EU IPK has been demonstrated.
- Required ABI remains `bcd3946ab03a646ea54610bdb622252d`; architecture `mips_24kc`; module ELF32 MIPS big-endian; kernel `5.10.176`; exact vermagic and package dependency are mandatory.
- No driver compile or artifact acceptance is credited until the strict ABI gate passes. No router install, firmware change, merge, tag or release was performed.

---

_Last reviewed: 2026-12-08 (Europe/Berlin)_

## Parallel workstream update — 2026-12-08

### A — full OpenWrt ABI path
- Run #72 ([48029844153](https://github.com/wildblue/wb8812xx/actions/runs/48029844153), commit `04108454741ba35b60b508f1dd91a31b84b1b398`) completed and failed at the strict ABI gate after kernel compilation: generated `9d1155fa43593e4e80624b5d3e9933b3`, expected `bcd3946ab03a646ea54610bdb622252d`. The improved diagnostic now compares router enabled entries with the actual `.config.set` ABI input and reports every symbol/value difference.
- Run #73 ([48035792185](https://github.com/wildblue/wb8812xx/actions/runs/48035792185), commit `b4f3e81a29488462d3d85814731b4b763c960fd8`) is active on a cold cache. At the latest check it was building OpenWrt host tools and the MIPS toolchain; kernel compilation has not started. No matching prior cache was available, so this run is also intended to seed the corrected cache for subsequent ABI iterations.

### B — vendor SDK / cfg80211 backports
- Run #10 ([48036072251](https://github.com/wildblue/wb8812xx/actions/runs/48036072251), commit `4c7c26999f501539c9f900437ebf289813fc48d8`) failed before MODPOST because the stripped SDK has no `mac80211` or `kmod-cfg80211` package definition; the new symvers guard correctly stopped the build.
- The workflow now stages `package/kernel/mac80211` and its patches from pinned OpenWrt revision `38ccc4768719c4a5f67e04383a299e17b6b825cb` (backports `5.15.92-1`). The vendor SDK's `include/kernel.mk` exposes the `collect_module_symvers` hook. Actionlint validation passed in [run 48037985557](https://github.com/wildblue/wb8812xx/actions/runs/48037985557).
- Runs #15 ([48037834111](https://github.com/wildblue/wb8812xx/actions/runs/48037834111), commit `a6e28e3f379c6bcc81b093d09b41a91c99899501`) and #16 ([48037985608](https://github.com/wildblue/wb8812xx/actions/runs/48037985608), commit `60db42597d2649c502627d13990a4e688b3e4034`) are still active. #15 began before duplicate workflow steps were removed and is not authoritative. #16 uses the cleaned workflow but currently exposes stale SDK package metadata (`kmod-cfg80211` bool/tristate conflict) and an inherited selection that builds many unrelated kmods. The next controlled change is to regenerate `tmp/.config-package.in` / `tmp/.packageinfo`, clear inherited package/all-kmods selections, explicitly select cfg80211 and RTL8812EU, and omit cfg80211's optional userspace runtime dependencies from the temporary symvers-only recipe. Do not start another expensive SDK run until these two active runs finish.

### C — driver/source audit
- Remains read-only. No speculative driver-source change has been made; continue checking Linux 5.10 API compatibility and USB IDs independently of the builds.

### D — package artifact verification
- The independent verifier passed 11 unit tests in [run 48038108313](https://github.com/wildblue/wb8812xx/actions/runs/48038108313), commit `db9e5e18dec23268e893ebd1b5d81e18756aecd8`.
- Draft [PR #8](https://github.com/wildblue/wb8812xx/pull/8) targets `ci/gl-ar300m-nand` and adds the verifier plus negative tests. It has not been merged and has not yet been run against a real driver IPK.

**Overall:** no compatible IPK has been produced or accepted. The strict ABI, MODPOST, architecture, endianness, vermagic, package-control and embedded-module checks remain mandatory.

## Runs #66 and #67 — vendor profile restored; ABI mismatch persists

- Both terminal outcomes were independently confirmed in the issue #1 notification feed and the Actions API. The notifier ran and succeeded in both jobs.
- Run #66 ([47465707146](https://github.com/wildblue/wb8812xx/actions/runs/47465707146), commit `ff235e60a405bb0dbd174c821b8d345ebb3ec9aa`, finished 2026-12-05 02:09:12Z) failed at step 5, **Configure GL-AR300M NAND and add the driver package**. The first genuine error was Python `FileNotFoundError` for the literal path `$GITHUB_WORKSPACE/gl-infra-builder/profiles/glinet_ar300m.yml`; the shell variable was not expanded in the Python path construction. This is a workflow scripting/path bug, not an OpenWrt or driver failure. Toolchain, kernel, driver, and ABI checks were not run. The ABI gate was not reached. Step 9 diagnostics upload and step 14 notifier succeeded.
- Run #67 ([47465731597](https://github.com/wildblue/wb8812xx/actions/runs/47465731597), commit `595aabdefc5baabb26fabbe01cd1446d6edbaddd`, finished 2026-12-05 02:32:26Z) passed configuration, cache restore, host tools, and MIPS toolchain. Kernel compilation reached the explicit ABI guard and failed: expected `bcd3946ab03a646ea54610bdb622252d`, generated `9d1155fa43593e4e80624b5d3e9933b3`. Thus the prior profile-path blocker is fixed, but the ABI mismatch from #65 is unchanged. Driver compilation, module architecture/vermagic verification, and package upload were skipped. Diagnostic artifact [15910865449](https://github.com/wildblue/wb8812xx/actions/runs/47465731597/artifacts/15910865449) uploaded successfully.
- Non-blocking warnings in #67 include missing optional `diffstat`, configure feature probes reporting unavailable optional headers/functions, and a Node `url.parse()` deprecation. These are not the failure. The first terminal blocker is the deliberate ABI comparison after kernel compilation.
- Next change: do not touch the ABI guard or try another blind config toggle. Compare artifact [15910865449](https://github.com/wildblue/wb8812xx/actions/runs/47465731597/artifacts/15910865449) against #65's [15894760549](https://github.com/wildblue/wb8812xx/actions/runs/47428657948), and trace the 131 active pre-normalization-only entries in `.config.set` to the GL vendor profile, package selections, and Kconfig fragments. Run #67 confirms the workflow now preserves the actual vendor profile and gets far enough to reproduce the same ABI hash.
- No installable IPK was produced in either run. The exact ABI gate did not pass; RTL8812EU module compilation and architecture/vermagic/package-control/artifact acceptance checks remain outstanding.

## Run #65 — ABI input still differs after package-selection cleanup

- Run #65 ([47428657948](https://github.com/wildblue/wb8812xx/actions/runs/47428657948), commit `22b994f1df03cb7b5adfa2253eac294a699494f3`) completed kernel compilation and failed only at the strict ABI gate: generated `9d1155fa43593e4e80624b5d3e9933b3`, expected `bcd3946ab03a646ea54610bdb622252d`. Driver compilation and package verification were correctly skipped.
- Downloaded and inspected diagnostic artifact [15894760549](https://github.com/wildblue/wb8812xx/actions/runs/47428657948/artifacts/15894760549). Its `.config.set` contains 8,062 symbols and 2,019 enabled `y/m` entries; recomputing the sorted-active MD5 reproduces `9d1155fa43593e4e80624b5d3e9933b3`.
- The final Kconfig-normalized kernel `.config` comparison is close to the captured router config: router 5,185 symbols / 1,894 active; CI 5,183 / 1,892. The only value differences are the compiler identification string and router-only `CONFIG_NF_CONNTRACK_CHAIN_EVENTS=y` and `CONFIG_SHORTCUT_FE=y`.
- **Important: those two router-only symbols are already present as `=y` in CI `.config.set`, `.config.target`, and `.config.override`.** They are dropped from the normalized CI `.config`; adding them again cannot explain or fix the ABI hash mismatch.
- CI `.config.set` has 2,019 active entries, while the normalized CI kernel `.config` has 1,892. There are 131 active entries in `.config.set` that do not survive into the normalized kernel config, and four active entries in the normalized config that are not active in `.config.set`. Several of the discarded entries are clearly foreign-architecture symbols (ARM, PPC, x86, etc.). These raw pre-normalization entries still participate in the ABI MD5.
- The next investigation must trace the 131 pre-normalization-only entries to the kernel config fragments and package-derived overrides that generated `.config.target` / `.config.override`. Do not blindly add the two final-config symbols, strip unknown symbols, or change the ABI gate. The original router build's `.config.set` (or its exact build inputs) remains the strongest missing evidence.
- The user's local `domino-team/openwrt-cc` tree is a 2018 OpenWrt CC 15.05-era source tree with Linux 3.18 and `ar71xx` targets. Its tracked GL-AR300M NAND config is historical reference material only; it cannot reproduce this router's OpenWrt 22.03.4 / ath79 / Linux 5.10.176 ABI. Its legacy feed update must not be run for this task.

## Follow-up — restore the vendor AR300M function profile (validation pending)

- Run #65's `.config.set` still hashes to `9d1155fa43593e4e80624b5d3e9933b3`, not the required `bcd3946ab03a646ea54610bdb622252d`.
- Downloaded artifacts from runs #62 and #65 and compared their active `.config.set` entries. The only five lines present in #62 but absent in #65 are the WireGuard/crypto options: `CONFIG_CRYPTO_LIB_CHACHA=m`, `CONFIG_CRYPTO_LIB_CHACHA20POLY1305=m`, `CONFIG_CRYPTO_LIB_CURVE25519=m`, `CONFIG_CRYPTO_LIB_POLY1305=m`, and `CONFIG_WIREGUARD=m`. All remaining active entries are identical. This isolates the previous all-kmods difference; it does not explain the remaining ABI mismatch.
- Inspected the pinned GL builder's `profiles/glinet_ar300m.yml`. The workflow had replaced this profile with an empty profile to avoid its private GitLab feed, thereby also dropping the vendor package list and `diffconfig`. The installed opkg inventory cannot prove that every original build-time package selection was installed in the rootfs.
- Commit [ff235e6](https://github.com/wildblue/wb8812xx/commit/ff235e60a405bb0dbd174c821b8d345ebb3ec9aa) changes profile generation to copy the vendor profile and remove only its private feed declaration. Commit [595aabd](https://github.com/wildblue/wb8812xx/commit/595aabdefc5baabb26fabbe01cd1446d6edbaddd) fixes the workflow's profile path lookup. This is a controlled, evidence-based test; it is **not yet validated**.
- No Actions run has been created for commit `595aabdefc5baabb26fabbe01cd1446d6edbaddd` by the GitHub connector push. Manually dispatch `.github/workflows/build-gl-ar300m-nand.yml` on branch `ci/gl-ar300m-nand`; inspect the first failure and the new `.config.set` artifact before any further config changes.

## Run #63 diagnosis and correction — validation pending

- Run #63 ([47394709846](https://github.com/wildblue/wb8812xx/actions/runs/47394709846), commit `e1424f77305aadac211acc9b66a9d3f53e60beca`) completed the kernel build and failed at the unchanged strict ABI gate: generated `28ce3a6392b66ef6d74fb85cccceda50`, expected `bcd3946ab03a646ea54610bdb622252d`. Driver compilation was correctly skipped.
- Downloaded and inspected diagnostic artifact [15878346614](https://github.com/wildblue/wb8812xx/actions/runs/47394709846/artifacts/15878346614), SHA-256 `72525bb9b4b898bb221858c71df6f8a4d752b2cbad13105a7e5c5544989efb82`. It confirms `.config.set` contains 2,024 active `y/m` entries and hashes to the reported `28ce...` ABI.
- Found two concrete causes of the remaining WireGuard/crypto selections:
  1. `scripts/import-firmware-package-selections.py` declared `KERNEL_CONFIG_SELECTION_EXCLUSIONS` for `kmod-wireguard` and `wireguard-tools`, but the write loop iterated over all `packages` rather than subtracting the exclusion set.
  2. The workflow still appended `CONFIG_ALL_KMODS=y`, which selects every kernel-module package and reintroduces `kmod-wireguard` and crypto module selections independently of the import helper.
- Corrected the import loop in commit [`1dbedf7`](https://github.com/wildblue/wb8812xx/commit/1dbedf7f80f33fb7470369cdb6c4f0f8479e48a2) and removed the all-kmods override in commit [`22b994f`](https://github.com/wildblue/wb8812xx/commit/22b994f1df03cb7b5adfa2253eac294a699494f3). The inventory report still includes all installed packages; only the two incompatible package selections are withheld from kernel config generation.
- Pushes triggered runs #64 ([47428652975](https://github.com/wildblue/wb8812xx/actions/runs/47428652975), script-only intermediate commit) and #65 ([47428657948](https://github.com/wildblue/wb8812xx/actions/runs/47428657948), both fixes). Both were in progress when this entry was written. Run #65 is the authoritative validation.
- Acceptance criteria unchanged: exact router ABI, correct MIPS big-endian module, matching vermagic and IPK metadata, then download and inspect the actual artifact. No force-install and no ABI-gate relaxation.


This file is a compact ledger of recent, decision-relevant build results. It is not a transcript. The complete historical log is preserved at [archive/build-log-through-2026-12-04.md](archive/build-log-through-2026-12-04.md).

## Notification pipeline

- The build workflow `.github/workflows/build-gl-ar300m-nand.yml` posts terminal status reports to [issue #1](https://github.com/wildblue/wb8812xx/issues/1) using its `if: always()` notifier step.
- A ChatGPT scheduled check is configured daily at approximately 08:00 Europe/Berlin to inspect that feed and the underlying Actions run/logs, then notify this conversation only for new completed runs.
- Direct webhook delivery into this chat is not available in the current integration; the issue feed plus scheduled check is the supported bridge.

## Current target gate

- Required kernel package: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`
- Required ABI: `bcd3946ab03a646ea54610bdb622252d`
- Current result: **no verified compatible IPK**.
- Never relax the exact ABI check.

## Recent runs

| Run | Commit | Result | First blocking issue | Follow-up |
|---|---|---|---|---|
| #65 — [47428657948](https://github.com/wildblue/wb8812xx/actions/runs/47428657948) | `22b994f` | Failed, strict ABI gate | Generated ABI `9d1155fa43593e4e80624b5d3e9933b3` differs from required `bcd3946ab03a646ea54610bdb622252d`; final config is close, but raw `.config.set` has 2,019 active entries | Trace the 131 active pre-normalization entries discarded by Kconfig; artifact `15894760549` |
| #62 — [47364222770](https://github.com/wildblue/wb8812xx/actions/runs/47364222770) | `df4ca88` | Failed, strict ABI gate | Kernel compile completed; generated ABI `28ce3a6392b66ef6d74fb85cccceda50` differs from required `bcd3946ab03a646ea54610bdb622252d` | Superseded by #65; artifact `15858746143` |
| #61 — [47363774241](https://github.com/wildblue/wb8812xx/actions/runs/47363774241) | `dc77400` | Failed, strict ABI gate | `CONFIG_ALL_KMODS=y` alone did not reproduce the router ABI | Superseded by the captured-config injection test in #62 |
| #60 — [47358414722](https://github.com/wildblue/wb8812xx/actions/runs/47358414722) | `cb5bb07` | Failed, strict ABI gate | Kernel compilation and diagnostics upload passed; generated ABI `6d0055959d5c7570f2f28b14d0a5d9f4` differs from required `bcd3946ab03a646ea54610bdb622252d` | Captured config comparison: 998 router-active options disabled/absent in CI; see analysis below |
| #59 — [47324841324](https://github.com/wildblue/wb8812xx/actions/runs/47324841324) | `5447b04` | Failed, strict ABI gate | Kernel build and diagnostic upload passed; generated ABI `6d0055959d5c7570f2f28b14d0a5d9f4` differs from required `bcd3946ab03a646ea54610bdb622252d` | Run #60 added final-config comparison and ABI diagnostics |
| #58 — [47324558699](https://github.com/wildblue/wb8812xx/actions/runs/47324558699) | `971bd4a` | Failed, strict ABI gate | Same generated ABI `6d0055959d5c7570f2f28b14d0a5d9f4`; diagnostics match #59 | Old top-level config append had no effect |
| #54 — [47311907668](https://github.com/wildblue/wb8812xx/actions/runs/47311907668) | `20f9315b652a4a0463272e6f94c7d7176038666a` | Failed, step 5 | `grep -q -no-dev` returned 1; installed unsquashfs does not advertise that option; extraction never ran | Fixed in `30cc3c1`; verify sudo extraction and status import |
| #53 — [47309444453](https://github.com/wildblue/wb8812xx/actions/runs/47309444453) | `6269dc2026de5750096ee41b1f97e75fee9aec50` | Failed, step 5 | `unsquashfs` exit 2 because runner cannot create `/dev/console` | Replaced by privileged extraction in `30cc3c1` |
| #52 — [47309387165](https://github.com/wildblue/wb8812xx/actions/runs/47309387165) | `e5541b5dd6e89dc5c36f2cc515dca854463cdcfd` | Failed, step 5 | Same unprivileged device-node extraction failure | Use no-device extraction |
| #51 — [47308635317](https://github.com/wildblue/wb8812xx/actions/runs/47308635317) | `3a43837882217795afd9eb000d191090954d4491` | Failed, step 5 | TAR extraction assumed `CONTROL` and `root` at archive root | Fixed by extracting full tree and locating files by name |
| #47 — [47259388811](https://github.com/wildblue/wb8812xx/actions/runs/47259388811) | `b28d987ab2357691c0d6a8db55a54c09233400f6` | Failed, kernel ABI gate | Generated ABI `5b1d1437929b15ed5199c7cbc04b442b` differed from router ABI | Keep gate; further config provenance required |
| #33 — [47075451090](https://github.com/wildblue/wb8812xx/actions/runs/47075451090) | `2ccceb23071234f85dd10d5db3074e566d1176a2` | CI build succeeded; target compatibility failed | Package ABI `dfa12458efebcf50327079c65701d158` differs from required `bcd3946ab03a646ea54610bdb622252d` | Artifact is invalid for this router; do not install |

## Run #62 — WireGuard package-selection conflict

- Re-downloaded artifact `15858746143` and rechecked the complete job log and all step summaries. Run #62 remains completed/failed at the ABI gate; the kernel build itself completed and driver/package steps were skipped.
- The 14 final kernel `.config` differences are: compiler text; `CONFIG_NF_CONNTRACK_CHAIN_EVENTS=y` and `CONFIG_SHORTCUT_FE=y` missing from CI; and WireGuard/ChaCha20/Poly1305/Curve25519 options enabled as modules in CI but disabled in the captured router config.
- The artifact's installed-package inventory contains `kmod-wireguard` and `wireguard-tools`. OpenWrt 22.03.4's `wireguard-tools` package definition has `DEPENDS:=... +kmod-wireguard`, so importing the userspace package selects the kernel module and introduces the crypto dependencies. The captured router kernel config explicitly disables `CONFIG_WIREGUARD` and the corresponding crypto library symbols.
- Updated `scripts/import-firmware-package-selections.py` to keep both packages in the installed-package inventory report while excluding their selections from the kernel-config input. This preserves the captured kernel config as the authoritative ABI input without falsifying the inventory. No ABI check was weakened; the next Actions run must prove the resulting hash equals `bcd3946ab03a646ea54610bdb622252d` before any driver compilation is allowed.

## Run #60 — configuration delta and supported injection path

- Run #60 ([47358414722](https://github.com/wildblue/wb8812xx/actions/runs/47358414722), commit `cb5bb07900f9a6e471bab693d0ff05243f29527c`) compiled the matching 5.10.176 kernel and uploaded diagnostics. The terminal failure was the strict ABI comparison, not a compiler error.
- Its ABI was `6d0055959d5c7570f2f28b14d0a5d9f4`, versus the required `bcd3946ab03a646ea54610bdb622252d`. The diagnostic artifact is [15855579146](https://github.com/wildblue/wb8812xx/actions/runs/47358414722/artifacts/15855579146).
- The final-config comparison counted 5,185 router symbols / 1,894 active `y/m` versus 2,681 CI symbols / 906 active `y/m`; 2,919 values differed. It found 998 router-active options disabled or absent in CI. This points to a broad kernel configuration/selection mismatch.
- Run #61 tests `CONFIG_ALL_KMODS=y` to test whether package selection accounts for the missing modules.
- Source inspection of OpenWrt 22.03.4 `include/target.mk` and `include/kernel-defaults.mk` identified the supported input: if `TOPDIR/env/kernel-config` exists, `include/target.mk` adds it to `LINUX_KCONFIG_LIST`; `Kernel/Configure/Default` uses that list to generate `.config.target`, then merges package-derived `.config.override` into `.config.set`. Run #62 copies the captured router config to this path after top-level `make defconfig`. This is the first workflow revision that actually feeds the captured config into the kernel Kconfig stage.
- The package override and Kconfig normalization remain in force. Only an exact `.vermagic` match can prove the new path works; no package is accepted yet.

## Runs #58 and #59 — kernel configuration evidence

- Both runs completed source preparation, firmware extraction/package inventory import, toolchain build, and `target/linux/compile`. The terminal failure was the deliberate ABI gate; driver compilation and package verification were correctly skipped.
- Both generated `.vermagic` values: `6d0055959d5c7570f2f28b14d0a5d9f4`; expected router ABI: `bcd3946ab03a646ea54610bdb622252d`.
- Both diagnostic artifacts were downloaded and inspected. `.config.set`, `.config.target`, `.config.override`, and `.vermagic` are byte-for-byte identical across the two runs. `.config.set` SHA-256: `00c723f41f0cc912008ab3058d87c23d712be65415e7866f5f5c2c426d1af003`; 7,752 lines and 944 enabled `y`/`m` entries.
- Run #59 artifact: [gl-ar300m-kernel-abi-diagnostics](https://api.github.com/repos/wildblue/rtl8812eu/actions/artifacts/15837538728), SHA-256 `7605ee509dacaf593f8615f786e22b98ef25d386ea9014929d244534bc7e3b3a`.
- Run #58 artifact: [gl-ar300m-kernel-abi-diagnostics](https://api.github.com/repos/wildblue/rtl8812eu/actions/artifacts/15839005965), SHA-256 `d0fa6f19241eed9862fc5e75646c64f76b63ff169a9107005e71eb15233a325d`.
- The supplied router `/proc/config.gz` is the final running-kernel `.config`, confirmed by IKCONFIG support (`configs.ko` contains `IKCFG_ST`; `modinfo` reports kernel `5.10.176`). It has 1,894 active `y`/`m` entries. Its sorted-active MD5 (`833b9943aad3be9dfd630b4e35b359ee`) is **not** the kernel package ABI because OpenWrt calculates `.vermagic` from `.config.set`, not the final normalized `.config`.
- Run #59 removed the incorrect append of the complete kernel `.config` to OpenWrt's top-level package `.config`. Identical diagnostic files across #58 and #59 confirm that the old append did not alter the kernel ABI input.
- Next: include the final normalized CI kernel `.config` in diagnostics, compare it with `configs/gl-ar300m-nand-kernel.config`, then trace the differences back to `.config.target` and `.config.override`. Do not directly substitute the final runtime `.config` for `.config.set` or weaken the ABI gate.

## Run #52 evidence

- Job: `144960537107`
- Checkout, dependencies, and GL/OpenWrt source preparation passed.
- Firmware archive SHA-256 check passed:
  `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b`.
- The archive's nested `CONTROL` and `root` were located; `BOARD=glinet_gl-ar300m-nand` check passed.
- `unsquashfs -f -d ... root` printed that it could not create `dev/console` because the runner is not superuser, extracted ordinary files, then returned exit code 2. Because the shell uses `set -e`, package inventory import and all build stages after extraction were skipped.
- Kconfig recursive dependency and feed warnings were emitted, but `make defconfig` had completed; they were not the terminal error in this run.
- The always-run ABI diagnostics upload found no files because the kernel build had not started.

## Fix committed; awaiting verification

Run #54 / commit `20f9315b652a4a0463272e6f94c7d7176038666a` failed at `unsquashfs -help 2>&1 | grep -q -- '-no-dev'` (exit 1). The Ubuntu 22.04 tool does not advertise this option; the extraction command itself was never reached. Commit `30cc3c126de97ae1228f372d44335a06df71a6f1` now uses `sudo unsquashfs -f` in the disposable runner-temp directory, then returns ownership to the runner. Next run must demonstrate successful extraction and successful package status inventory import before any build progress is claimed.

## Evidence standard

Every entry must identify the run ID, tested commit, terminal outcome, first genuine blocking error, and next action. Warnings that the build continues past must not be described as the failure. A successful package entry must also link to the artifact and record the results of the downloaded artifact inspection.

## Run #62 — captured kernel config injection and remaining ABI delta

- Run #62 ([47364222770](https://github.com/wildblue/wb8812xx/actions/runs/47364222770), commit `df4ca88e6b05f0efa277a03f87c3665615e65eac`) completed and failed only at the strict ABI guard. Steps 1–7 passed, step 8 failed, diagnostics upload (step 9) passed, package compilation/verification/upload (steps 11–13) were skipped, and the issue #1 notifier (step 14) passed.
- Expected ABI: `bcd3946ab03a646ea54610bdb622252d`; generated ABI: `28ce3a6392b66ef6d74fb85cccceda50`.
- Diagnostic artifact [15858746143](https://github.com/wildblue/wb8812xx/actions/runs/47364222770/artifacts/15858746143), SHA-256 `028b684c16ffbcdb35a4288bbc7769fcd4afc7b84bf5e942632d5dc3e48ef6f8`. Artifact includes top-level `.config`, final kernel `.config`, `.config.set`, `.config.target`, `.config.override`, `.vermagic`, config comparison, and installed package inventory.
- Recomputed the OpenWrt ABI exactly from enabled `y/m` entries in `.config.set` (8,063 symbols, 2,024 active entries); sorted active-line MD5 is exactly `28ce3a6392b66ef6d74fb85cccceda50`.
- Final normalized config comparison: router 5,185 symbols / 1,894 active; CI 5,187 / 1,902; 14 values differ. Differences: `CONFIG_CC_VERSION_TEXT`; crypto architecture/ChaCha/Poly1305/Curve25519 selections; `CONFIG_WIREGUARD` and debug; and router-only `CONFIG_NF_CONNTRACK_CHAIN_EVENTS=y`, `CONFIG_SHORTCUT_FE=y`.
- The final CI `.config` reports GCC build string `r19160+1016-7ea2f3d6e2`, but `.config.set` records `r20123-38ccc47687`. Since the ABI hash includes only lines ending in `=y` or `=m`, this text-only difference does not directly contribute to the ABI hash.
- `.config.override` enables `CONFIG_CRYPTO_LIB_CHACHA=m`, `CONFIG_CRYPTO_LIB_CHACHA20POLY1305=m`, and `CONFIG_WIREGUARD=m`, while `.config.target` disables some related options. Next trace the origin of these package overrides and compare enabled symbols in `.config.set` against the captured router config; make only the smallest justified correction.
- The full job log was retrieved (14,370,888 characters); first terminal error is the deliberate ABI mismatch at step 8. Kconfig/compiler warnings and Node deprecation notices were non-terminal.


## Run #69 and vendor SDK run #9 — near-match config and MODPOST failure (2026-12-07)

- Full OpenWrt run #69 ([47616130979](https://github.com/wildblue/wb8812xx/actions/runs/47616130979), commit `46116925df8c09938c3ab5d14d4163f17d45cc7a`) completed host tools, MIPS toolchain, and Linux 5.10.176 kernel compilation. It then failed only at the strict ABI guard: generated `9d1155fa43593e4e80624b5d3e9933b3`, expected `bcd3946ab03a646ea54610bdb622252d`. Driver compilation and package verification were skipped.
- Run #69 diagnostic artifact [15974706297](https://github.com/wildblue/wb8812xx/actions/runs/47616130979/artifacts/15974706297), ZIP SHA-256 `15bba9cb69702443bba0b6f85e11c575ba04491bbf36c9d5f37e52d40a64ffec`, was downloaded and inspected. Its `.config.set` has 8,063 lines / 2,019 active `y/m` entries; recomputed sorted-active MD5 is exactly `9d1155fa43593e4e80624b5d3e9933b3` (file SHA-256 `8b9ca6c3bc8b2cf23faa25b3e7ba3a582e2c27997796f834c2784c6582c15afe`).
- The final normalized kernel `.config` has 1,892 active entries versus 1,894 in the router capture. Exactly three values differ: compiler identification text; router `CONFIG_NF_CONNTRACK_CHAIN_EVENTS=y`; and router `CONFIG_SHORTCUT_FE=y`. Both router options are present as `=y` in CI `.config.set`, `.config.target`, and `.config.override`, but are absent from the final normalized `.config`. Thus they contribute to the pre-normalization ABI hash even though Kconfig drops them from the effective configuration. The near-identical final config does not establish the required ABI.
- The run's cache-save step was skipped because the earlier ABI guard had already failed, despite the kernel build having completed. The workflow comment intended to preserve successful kernel products before driver compilation, so the cache condition was corrected to run with `always()` only when the kernel-compile step itself succeeded. The cache remains keyed to the exact source revisions and package recipe.
- Vendor SDK run #9 ([47616130949](https://github.com/wildblue/wb8812xx/actions/runs/47616130949), same commit) verified and extracted the GL.iNet AR300M SDK archive, confirmed kernel release `5.10.176`, and compiled all RTL8812EU source objects. It failed at MODPOST because cfg80211 symbols were not found in the SDK's symbol inputs, including `cfg80211_external_auth_request`, `cfg80211_rx_mgmt_khz`, `cfg80211_mgmt_tx_status`, `wiphy_new_nm`, and `wiphy_register`. The SDK kernel `Module.symvers` has 11,620 lines; the diagnostic scan found no mac80211/backports files under `staging_dir`. The failure is therefore at wireless symbol resolution, not C compilation. Do not bypass MODPOST or fabricate symbol exports. The next check is to identify the matching GL/OpenWrt mac80211 backports build inputs and supply the correct symbol-version data to the external-module build.
- The vendor SDK run's diagnostic artifact [15973672255](https://github.com/wildblue/wb8812xx/actions/runs/47616130949/artifacts/15973672255), SHA-256 `252f82197ae7e3bebf7c43a74fb7d86b6b7545573d1525b914dee5ac30d51f74`, contains the SDK environment report and full driver build log; it contains no IPK or verified module.
- The user's local `~/glinet/openwrt-cc_sdk` is a separate historical Domino/OpenWrt CC tree: origin `domino-team/openwrt-cc`, commit `8b181297c34d14d3ca521cc9f31430d561dbc688` dated 2018-11-01, with `CONFIG_LINUX_3_18=y` in all four tracked configs. Its NAND profile targets the old `ar71xx/nand/GLAR300MNAND`, not the current `ath79/nand` Linux 5.10.176 firmware. It is useful only as historical reference; feeds were not updated and no build was run.
- Next: use the newly fixed cache-save behavior on the next run; continue seeking the exact 4.3.31 vendor `.config.set`/build output for ABI provenance; separately trace the vendor SDK's missing cfg80211/backports symbols. No compatible IPK has been produced.


## Vendor SDK 4.3.6 archive inspection — 2026-12-09

- Verified archive SHA-256 `bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9`. Archive size is 114,838,756 bytes; root is `openwrt-sdk-ath79-nand_gcc-11.2.0_musl.Linux-x86_64/`.
- Found the exact ath79 kernel fragments: generic Linux 5.10, ath79 common, ath79 generic, and ath79 NAND. In particular, `target/linux/ath79/nand/config-default` exists and enables NAND, SPI NAND, UBI, UBIFS and supporting options; `target/linux/ath79/generic/config-default` contains PHY, GPIO watchdog, I2C and switch PHY settings.
- Found the prebuilt kernel tree `build_dir/target-mips_24kc_musl/linux-ath79_nand/linux-5.10.176`, kernel release `5.10.176`, MIPS generated headers, final `.config`, `Module.symvers`, and generated Kconfig metadata.
- Searched archive inventory: no original `.config.set`, `.config.target`, `.config.override`, or `.vermagic` was found. The final SDK `.config` active-line hash is `72655cf9d3962c317a81d9758682ef9c`; it is a normalized-config hash and **not** a valid substitute for the ABI input hash.
- The AR300M manifest in glbuilder declares the exact required kernel package `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. The same checkout current `.config` selects AR750, so that top-level model selection is not evidence of an AR300M build. The glbuilder tree is a wrapper/package builder, not the complete OpenWrt source tree.
- A fragment-vs-final-config diagnostic is currently running on the Termux device. Await the result; then inspect the SDK Kconfig merge scripts and optimize the comparison so the archived `.config` is read once. No ABI gate or kernel configuration has been changed.

Detailed inventory and next actions: [docs/sdk-4.3.6-inspection.md](sdk-4.3.6-inspection.md).


## Vendor SDK build run #9 — current blocker reconfirmed (2026-12-09)

- Run [#9](https://github.com/wildblue/wb8812xx/actions/runs/47616130949), commit `46116925df8c09938c3ab5d14d4163f17d45cc7a`, was inspected from its full job log. The SDK archive verified and extracted; Linux 5.10.176 was found; RTL8812EU source objects compiled. MODPOST then failed on unresolved cfg80211 exports, including `cfg80211_external_auth_request`, `cfg80211_rx_mgmt_khz`, `cfg80211_mgmt_tx_status`, `wiphy_new_nm`, and `wiphy_register`.
- The SDK `Module.symvers` has 11,620 lines; the SDK report found no mac80211/backports development files under `staging_dir`. No `.ko` passed MODPOST and no IPK was created.
- Current branch head is `12d3932b9cc8b1602cfcfe9ca982915d0d8512e0`. The current vendor build workflow contains feed normalization (remove recursive self-include and identical duplicate feed declarations; fail on conflicting feed definitions), but no run has yet tested that workflow revision.
- Next: stage/build the matching OpenWrt 22.03.4 wireless backports (`package/kernel/mac80211`) against the vendor Linux 5.10.176 tree and feed the genuine cfg80211/mac80211 symbol-version data into MODPOST. Do not bypass MODPOST or fabricate symbols. Re-run only after this fix is implemented.


## Termux SDK forensics and backports investigation — 2026-12-09

### Local SDK archive and kernel tree

- Verified archive: `sdk-ar300m-4.3.6.tar.xz`; SHA-256 `bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9`; reported size 114,838,756 bytes.
- Full extracted SDK: `~/glinet/ar300m-sdk-full`; package-builder wrapper: `~/glinet/sdk_glinet_GL-AR300M`; evidence directory: `~/glinet/Analysis`.
- Kernel tree: `build_dir/target-mips_24kc_musl/linux-ath79_nand/linux-5.10.176`, approximately 194 MB. `include/config/kernel.release` and `include/generated/utsrelease.h` identify 5.10.176.
- Kernel tree SHA-256: `.config` = `e10291e5a463ccc59e8cd3197146b2ff558f466104c6c36084f7767475cbebb6`; `Module.symvers` = `6af70f19b62c56eea233222d9f8daebd3ce15826c952f1b250c5024b43779e97`; `include/config/kernel.release` = `7fc243f31769d191a8cbdbf0ca28de419ed54d18e3ebca526043edf94ad8b4ee`; `include/generated/utsrelease.h` = `e423fa99fa270ac711f2e879f8860a332fae3d53a57a18f336637eeecae7d2d1`.
- The tree has generated config headers, `Module.symvers`, `scripts/Makefile.modpost`, and host helper launchers/binaries, but no `.ko` files were found. `CONFIG_MODVERSIONS` is disabled, so Module.symvers CRCs are zero; exported symbol presence remains required.
- Missing `include/asm`, `include/linux/compiler-version.h`, and root `Kbuild` were observed but not established as fatal. Do not create these manually.

### Termux host incompatibility

- Termux host: Android ARM64. SDK compiler wrapper calls x86-64 `ld-linux-x86-64.so.2`; `runas.so`, `.modpost.bin`, and `.fixdep.bin` are x86-64.
- SDK MIPS compiler wrapper fails in Termux with `Exec format error`, exit 126. A local `make ARCH=mips kernelrelease` printed 5.10.176 but emitted unsupported MIPS compiler options against the Termux aarch64 compiler; it is not a successful build check.
- GitHub Actions x86-64 Linux is the build host. Termux remains the inspection/control host.

### Config reconstruction corrections

- Active fragments from `include/target.mk`: `target/linux/generic/config-5.10`, `target/linux/ath79/config-5.10`, `target/linux/ath79/nand/config-default`. The existing `target/linux/ath79/generic/config-default` file is not part of this active sequence.
- Base merge: `perl kconfig.pl + + F1 F2 F3`; override merge: `perl kconfig.pl 'm+' '+' .config.target /dev/null .config.override`.
- `kconfig.pl` is a fragment merger, not Kconfig normalization. The inspected configure recipe builds `.config.target`, creates package-derived `.config.override`, merges to `.config.set`, then filters INITRAMFS settings. No oldconfig/olddefconfig/syncconfig/silentoldconfig invocation was found in the searched SDK paths.
- Builder `.config` has 355 package selections and no kernel selections. Its `.packageinfo` is empty because `sdk/prepare` failed on Termux hardlink EPERM. The provisional `.config.set` hash `c27c1f0f14e493115dc32eb4b83f7ea7` is invalid as ABI evidence.
- SDK `include/kernel.mk` uses `.vermagic` if present, otherwise fallback `bcd3946ab03a646ea54610bdb622252d`. No `.vermagic` was found; matching fallback/manifest is not proof of calculated ABI.
- Full details: [SDK inspection](sdk-4.3.6-inspection.md) and [ABI reconstruction](abi-reconstruction.md).

### Matching wireless backports source inspected

At OpenWrt source revision `38ccc4768719c4a5f67e04383a299e17b6b825cb`, `package/kernel/mac80211/Makefile` pins backports `5.15.92-1`, archive SHA-256 `d518e3614a0a8b635e7b7febf2a3ee1645a95d953fd353920ceee22f159f26f1`. The recipe defines `kmod-cfg80211` and `kmod-mac80211`, compiling against the selected Linux kernel build tree. This source recipe is inspected but not integrated into the vendor workflow.

The current vendor workflow's feed normalizer removes the recursive `src-include defaults feeds.conf.default` and byte-identical duplicate feed declarations, and fails on conflicting feed definitions. The current workflow has not yet been executed after this change. It copies only the RTL8812EU Makefile; it does not stage or build mac80211/cfg80211 backports.

### Next action

Adapt the pinned backports recipe/patches to the vendor SDK's Linux 5.10.176 tree, build cfg80211/backports and supply genuine symbol data to RTL8812EU MODPOST. Then verify strict ABI and package gates. Do not suppress MODPOST, fabricate exports, or treat a C-only compile as a successful module build.


### Corrections to earlier SDK notes — 2026-12-09

Two earlier observations are superseded by direct inspection of the current SDK build rules:

- The active kernel fragment list is three files: \`target/linux/generic/config-5.10\`, \`target/linux/ath79/config-5.10\`, and \`target/linux/ath79/nand/config-default\`. The archive contains \`target/linux/ath79/generic/config-default\`, but \`include/target.mk\` does not include it in the active merge sequence.
- An earlier build-log entry described the vendor workflow as staging \`package/kernel/mac80211\` and its patches. That is not true of the current \`ci/gl-ar300m-nand\` workflow revision: direct inspection shows it copies only \`package/rtl8812eu/Makefile\`, normalizes feed declarations, and invokes the package build. It does not stage/build the backports stack. The OpenWrt 22.03.4 backports recipe has now been inspected as a reference, but integration remains future work.


## Vendor SDK run #58 — verifier used the wrong tar mode (2026-12-09)

- Run [#58](https://github.com/wildblue/wb8812xx/actions/runs/48403029819), commit `3d85878417daebe95aa32edc0d1ca5f7e263c35c`, completed with failure in `Verify and stage package`; the diagnostic artifact upload succeeded (artifact [16333834333](https://github.com/wildblue/wb8812xx/actions/runs/48403029819/artifacts/16333834333)).
- Driver compilation and IPK creation succeeded. The package control metadata reports architecture `mips_24kc` and dependency `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`.
- The first failing verifier command was `tar -tvf "$ipk"`. The IPK is a gzip-compressed tar archive: the preceding `tar -xzOf "$ipk" ./control.tar.gz` successfully extracted the control metadata, while the listing command omitted `-z`. The shell therefore stopped before extracting `data.tar.gz`. The artifact contains no embedded data archive, payload tree, or module candidate report, corroborating that the later diagnostics never ran.
- Corrected the listing to `tar -tzvf "$ipk"` in commit [e79d87dfa17099fbf43477f2a1a2c8011ff1c957](https://github.com/wildblue/wb8812xx/commit/e79d87dfa17099fbf43477f2a1c8011ff1c957). No compatibility check was weakened.
- Next: run #59 must pass archive listing/extraction, identify the actual packaged `8812eu.ko`, and then pass ELF32 MIPS big-endian and Linux 5.10.176 vermagic checks. Package remains **unverified** until the downloaded artifact is independently inspected.


## Vendor SDK run #59 — embedded payload extraction did not complete (2026-12-09)

- Run [#59](https://github.com/wildblue/wb8812xx/actions/runs/48404232287), commit `e79d87dfa17099fbf43477f2a1a2c8011ff1c957`, failed in `Verify and stage package`; diagnostic artifact [16334727420](https://github.com/wildblue/wb8812xx/actions/runs/48404232287/artifacts/16334727420) uploaded.
- The driver compiled and the IPK was created. Control metadata again confirms `mips_24kc` and `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`.
- The corrected outer archive listing is now in the workflow. However, the uploaded artifact contains no `rtl8812eu-data.tar.gz`, payload-tree report, or module-candidate report. This places the failure before payload extraction/report generation. The old script hard-coded the member path `./data.tar.gz`; a mismatch is the leading explanation, but the available log does not include the tar stderr needed to prove it.
- Commit [9e2bf1f6903ee46a245f20a20992ab328d5bf1ea](https://github.com/wildblue/wb8812xx/commit/9e2bf1f6903ee46a245f20a20992ab328d5bf1ea) now stages the IPK before verification, records file type and magic bytes, persists the outer archive member list, discovers the embedded `data.tar*` member by name, and extracts that exact member. The member list is included in diagnostic artifacts.
- Next: run #60 should establish the archive's actual layout and proceed to module discovery/ELF/vermagic checks. No installable package is claimed.


### Follow-up correction — archive member matcher

The first dynamic-member matcher committed for run #60 had over-escaped dots in its extended regular expression. This was caught by inspecting the committed workflow before accepting its result. The matcher now uses literal-dot bracket expressions (`[.]`) in commit [048ff2fdb08f64120da3d02f190fecba8539757c](https://github.com/wildblue/wb8812xx/commit/048ff2fdb08f64120da3d02f190fecba8539757c). Run #60 was already launched from the preceding commit; #61 is the first run with the corrected matcher.


## Vendor SDK run #63 — verifier dependency-string mismatch (2026-12-09)

- Run [#63](https://github.com/wildblue/wb8812xx/actions/runs/48410436536), commit `56500b9104e44dbc25844878a4774bcfaf63a3d6`, completed with failure in `Verify and stage package`; artifact [16336798327](https://github.com/wildblue/wb8812xx/actions/runs/48410436536/artifacts/16336798327) uploaded.
- SDK validation, backports build, RTL8812EU driver compilation and IPK creation all succeeded. The control file reports `Architecture: mips_24kc` and `Depends: kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d), kmod-usb-core`, which contains the exact required kernel ABI.
- The verifier's grep was incorrect: it searched for `kernel (= 5.10.176-...)` with a space after the equals sign. OpenWrt's generated control metadata uses `kernel (=5.10.176-...)` without that space. With `set -e`, grep returned 1 and terminated the step before package staging, outer archive inspection, module extraction, ELF inspection or vermagic checks. This is now proven by the printed control file and absence of any later verifier output.
- Corrected the exact check in commit [6f9e32b754e0413320b4698c5907b5bacde13a08](https://github.com/wildblue/wb8812xx/commit/6f9e32b754e0413320b4698c5907b5bacde13a08): match `kernel (=$EXPECTED_KERNEL)`, and emit an explicit mismatch diagnostic showing the actual `Depends:` line if the check fails.
- Next: run the corrected workflow. The package remains **unverified** until the embedded `8812eu.ko` passes MIPS big-endian ELF and Linux 5.10.176 vermagic checks and the downloaded artifact is independently inspected.


## Vendor SDK run #64 — package built, verified and independently inspected (2026-12-09)

- Run [#64](https://github.com/wildblue/wb8812xx/actions/runs/48412945294), commit [6f9e32b754e0413320b4698c5907b5bacde13a08](https://github.com/wildblue/wb8812xx/commit/6f9e32b754e0413320b4698c5907b5bacde13a08), completed successfully. All workflow steps passed, including `Verify and stage package` and artifact upload.
- The verifier extracted the actual IPK payload and checked the driver module: ELF32, MIPS, big-endian; vermagic `5.10.176 mod_unload MIPS32_R2 32BIT`.
- Downloaded artifact [16339452174](https://github.com/wildblue/wb8812xx/actions/runs/48412945294/artifacts/16339452174) and independently inspected its ZIP contents. Artifact ZIP SHA-256: `ab8c768c5cd5d8004f0f4f71e55a2611e16c63c52bb4acbfc09cc4718c289329`.
- Extracted the staged IPK and its embedded `data.tar.gz`. Control metadata confirms `Architecture: mips_24kc` and exact dependency `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`, plus `kmod-usb-core`.
- Embedded payload contains `8812eu.ko`, `cfg80211.ko`, `compat.ko`, and the module autoload file `/etc/modules.d/rtl8812eu`.
- Independently checked all three embedded modules with `file`, `readelf`, and `modinfo`: each is ELF32 MIPS big-endian, MIPS32r2, with vermagic `5.10.176 mod_unload MIPS32_R2 32BIT`.
- Byte comparison confirms the separately staged `8812eu.ko` is identical to the module inside the IPK. Driver module SHA-256: `0f9540e568d01bb2c5d469a1b7ba83f2a22a8a80e7ccfc1f6ad4837cac61a90c`. IPK SHA-256: `ab96f9cd347c267079a8549469bb0260169ca76f37a12116a98f5d022c4b90a4`.
- **Result:** the package artifact passes the current build, architecture, kernel dependency, module ELF and vermagic checks. It is not yet proven to install cleanly or operate correctly on the router. Before installation, review ownership/conflict implications of bundling `cfg80211.ko` and `compat.ko` alongside the driver; then test on the GL-AR300M with a rollback plan.
