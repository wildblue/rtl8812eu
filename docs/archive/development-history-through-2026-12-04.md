# RTL8812EU OpenWrt development status

## Current target assessment — 2026-12-03 (Europe/Berlin)

**Important correction: the previously verified CI IPK is not compatible with the user's installed GL.iNet firmware. Do not install it.**

Run #33 successfully built and packaged the driver against the CI builder's kernel ABI `5.10.176-1-dfa12458efebcf50327079c65701d158`. The router itself reports the installed kernel package ABI `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. The package architecture matches (`mips_24kc`), but the kernel ABI does not. This is a hard package dependency mismatch, not an architecture issue. Do not use `--force-depends` or `--force-architecture`.

### Authoritative router details

- Device: GL.iNet GL-AR300M NAND; QCA9533
- GL.iNet firmware: `4.3.31` (`/etc/glversion`)
- OpenWrt base: `22.03.4`, revision `r20123-38ccc47687`
- Target/subtarget: `ath79/nand`
- Kernel: `5.10.176`
- Architecture: `mips_24kc`
- Installed kernel package: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`
- Installed `kmod-cfg80211` and `kmod-mac80211`: `5.10.176+5.15.92-1-1`; their dependencies use the same `bcd394...` kernel ABI.
- Configured package feeds were refreshed successfully with `opkg update`; this did not expose a matching alternate kernel package candidate.

### Official firmware archive inspection

The user supplied `ar300m-4.3.31_release1-484-1124-1795455077.tar` (14,951,279 bytes; SHA-256 `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b`). Its contents are a sysupgrade directory with `CONTROL`, `kernel`, and `root` entries. `CONTROL` identifies `BOARD=glinet_gl-ar300m-nand`.

The archive's kernel is a MIPS uImage containing Linux `5.10.176`, built with OpenWrt revision `r20123-38ccc47687`, GCC 11.2.0 and binutils 2.37; its build timestamp is 2023-04-09 12:27:46 UTC. The decompressed kernel payload was inspected. The root image is SquashFS 4.0, XZ-compressed. The ABI hash `bcd394...` was **not independently extracted from the archive**; it remains authoritative because it was reported by the running router's installed kernel package metadata. The archive inspection confirms kernel build lineage, but does not by itself reproduce the proprietary GL.iNet package ABI.

### Build result versus device compatibility

- CI run #33: run `47075451090`, job `144145376063`, tested commit `2ccceb23071234f85dd10d5db3074e566d1176a2`; successful for the CI builder's own ABI.
- Run #33 package ABI: `5.10.176-1-dfa12458efebcf50327079c65701d158`.
- Actual router ABI: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`.
- Result: compilation and artifact inspection succeeded, but **device compatibility failed** at package dependency level. The previous statement that the package was verified for the real GL-AR300M NAND firmware was incorrect and is superseded by this finding.
- Physical installation and wireless operation have not been tested. The IPK must not be installed on the router.

### Source/build-environment research

The public `jcleng/gl-ar300m-ext-nand` repository is an ImmortalWrt 25.12.2 self-use firmware build, not the source tree or SDK for GL.iNet 4.3.31 / OpenWrt 22.03.4. It is useful only as a general AR300M NAND build reference; its firmware and packages must not be treated as compatible with this router.

The public GL.iNet SDK repository documents an `ath79-1907` SDK based on OpenWrt 19.07.7, not a matching public 22.03.4 `ath79/nand` SDK for this firmware. A simple switch to that SDK would not reproduce the required ABI.

### Next engineering objective

Find or reproduce the exact GL.iNet 4.3.31 kernel/package build environment that generates ABI `bcd3946ab03a646ea54610bdb622252d`. Only then rebuild the driver and verify that the generated IPK control dependency exactly matches the router. Do not change the router firmware, force-install the existing package, merge branches, or publish a release.

## Previous CI result — retained as historical evidence

Run #33 (`47075451090`, job `144145376063`, commit `2ccceb23071234f85dd10d5db3074e566d1176a2`) completed successfully. The complete job log was retrieved and inspected. All workflow steps passed, including OpenWrt preparation, host tools, MIPS toolchain, kernel build, RTL8812EU compilation, external link, MODPOST, IPK creation, CI-ABI verification, ELF checks, vermagic, and artifact upload.

The CI package's dependency was `kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158)`; this was later proven not to match the router's installed ABI. The artifact and package hashes and inspection details remain in [build-log.md](build-log.md). Run #33 is evidence that the driver compiles in that CI environment, not evidence that the package can be installed on the user's router.

## Goal and scope



Build a verified, installable OpenWrt kernel-module package (`kmod-rtl8812eu`) for the GL.iNet GL-AR300M NAND router. All work stays on `ci/gl-ar300m-nand`. Do not merge to the default branch, publish a release, or change router firmware.

## Exact target

- Device: GL.iNet GL-AR300M NAND
- OpenWrt: 22.03.4, revision `r20123-38ccc47687`
- Target/subtarget: `ath79/nand`
- SoC: Qualcomm Atheros QCA9533
- Package architecture: `mips_24kc`
- CPU ELF: MIPS, big-endian
- Kernel: `5.10.176`
- Required kernel package ABI/version from the running router: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`

These are required target constraints, not evidence of a successful package build.

## Current verified state

**CI build verified; router compatibility not verified and currently known to be mismatched.**

Run #33 compiled and packaged the module and passed its own workflow checks. However, the package's exact kernel ABI is `dfa124...`, while the router requires `bcd394...`. The resulting IPK is not installable on the actual device under normal opkg dependency checking. Do not call this a device-compatible package and do not install it.

The next milestone is a reproducible build against the actual GL.iNet kernel package ABI `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. Hardware testing remains blocked until that matching IPK exists and its control metadata, module ELF, vermagic, and artifact contents are independently checked.

## Build pipeline



Workflow: `.github/workflows/build-gl-ar300m-nand.yml`

It is configured for pushes to `ci/gl-ar300m-nand` affecting the workflow/package/include paths and for manual dispatch. It pins the OpenWrt and GL infrastructure-builder revisions, configures the GL-AR300M NAND target, restores compatible OpenWrt build caches, builds incrementally, checks ABI/ELF/vermagic, and uploads an artifact.

### Incremental build cache (added 2026-12-02)

The workflow now uses `actions/cache/restore@v4` and `actions/cache/save@v4` to preserve the OpenWrt download directory, host tools, MIPS toolchain, target staging directory, and host/toolchain/target build directories. The cache key is scoped to the runner OS, exact pinned OpenWrt and GL builder revisions, and the RTL8812EU package Makefile hash. A restore-key prefix permits reuse of a compatible toolchain/kernel cache when only the package recipe changes.

The cache is saved immediately after `make target/linux/compile` succeeds and before compiling the external driver. This is deliberate: a later driver compile or MODPOST failure should not throw away the expensive completed kernel/toolchain work. Subsequent runs still execute OpenWrt's `make tools/install`, `make toolchain/install`, and `make target/linux/compile`, but these should be incremental against the restored state; only the changed driver components should need rebuilding.

The first run after this change still has to populate the cache and therefore remains a full build. Cache effectiveness and actual time savings are not yet verified. GitHub Actions cache limits/eviction may require trimming cached directories if the cache becomes too large. ABI compatibility remains guarded by exact revision-scoped keys and the existing package/module verification steps.

Required final artifact: `rtl8812eu-gl-ar300m-nand`, containing:
- `kmod-rtl8812eu_*.ipk`
- matching `8812eu.ko`
- `build-info.txt`

Required verification:
1. IPK control metadata has the exact expected kernel dependency/ABI.
2. Package architecture and dependencies are appropriate for the target.
3. Module ELF machine is MIPS and byte order is big-endian.
4. Module vermagic matches kernel `5.10.176` and the target kernel build.
5. The module inside the IPK matches the separately supplied `8812eu.ko`.
6. The successful workflow artifact is downloaded and its contents inspected.

Do not claim success based only on compilation or an artifact-upload step.

## Recent technical fixes

- Linux 5.10 lacks <linux/byteorder.h>; target build preparation uses <asm/byteorder.h>.
- The target kernel is big-endian. The driver build sets CONFIG_BIG_ENDIAN and disables its default x86 platform selection with CONFIG_PLATFORM_I386_PC=n.
- The driver's x86 default previously injected CONFIG_LITTLE_ENDIAN, conflicting with the MIPS big-endian setting.
- OpenWrt 22.03 uses cfg80211 backports 5.15.92 while the base kernel is 5.10.176. Run #27 verified the merged symvers path and exported regulatory_set_wiphy_regd_sync symbol, but failed because the staged backports header was included without its 5.10 version/rfkill compatibility definitions and the broad mac80211 include path shadowed the Realtek sta_info.h. Commit e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707 narrows the header compatibility inputs and removes the conflicting global include paths; a new Actions run has not yet been confirmed.

See [build-log.md](build-log.md) for the chronological run/failure record.


### Run 21 — cfg80211 preparation patch did not match

- Run ID: `46881076580`
- Commit: `b0615433769317b511fcd41d892624f386b0ca0b`
- Result: failed in `Compile RTL8812EU module`, before C compilation.
- First fatal error: `AssertionError: expected one cfg80211 compatibility block, found 0` in the package `Build/Prepare` command.
- Root cause: the Python regular expression in the Makefile was over-escaped. It searched for literal backslash sequences rather than tabs, parentheses, and line breaks in the pinned source file. The source block was present; the patch matcher was wrong.
- The OpenWrt host tools, MIPS toolchain, kernel compile, and cache-save steps all completed successfully in this run.
- Fix committed: `1ce8fb25a78511ddea954aa45ed08ecc86cb323e`, replacing the fragile regex with an exact, asserted source-block replacement against the pinned driver revision.
- Validation state: run #23 subsequently passed Build/Prepare, but failed in the kernel make command before RTL8812EU C compilation. Driver compile/MODPOST and IPK verification remain pending.

## Next actions

1. Verify whether GitHub Actions has registered a push-triggered run for commit `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707`. At 2026-12-02 20:10:52 Europe/Berlin it had not; do not assume a run exists.
2. If a run appears, retrieve the complete job log and verify the compatibility header, staged backports header order, merged `Module.symvers` import, first driver compile result, external link, and MODPOST.
3. If compilation/MODPOST pass, verify the exact kernel package ABI, MIPS machine, big-endian ELF, and Linux 5.10.176 vermagic.
4. Download the successful run's artifact and inspect the IPK archive/control metadata, embedded module, standalone `8812eu.ko`, and `build-info.txt`. Do not claim success before this inspection.
5. If no run appears for commit e098, record that trigger blocker and ask the repository owner to dispatch the existing workflow manually; the current connector has no workflow-dispatch action.
6. Record exact run IDs, tested commit SHAs, checks, and artifact inspection results in this file and `build-log.md`; keep `scheduled_tasks.md` aligned with the next review.

## Access and operating constraints

Use only permissions actually granted by GitHub. If workflow listing, dispatch, or log retrieval is unavailable, state that exact limitation. Do not claim background execution between conversations. Do not change router firmware, merge branches, or publish releases.


### Run 22 — exact-block matcher fix under test

- Run ID: `46887834401`
- Commit: `1ce8fb25a78511ddea954aa45ed08ecc86cb323e`
- Trigger: push to `ci/gl-ar300m-nand` after the package Makefile fix.
- Observed status at 2026-12-02 13:06 UTC: in progress; checkout and dependency installation passed; OpenWrt source preparation was still running. Later build and driver steps had not started at the time of inspection.
- The run log endpoint was not yet available while the job was running.
- No build success or package artifact is claimed. Continue by polling run 22 and inspecting the first driver compile/MODPOST result.


### Run 22 — exact-block matcher still used escaped text

- Run ID: `46887834401`
- Commit: `1ce8fb25a78511ddea954aa45ed08ecc86cb323e`
- Result: failed in `Build/Prepare` after the cache restore, host tools, toolchain, kernel compile and cache save all completed.
- Fatal error: `AssertionError: expected one exact cfg80211 compatibility block, found 0`.
- Root cause: the Python source contained doubled escapes (`\\t` and `\\n`), so the matcher searched for literal backslash sequences rather than actual tab/newline characters. This was the same class of mistake as the prior regex failure.
- Corrective commit: `58c16a04bf0494fe25d0ab3472396d9243da59ae`. The Makefile now passes single Python string escapes (`\t`, `\n`) so Python interprets the expected whitespace. The replacement retains a fallback branch and asserts exactly one source-block match.
- Next workflow: run #23, triggered by this commit. Its actual outcome must be checked before further changes.

### Run 23 — corrected Python whitespace escaping

- Run ID: `46901883297`
- Commit: `58c16a04bf0494fe25d0ab3472396d9243da59ae`
- Started: 2026-12-02 14:22:46 UTC (15:22:46 Europe/Berlin).
- Final result: failed in `Compile RTL8812EU module` after Build/Prepare, host tools, toolchain, kernel compile and cache save had passed.
- First fatal error: `make[3]: *** No rule to make target '\\'. Stop.` The three kernel make recipe continuation lines contained two literal backslashes, so the shell passed a backslash target.
- Fixed in commit `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`; run #24 was confirmed as the push-triggered validation run.


## Latest review — 2026-12-02

### Run 23 — Build/Compile recipe stopped before driver C compilation

- Run ID: `46901883297`; commit: `58c16a04bf0494fe25d0ab3472396d9243da59ae`.
- Result: failed. Checkout, dependency installation, matching OpenWrt source preparation, target configuration, cache restore, host tools/toolchain, kernel compilation, and cache save all passed. The cfg80211 source preparation no longer failed.
- First fatal error in the complete job log: `make[3]: *** No rule to make target '\\'. Stop.`
- Root cause: the three trailing line continuations in `Build/Compile` contained **two literal backslashes** each. The shell therefore passed a literal backslash as a make target instead of continuing the command. This is a package Makefile recipe defect, not an RTL8812EU compiler or cfg80211 error.
- Corrective commit: `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`, message `fix: correct kernel make recipe continuations`. Each continuation now has exactly one trailing backslash. The updated file was fetched again and the three lines were verified to contain one backslash each.

### Run 24 — corrected kernel make recipe under test

- Run ID: `46911384169`; commit: `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`.
- GitHub Actions confirmed a new push-triggered run for the corrective commit.
- Latest observed state: job `build` is in progress; checkout, dependency installation, and matching GL.iNet/OpenWrt source preparation have passed. Target configuration is in progress. Cache restore, host/toolchain build, kernel compile, RTL8812EU compile, ABI checks, and artifact upload are still pending.
- No successful driver compile, ABI verification, or IPK artifact is established.


### Run 24 — driver C compilation reached; cfg80211 API mismatch

- Run ID: `46911384169`; tested commit: `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`.
- Result: failed in `Compile RTL8812EU module`. All preceding workflow stages passed, including source preparation, target configuration, cache restore, host tools/toolchain, matching kernel compilation, and cache save.
- The corrected shell recipe worked: the build compiled many RTL8812EU objects, including `os_dep/linux/wifi_regd.o` attempt, before the compiler stopped.
- First fatal diagnostics in `os_dep/linux/wifi_regd.c`: implicit declarations for `wiphy_lock`, `regulatory_set_wiphy_regd_sync`, and `wiphy_unlock`.
- The injected `#if 1` compatibility block from commit `bfa16a0a6e7dd49b02540c6fbf5064bb083d3252` was therefore not valid for the actual OpenWrt 22.03 cfg80211 backports headers. Those three APIs are not declared in the build's headers.
- Historical run 17 (ID `46828979583`) did compile/link the driver object, but MODPOST rejected `regulatory_set_wiphy_regd_sync_rtnl` as undefined. Thus simply restoring the vendor's old branch would repeat a known MODPOST failure.
- No ABI checks ran and no IPK was uploaded. Run #24's complete job log and run 17's MODPOST log were both retrieved and inspected.
- **No source-code correction is committed from this evidence alone.** The next technically justified step is to inspect the exact cfg80211 backports headers, implementation, export list/`Module.symvers`, and the driver's registration/self-managed regulatory lifecycle in the matching OpenWrt build tree. Select an API that is both declared and exported and is valid at the call's lifecycle point. Do not paper over this with warning flags or a fabricated symbol.
- The official cfg80211 API documentation distinguishes `wiphy_apply_custom_regulatory()` (must be called before wiphy registration) from the synchronous self-managed regulatory update API. Do not substitute the former at this runtime update call without restructuring the driver lifecycle.


### Run 25 — backports Module.symvers path mismatch

- Run ID: `46924758630`; tested commit: `b67262892b418fbd7b424333d03db975f9dec758`; result: failed.
- Complete job log retrieved for job `143616205075` and inspected.
- Passed: checkout, dependencies, source preparation, target configuration, cache restore, host tools/toolchain, kernel compilation, cache save, and the OpenWrt mac80211/backports package build.
- The backports build ran MODPOST at `build_dir/target-mips_24kc_musl/linux-ath79_nand/backports-5.15.92-1/Module.symvers`, then OpenWrt's package post-processing moved the merged file to `build_dir/target-mips_24kc_musl/linux-ath79_nand/symvers/mac80211.symvers`.
- First fatal error at 2026-12-02 16:54:30 UTC: `test -s "$KERNEL_BUILD_DIR/backports-5.15.92-1/Module.symvers"` failed because the package recipe checked the pre-move path. Driver compile/MODPOST did not start. ABI checks and artifact upload were skipped; run #25 has no artifacts.
- Corrective commit: `aa8dece51a172288651c18980e1f753cbf1b609b`, changing the preflight, required-symbol grep, and `KBUILD_EXTRA_SYMBOLS` to `$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers`.

### Run 26 — merged symvers path valid; legacy cfg80211 symbol absent

- Run ID: 46931466590; job ID: 143641008636; tested commit: aa8dece51a172288651c18980e1f753cbf1b609b.
- Result: failed in Compile RTL8812EU module. Complete job log retrieved and inspected.
- Passed: setup, checkout, dependencies, source preparation, GL-AR300M NAND configuration, cache restore, host tools/MIPS toolchain, matching kernel compile, cache save, and mac80211/cfg80211 backports build.
- The existence check for $(KERNEL_BUILD_DIR)/symvers/mac80211.symvers passed. The first fatal command was the grep for regulatory_set_wiphy_regd_sync_rtnl; it returned 1 because that legacy symbol is not exported by the 5.15.92 backports module. Driver C compilation and MODPOST did not start. ABI checks and artifact upload were skipped.
- Run #24's compiler errors are explained by using the 5.15 API with the 5.10 base-kernel header: wiphy_lock and regulatory_set_wiphy_regd_sync were not declared there.
- Corrective commit: e685ef0b597c2e64f2e3a6073f157af3eefdab9e. It asserts the staged backports headers exist, pre-includes the backport autoconf/cfg80211 headers, changes the driver call to the exported 5.15 synchronous API with wiphy locking, and checks/imports regulatory_set_wiphy_regd_sync from the merged symbol table.

### Run 27 — symbol import passed; backports header integration failed

- Run ID: `46935389080`; job ID: `143655526083`; tested commit: `e685ef0b597c2e64f2e3a6073f157af3eefdab9e`.
- Trigger: confirmed `push` event on `ci/gl-ar300m-nand`; result: failed in step 10, `Compile RTL8812EU module`.
- Complete job log retrieved and inspected. Steps 1–9 passed, including host tools/toolchain, matching kernel compile, backports build, and cache save.
- The merged `symvers/mac80211.symvers` existence check passed. It exported `regulatory_set_wiphy_regd_sync` (`EXPORT_SYMBOL`), and the package passed the required-symbol grep and supplied the file through `KBUILD_EXTRA_SYMBOLS`.
- First fatal compiler error at 2026-12-02 18:23:31 UTC: `LINUX_VERSION_IS_LESS` was undefined in staged `mac80211/net/cfg80211.h`. Follow-on errors showed missing newer nl80211/rfkill declarations. The global staged mac80211 include path also selected its `sta_info.h` instead of the driver's own header.
- Driver compilation did not complete; MODPOST and all ABI/ELF/vermagic checks were skipped. Artifact list was empty. No IPK was uploaded or inspected.

### Commit e0982bdb — isolate cfg80211 backports header compatibility

- Commit: `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707`; parent: `7f886c8f940e33f189299fe47d6391ea208f6799`.
- Updated `package/rtl8812eu/Makefile`: creates a Linux 5.10 compatibility header for the version predicate and rfkill reason enum; pre-includes staged backports nl80211 UAPI, ieee80211, regulatory, and cfg80211 headers; removes broad mac80211/backport include search paths that shadowed the vendor driver headers.
- The synchronous regulatory API, wiphy locking, merged symvers preflight, and `KBUILD_EXTRA_SYMBOLS` import remain in place.
- Branch history confirms commit e098 is present at `ci/gl-ar300m-nand`.
- As of 2026-12-02 20:10:52 Europe/Berlin, no Actions run or check run existed for e098; the latest run list still ended at #27. Push-trigger verification is pending, not passed.
- Next: verify a run for e098; if none appears, request a manual workflow dispatch from the repository owner. Then inspect complete logs and continue compile/MODPOST and final artifact verification.


## Review update — 2026-12-02 20:59 Europe/Berlin

- GitHub has now confirmed the push-triggered workflow for commit `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707`: run **#28**, ID `46949041116`, job `143705019471`. This supersedes the earlier note that no run was registered; that note was accurate at its earlier observation time.
- Run #28 is still in progress. Verified completed steps 1–8: runner setup, checkout, dependencies, matching GL source preparation, target configuration, cache restore, host tools/MIPS toolchain, and matching kernel compilation. Step 9 (cache save) was still in progress on the latest poll. Driver compile, MODPOST, ABI/ELF/vermagic checks and artifact upload have not started.
- Live job-log retrieval is not yet available while the job runs. No new compiler failure or success can be reported. No Makefile change is justified before the run reaches the module step.
- Current package Makefile matches commit e098: it checks/uses `symvers/mac80211.symvers`, expects exported `regulatory_set_wiphy_regd_sync`, adds a narrow 5.10 compatibility header, pre-includes staged 5.15 backports headers, and no longer adds broad mac80211 include search paths. Run #27 had verified the symbol-table path/export/import but failed in the first C compilation before this header-isolation correction.
- Run #27 (ID `46935389080`, job `143655526083`) is conclusively failed; its artifact list was empty. No successful module or IPK is verified.
- Next: poll run #28; when complete retrieve the entire job log, identify the first fatal diagnostic, inspect MODPOST, and only then decide whether a minimal fix is warranted. If it passes, verify kernel ABI, MIPS machine, big-endian ELF and vermagic, download the run artifact and inspect the IPK archive/control metadata and embedded module.


## Latest review — 2026-12-03 01:45 Europe/Berlin

### Run #28 — compatibility-header guard was missing

- Run ID: `46949041116`; job ID: `143705019471`; tested commit: `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707`; result: **failure**.
- The complete 30.1 MB job log was retrieved. Steps 1–9 passed, including the matching OpenWrt 22.03.4 source, MIPS 24kc toolchain, Linux 5.10.176 kernel, cache save, and cfg80211 backports symbol-table preflight/import. The merged `mac80211.symvers` exported `regulatory_set_wiphy_regd_sync` and the package's required-symbol check passed.
- Driver compilation began, then failed on the first translation unit with repeated declarations of `enum rfkill_hard_block_reasons`, `RFKILL_HARD_BLOCK_SIGNAL`, and `RFKILL_HARD_BLOCK_NOT_OWNER` originating from the generated `cfg80211-backport-compat.h`. The generated compatibility header had no include guard, so repeated forced inclusion caused its declarations to be processed more than once.
- This is a new, distinct failure from run #27: run #28 got past the earlier undefined `LINUX_VERSION_IS_LESS` and staged-header/include-path errors far enough to reach the next compile-time defect.
- No driver module/MODPOST completion, ABI/ELF/vermagic checks, or artifact upload occurred. Run #28 has no artifacts.

### Corrective commit — include guard

- Commit: `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee` (`fix: guard generated cfg80211 compatibility header`).
- The Makefile now wraps the generated compatibility header in `RTL8812EU_CFG80211_BACKPORT_COMPAT_H` and checks for the guard during preparation. This is the smallest correction supported by the duplicate-declaration diagnostics.
- Push-triggered Actions run for this commit is **not yet confirmed** at the time of this update. Re-check the branch's latest runs before assuming the workflow started.

### Current verified status

- OpenWrt toolchain/kernel preparation: passed in run #28.
- cfg80211 merged symvers import and required symbol: passed in run #28.
- RTL8812EU C compilation: still failing; include-guard fix committed but not yet validated.
- MODPOST, kernel ABI, MIPS big-endian ELF, vermagic, IPK upload/download/inspection: pending.
- No successful build and no verified IPK exist.

The recurring ChatGPT follow-up has been configured for daily review at an approximate 08:00 Europe/Berlin target. The scheduler does not support a 45-minute recurring cadence; this limitation is recorded in `scheduled_tasks.md`.


## Run #29 — include-guard correction under test (2026-12-03 01:46 Europe/Berlin)

- GitHub confirmed push-triggered run #29: ID `47006014950`, commit `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee`; [Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47006014950).
- Job `build`, ID `143911223731`, is `in_progress`. At inspection, steps 1–2 passed; step 3 (dependency installation) was in progress; source preparation, cached toolchain/kernel work, driver compilation, verification, and artifact upload had not yet run.
- The include-guard correction is therefore confirmed to have triggered Actions, but it has not yet been validated by compilation. No successful build or IPK is claimed.
- Next: inspect run #29's complete log after completion; verify whether the duplicate enum error is resolved, then continue from the first actual compiler/MODPOST/ABI/artifact result.


## Latest review — 2026-12-03 02:36 Europe/Berlin

### Run #29 — include guard fixed; build reached deeper driver compilation

- Run ID: `47006014950`; job ID: `143911223731`; tested commit: `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee`; result: **failure**.
- Retrieved and inspected the complete 17.3 MB job log. Steps 1–9 passed, including OpenWrt source preparation, MIPS 24kc toolchain, Linux 5.10.176 kernel, and the backports symvers preflight/import. The include-guard fix worked: the prior duplicate `rfkill_hard_block_reasons` declaration did not recur.
- The driver compiled many objects, reaching `os_dep/linux/ioctl_cfg80211.c`. First fatal error: `cfg80211_ch_switch_started_notify(adapter->pnetdev, &chdef, 0)` has too few arguments for the staged OpenWrt cfg80211 5.15 backports declaration, which takes a fourth `bool quiet` argument. The external module sees the 5.15 header while the vendor driver's version conditional selects its 5.10 three-argument branch.
- Corrective Makefile commit: `dd0820f1e457c59e5348d20426a0cbd8a5339e89`. Build/Prepare now makes an exact, occurrence-count-checked replacement of that one legacy call with the 5.11+ API form and `quiet=false`, and verifies the replacement. No unrelated source changes.
- GitHub confirmed push-triggered run #30: ID `47013072552`, commit `dd0820f1e457c59e5348d20426a0cbd8a5339e89`; [Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47013072552). At review time it was `in_progress`; its build result is not yet known.
- Run #29 artifacts: none. Driver compilation did not complete; MODPOST, kernel ABI, MIPS big-endian ELF, vermagic, package dependency verification, and IPK inspection remain pending.
- No successful build or verified IPK is claimed.


## Run #30 — driver compile/MODPOST passed; IPK verification script failed

- Run ID: `47013072552`; job ID: `143935599840`; tested commit: `dd0820f1e457c59e5348d20426a0cbd8a5339e89`; result: failed in verification step 11, after module build step 10 succeeded.
- Complete job log retrieved (17,351,540 characters). All compile stages completed. RTL8812EU objects linked into `8812eu.o`; kernel MODPOST ran; `8812eu.mod.o` compiled; final `8812eu.ko` linked successfully. OpenWrt's package builder created `kmod-rtl8812eu_5.10.176+5.15.0.1-1_mips_24kc.ipk` in the runner workspace.
- First fatal error: verification called `ar p "$IPK" control.tar.gz`; GNU ar rejected the IPK as “file format not recognized”. This is a verification-script format assumption, not a driver build failure. OpenWrt 22.03 `scripts/ipkg-build` creates IPKs as gzip-compressed tar archives containing `./debian-binary`, `./data.tar.gz`, and `./control.tar.gz` (format 2.0), not ar archives.
- Minimal workflow correction committed: `1ab4d4fdd4994d00868a6b76272c89abcca55ae0`. It validates `debian-binary` via `tar -xzOf` and extracts the inner control archive using `tar -xzOf "$IPK" ./control.tar.gz | tar -xzOf - ./control`.
- Push-triggered Actions run for `1ab4d4fdd4994d00868a6b76272c89abcca55ae0` was not yet returned by GitHub's commit-run query at review time. Trigger confirmation remains pending; do not assume it exists.
- Run #30 produced the IPK in the runner workspace but uploaded no artifact because verification stopped first. ABI dependency, MIPS ELF endianness, vermagic, and full package content have not yet been verified. No installable artifact is available for download yet.


## Follow-up review — 2026-12-03 09:42 Europe/Berlin

Run #32 remains in progress. GitHub reports job `144121529443` on commit `abb8ca7532e86f9ffd6216d56f1143039c423ae`; steps 1–4 (job setup, checkout, dependency installation, and matching OpenWrt source preparation) passed. Step 5 (target configuration) is running; subsequent cache, toolchain, kernel, driver, ABI/ELF/vermagic, and artifact steps are pending. The job log endpoint is not yet available while the job runs. No new failure is established and no new code change is justified at this point.

The package recipe at `package/rtl8812eu/Makefile` was reviewed. It retains the narrowly scoped cfg80211 compatibility preparation, backports symvers import, MIPS big-endian build flags, and kernel module package metadata. The current failure being addressed is in the workflow's expected ABI constant, not the package Makefile; no Makefile change is warranted without new build evidence.

A one-time review is scheduled for 2026-12-03 10:21:58 Europe/Berlin (automation `6b10bbbf652c81919a358780efa146e4`). The automation is enabled and will re-check the full run logs and artifact if available.


## Run #32 — ABI verifier whitespace mismatch (2026-12-03 10:21 Europe/Berlin)

- Run ID: `47068483502`; job ID: `144121529443`; commit: `abb8ca7532e86f9ffd6216d56f1143039c423ae6`; [Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47068483502).
- Complete job log retrieved and inspected (17,349,912 characters). OpenWrt preparation, host tools, MIPS toolchain, kernel compile, RTL8812EU object compilation, external link, MODPOST, `8812eu.ko` link, and IPK creation all passed.
- First genuine failure: the package ABI verifier used `grep -Fq "kernel (= $EXPECTED_KERNEL_PACKAGE_VERSION)"`, which incorrectly required a space after the equals sign. Actual OpenWrt control metadata is `Depends: kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158), ...`. The ABI value itself exactly matches the expected value; this is a verifier formatting bug, not an ABI mismatch.
- Minimal patch plan: keep strict exact-version matching, but accept zero or more whitespace characters after `=` using an anchored token regex. No package Makefile changes are justified. After this check, continue with MIPS big-endian ELF, 5.10.176 vermagic, artifact upload, and actual artifact inspection.
- Run #32 uploaded no artifacts because the verifier exited before ELF checks. Compilation and MODPOST are now verified; end-to-end package validation is not.


## Run #33 — whitespace-tolerant ABI verifier under test (2026-12-03 10:22 Europe/Berlin)

- GitHub confirmed push-triggered run #33: ID `47075451090`, job `144145376063`, workflow-fix commit `2ccceb23071234f85dd10d5db3074e566d1176a2`; [Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47075451090).
- The verifier now uses an extended regular expression accepting optional whitespace after `=` while still matching the complete expected kernel ABI token.
- At review time, setup, checkout, and dependency installation passed; OpenWrt source preparation was in progress. Target configuration, cache/toolchain/kernel, driver build, verification, and upload were pending. No new log/failure is available yet.
- Do not infer the verifier fix has passed until run #33 reaches and completes step 11. If it passes, inspect MIPS ELF endianness and vermagic, then download and inspect the uploaded IPK.


## Verification review — 2026-12-03 14:27 Europe/Berlin

- Latest completed workflow remains run #33: ID `47075451090`, job `144145376063`, tested driver commit `2ccceb23071234f85dd10d5db3074e566d1176a2`; GitHub reports success for every job step, including module compilation, MODPOST, final link, ABI/ELF/vermagic checks, and artifact upload.
- The complete job log (17,353,563 characters) was retrieved again. The corrected ABI verifier accepted the actual dependency token `kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158)`; ELF output confirms ELF32, MIPS R3000, big-endian; vermagic is `5.10.176 mod_unload MIPS32_R2 32BIT`.
- The earlier first genuine failure remains run #32's verifier-only whitespace mismatch, not a C compilation defect. Run #33 resolves it without changing the package recipe.
- The package Makefile was compared with this development record and `docs/build-log.md`: its staged cfg80211 compatibility shim, guarded declarations, single-call API adaptation, wiphy lock around the synchronous regulatory API, merged symvers import, and target build flags are the exact changes exercised by the successful build. No further Makefile modification is warranted.
- Artifact `rtl8812eu-gl-ar300m-nand` (ID `15705782391`) uploaded successfully; digest `sha256:a08f83767144de496fb805f7be3c8915c65a8cfba855d49776c39a1730258fe4`. Package/IPK inspection recorded in the build log passed. The router's physical installation and wireless operation are still outside CI and remain unverified.
- Later branch commits are documentation/status changes; no workflow run is returned for them yet. The known-good tested driver commit is unchanged. No speculative code patch was made.
- Next: check the workflow triggered by the documentation commit, then prioritize a controlled on-device test with the exact OpenWrt 22.03.4 / kernel 5.10.176 / mips_24kc package match. Never treat a successful cross-build as proof of hardware operation.


## Latest re-check — 2026-12-03 20:42 Europe/Berlin

GitHub's latest attempt for workflow run #33 was rechecked: run ID `47075451090`, attempt 2, job ID `144325635967`, tested commit `2ccceb23071234f85dd10d5db3074e566d1176a2`. The job completed successfully; all 12 substantive steps passed, including RTL8812EU compilation, module link/MODPOST, exact kernel ABI, ELF and vermagic checks, and artifact upload. The complete 17,355,370-character job log was retrieved. No new build failure exists.

The first genuine failure remains the earlier run #32 ABI-verifier whitespace mismatch. The current attempt accepted the exact dependency `kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158)`. The resulting module is ELF32 MIPS R3000 big-endian with vermagic `5.10.176 mod_unload MIPS32_R2 32BIT`.

Artifact attempt 2, `rtl8812eu-gl-ar300m-nand`, ID `15739385744`, was downloaded and inspected. ZIP SHA-256 matches GitHub's uploaded digest `a343525eb4c420f37a1e907f2f71d1d805cbcd0ad70610ec709e9d9c7bf039ac`. It contains the IPK, standalone `8812eu.ko`, and `build-info.txt`. The IPK control metadata confirms architecture `mips_24kc` and dependencies on the exact kernel ABI, `kmod-cfg80211`, and `kmod-usb-core`; its embedded module is ELF32/MIPS/big-endian, name `8812eu`, dependencies `usbcore,cfg80211`, and the expected 5.10.176 vermagic. IPK SHA-256: `91fedd55a867910c15826a49b9c6ecea554c2b1156a7e304f32e2916e59fcedb`.

The package Makefile was compared with this result and the build/scheduling records. It is the same recipe that passed compile, MODPOST and CI package checks; no code or Makefile change was justified by that CI run. **This was CI-environment verification only, not verification for the running router.** The later router ABI comparison established that the generated IPK uses `dfa124...` while the device requires `bcd394...`; it must not be installed. The current target assessment at the beginning of this document supersedes this historical conclusion.


## Router ABI correction and firmware archive analysis — 2026-12-03

The running router's package metadata supersedes the earlier CI target assumption. The router reports kernel package `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`; the run #33 package declares `5.10.176-1-dfa12458efebcf50327079c65701d158`. Architecture matches, ABI does not. The IPK is not to be installed.

The user-provided 4.3.31 firmware archive was inspected. Its kernel image confirms Linux 5.10.176 and the same OpenWrt revision/compiler/build timestamp reported by the router. The archive's SquashFS root was identified, but its package ABI hash was not extracted from the archive. Do not imply that the archive inspection independently proved the ABI.

The external `jcleng/gl-ar300m-ext-nand` project builds ImmortalWrt 25.12.2 and is not a matching GL.iNet 4.3.31 build tree. The public GL.iNet `ath79-1907` SDK is also not a match. Further work must locate/reproduce the precise GL.iNet firmware build environment or obtain a matching SDK/build output.

## Kernel ABI reproduction investigation — 2026-12-03

The OpenWrt 22.03.4 source at the pinned revision explains how the kernel package ABI is generated. In `include/kernel-defaults.mk`, `Kernel/Configure/Default` builds `$(LINUX_DIR)/.config.set` and writes `.vermagic` as an MD5 of the sorted kernel config entries enabled as `=y` or `=m`. In `include/kernel.mk`, kernel-module package dependencies use `$(LINUX_VERSION)-$(LINUX_RELEASE)-$(LINUX_VERMAGIC)`. Therefore matching Linux version, source commit, target, and toolchain does not guarantee matching package ABI: the effective kernel configuration must also match.

The current CI workflow generates configuration using only `target_ath79_gl-ar300m-nand` plus a minimal `ar300m-kernel-only` profile. It does not merge the builder's standard `profiles/glinet_ar300m.yml`. That standard profile contains a substantial package selection list and kernel/package diffconfig overrides, and references a GL.iNet GitLab feed. The workflow intentionally avoids that profile/feed because the private feed is not accessible to public CI. The omitted profile's package/config selections are a plausible source of the different `.vermagic`, but this has not yet been proven to be the only cause.

The target profile `profiles/target_ath79_gl-ar300m-nand.yml` itself selects the correct board/subtarget and lists GL feeds. The separate `glinet_ar300m.yml` profile is where the extra device package set and diffconfig are defined. Both files were inspected at GL infrastructure-builder revision `54419b12e8cc08116ab8c3138e93de00ccd2afe9`.

**Next evidence needed:** obtain the actual device's installed `kmod-*` package list and determine whether `/proc/config.gz` exposes the running kernel configuration. Use those facts to reconstruct the GL firmware kernel config, then have CI print and compare the computed `.vermagic` before compiling the external module. The expected value must remain the router's `bcd3946ab03a646ea54610bdb622252d`; do not change it back to the CI-generated `dfa124...` or relabel an incompatible module package.

No build workflow or driver source was changed as part of this investigation. The run #33 artifact remains unsuitable for installation.


## Router evidence received — 2026-12-03

The user ran the requested checks on the actual GL-AR300M NAND router.

- `/proc/config.gz` is unavailable/read-protected or not present (`[ -r /proc/config.gz ]` returned false). The kernel's enabled configuration therefore cannot be hashed directly from this interface.
- `opkg list-installed | grep '^kmod-' | sort` returned the installed kernel-module package set. It confirms the GL firmware includes a broad module selection: ath9k/mac80211/cfg80211; USB core, EHCI/OHCI/UHCI/USB2, storage, serial and network adapters; ext4/exFAT/VFAT; crypto; netfilter/nftables; PPP; WireGuard; GL-specific `kmod-gl-sdk4-hw-info` and `kmod-gl-sdk4-tertf`; and other networking/system modules. The complete raw output is in the 2026-12-03 project conversation.
- Most standard modules use package release `5.10.176-1`; wireless backports use `5.10.176+5.15.92-1-1`; GL-specific packages have their own release strings. This list is useful evidence of the firmware package selection, but installed packages do not uniquely identify every enabled kernel config symbol or prove the precise `.config.set` used to calculate the ABI.
- The terminal paste visually joins `kmod-slhc` with `kmod-tun` and `kmod-usb2` with `kmod-wifidog-ng` on two lines; treat those as likely missing line breaks in the pasted output, not as package-name evidence.

**Conclusion:** the new evidence confirms `/proc/config.gz` cannot be used for direct ABI reproduction and supplies the actual installed kmod inventory. It does not establish that the omitted `glinet_ar300m.yml` profile alone caused the hash mismatch. Do not modify the kernel profile based only on package-name inference. Next, inspect the firmware root filesystem/package metadata and GL profile/diffconfig, and look for another device-side source of the original kernel config. Keep the early CI ABI check pinned to `bcd3946ab03a646ea54610bdb622252d`; no force-install or ABI relabeling.

## Router kernel-config search result — 2026-12-03

The user checked the usual configuration locations on the GL-AR300M NAND running GL.iNet firmware 4.3.31 / OpenWrt 22.03.4 / Linux 5.10.176. No readable file was found at `/boot/config-$(uname -r)`, `/boot/config`, `/etc/kernel.config`, `/lib/modules/$(uname -r)/build/.config`, `/lib/modules/$(uname -r)/.config`, or `/proc/config.gz`. A recursive search under `/boot`, `/etc`, `/lib/modules/$(uname -r)`, and `/rom/etc` also found no `.config`, `.config.set`, `config.gz`, `config-*`, or `kernel.config` files.

The router's `opkg status kernel` output reconfirmed:
`Version: 5.10.176-1-bcd3946ab03a646ea54610bdb622252d`
with architecture `mips_24kc`. This remains the authoritative required ABI. No kernel configuration has yet been recovered; the package inventory alone cannot reproduce the hash.

Next: inspect/extract the supplied firmware SquashFS root for package and build metadata, and compare the installed kmod inventory with the GL infrastructure builder's `glinet_ar300m.yml` profile/diffconfig. Seek an exact kernel `.config` or `.config.set` from the matching GL firmware build. Do not infer the ABI from package names, alter the ABI label, force-install, or modify router firmware. Continue only on `ci/gl-ar300m-nand`.

## GL profile comparison and ABI fail-fast — 2026-12-03

Inspection of the pinned public builder `FUjr/gl-infra-builder` at `54419b12e8cc08116ab8c3138e93de00ccd2afe9` confirms that the current CI workflow does not apply `profiles/glinet_ar300m.yml`: it runs only `target_ath79_gl-ar300m-nand` plus an empty `ar300m-kernel-only` profile. The full product profile selects additional packages, including the USB host/storage modules, filesystem modules, `kmod-inet-diag`, `iptables-mod-tproxy`, `iptables-mod-filter`, and GL-specific kernel modules, and supplies a substantial diffconfig. Those selections can alter the effective kernel `.config.set` and therefore its vermagic/ABI hash. This is a credible explanation for the current ABI mismatch, but is not yet proven to be the only cause.

The target profile itself sets `ath79/nand` and the board `glinet_gl-ar300m-nand`. The builder's `configs/config-22.03.4.yml` is normally pinned to OpenWrt revision `94adc23fa693d1b129ce1718573dfb12594f20f8`; the project workflow overrides it with the router-lineage revision `38ccc4768719c4a5f67e04383a299e17b6b825cb`, which is intentional. The builder also has a `profiles/v4.3.2.yml` file with feed revision pins, but these are not evidence of the exact feeds used for firmware 4.3.31. Do not silently substitute those pins or add the private GL SDK feed to public CI.

**Safety correction committed:** the workflow previously expected the CI builder's own ABI `dfa124...`, which could allow a known-incompatible package to pass the workflow's package metadata check. Commit `87030f566eb8a169d0cc0d880a9c10428e938ef3` changes the expected package ABI to the router's authoritative `bcd3946ab03a646ea54610bdb622252d` and adds a fail-fast check immediately after kernel compilation. It reads the generated Linux `.vermagic` file and requires its hash to equal the ABI suffix before compiling the external driver or uploading an artifact. This is a guard, not a claim that the current minimal profile now matches. A workflow run must confirm the actual generated value.

Next: reconstruct the product kernel config from the firmware's installed package inventory and the matching GL product profile, while accounting for the inaccessible private feed and the fact that the public v4.3.2 feed pins are not verified for firmware 4.3.31. Compare the generated `.vermagic` against `bcd3946ab03a646ea54610bdb622252d`. Do not install or publish any artifact unless that exact match and the existing ELF/vermagic/package checks pass. Continue only on `ci/gl-ar300m-nand`.

### ABI guard workflow validation — 2026-12-03

- Commit `87030f566eb8a169d0cc0d880a9c10428e938ef3` changed the workflow's expected kernel package ABI from the CI-only `dfa124...` to the router's required `bcd3946ab03a646ea54610bdb622252d`, and added a pre-driver-build comparison against the generated kernel `.vermagic`.
- Push-triggered Actions run ID `47198283366`, job `144582447848`, was confirmed. At latest inspection, source preparation passed and GL-AR300M configuration was in progress; the kernel ABI check had not run.
- Review caught an escaping defect in the newly added newline-trimming command: the first version emitted a double-escaped character set. Corrected in commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6` to use the shell expression `tr -d '\\r\\n'`. The corrected workflow file was fetched and the exact line verified.
- Run `47198283366` is based on the earlier `87030f...` workflow revision and therefore does not include the newline-trimming correction. It must not be used to claim a successful ABI check. A new push-triggered run for `e7b6b4...` has not yet been confirmed.
- The guard is intentionally strict: the current minimal profile must stop before driver compilation unless its generated `.vermagic` equals the router's `bcd394...`. No driver package artifact from the current workflow is considered device-compatible until this exact comparison and the downstream package/ELF/vermagic checks pass.


## GL profile feed distinction — 2026-12-03

A closer read of the pinned builder's two profile files clarifies the feed split. The target profile target_ath79_gl-ar300m-nand.yml itself declares the public gl-inet/gl-feeds branches common and 22.03.2. The separate function/product profile glinet_ar300m.yml adds the private gl.sdk4.0/gl.router/gl-sdk4-collect.git feed, a large product package selection, and product diffconfig. Therefore the current workflow's comment that the stock function profile adds the inaccessible private feed is accurate, but it should not be read as meaning the build has no GL feed at all: the target profile's public GL feeds are already part of source preparation.

This distinction does not resolve the ABI mismatch. The current workflow still deliberately omits the function/product profile and its package/diffconfig selection. The router's installed package inventory can guide reconstruction, but package presence alone does not prove the exact kernel config. Keep the .vermagic equality gate against bcd3946ab03a646ea54610bdb622252d; do not add the private feed or apply the full product profile blindly.


## ABI gate result and next-step plan — 2026-12-03 22:59 Europe/Berlin

- Inspected both latest recorded push-triggered runs: 47198459110 (job 144583075366) and 47198283366 (job 144582447848). Both completed with failure at workflow step 8, “Compile the matching OpenWrt kernel”; steps 1–7 succeeded. The driver compile, package verification and artifact upload were correctly skipped by the fail-fast gate.
- Read the complete available job logs (14,045,314 characters each). Neither log contains an earlier genuine compiler/build failure. The OpenWrt kernel itself completed its compile/link work; the first and only fatal condition is the explicit ABI comparison: generated `.vermagic` = `dfa12458efebcf50327079c65701d158`, while the router requires `bcd3946ab03a646ea54610bdb622252d` (kernel package `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`).
- The newline trimming command works in the corrected run; this is not a shell escaping defect. The same mismatch in both runs confirms the current minimal profile deterministically generates the wrong kernel configuration ABI.
- Compared `package/rtl8812eu/Makefile` with this workflow and the prior development/build records. The package recipe's byte-order adaptation, cfg80211 backports compatibility, symbol import and API adaptations concern driver compilation, which has not been reached in these runs. No evidence supports changing the package Makefile to address this kernel ABI failure.

### Structured plan

1. Preserve the hard ABI gate and do not compile/upload or install a package against the wrong ABI.
2. Obtain authoritative configuration provenance for GL.iNet firmware 4.3.31: the exact kernel `.config` / `.config.set`, matching build manifest/diffconfig, or an exact SDK/build output. The installed kmod inventory and public builder profile are constraints, not a reproducible config.
3. Reproduce the kernel configuration in CI and print a sorted enabled-symbol diff against the closest available GL product profile; iterate only from authoritative evidence until the computed `.vermagic` is exactly `bcd3946ab03a646ea54610bdb622252d`.
4. Only after the ABI gate passes, run the external driver compile/MODPOST and validate the IPK dependency, MIPS 24kc architecture, big-endian ELF, module vermagic and artifact contents.

### Current decision

No code/configuration patch is justified yet: changing package metadata, weakening the gate, or blindly enabling the public `glinet_ar300m.yml` profile would risk producing another incompatible package and the latter also introduces an inaccessible private feed. The exact matching GL firmware kernel configuration/build metadata is the outstanding technical input. The two failed runs produced no driver IPK artifact. Continue only on `ci/gl-ar300m-nand`.


## Latest CI review — 2026-12-03 23:40 Europe/Berlin

- Latest push-triggered workflow run: #35, run ID `47198459110`, job ID `144583075366`, tested commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6`; final state: **failure**.
- Retrieved the complete available job log (14,045,314 characters; 54,680 lines) and the job step summary. Steps 1–7 passed: setup, checkout, dependency installation, source preparation, GL-AR300M NAND configuration, cache restore, and host tools/MIPS toolchain. Step 8, kernel compile plus the deliberate ABI gate, failed. Cache save, RTL8812EU compilation, module verification, and artifact upload were skipped.
- First genuine fatal condition: the kernel build completed, then the explicit ABI gate read `.vermagic` as `dfa12458efebcf50327079c65701d158`; required router ABI is `bcd3946ab03a646ea54610bdb622252d`. The corrected `tr -d '\\r\\n'` command works. No earlier compiler or build failure was found.
- Recompared `package/rtl8812eu/Makefile`: its byte-order, cfg80211 compatibility, backports symvers import, and external module recipe are downstream of this gate. They were not executed. No evidence supports changing this Makefile for the present failure.
- Compared this result with the prior entries in `docs/development.md` and `docs/scheduled_tasks.md`: it reproduces the same minimal-profile ABI mismatch recorded for runs #34 and #35. The current workflow still intentionally omits the private GL product/function profile; guessing config changes or weakening the ABI guard could create an unusable IPK.

### Development plan

1. Keep the hard `bcd394...` ABI gate; do not build, label, upload, or install a package against `dfa124...`.
2. Recover authoritative GL.iNet 4.3.31 kernel configuration provenance: exact `.config`/`.config.set`, build manifest/diffconfig, or matching SDK output.
3. Reproduce that configuration using accessible sources and verify generated `.vermagic` equals `bcd3946ab03a646ea54610bdb622252d` before proceeding.
4. Only then validate the package Makefile's driver compile/MODPOST path, package dependency, MIPS big-endian ELF, vermagic, and downloaded IPK contents.

### Decision and blocker

No source/config patch or new build was started in this review: the only justified action is to preserve the safety gate. The missing exact GL.iNet 4.3.31 kernel configuration/build metadata remains the blocker. Run #35 produced no driver object or IPK artifact. Continue only on `ci/gl-ar300m-nand`.


## Latest scheduled review — 2026-12-04 03:15 Europe/Berlin

- Latest branch runs are #36 (47198283366, commit 87030f566eb8a169d0cc0d880a9c10428e938ef3) and #37 (47198459110, commit e7b6b4b227aaf8be7980a00258a8d17cddd836c6). Both are completed failures. Complete available job logs and job step summaries were retrieved for both.
- Both runs pass setup, checkout, dependency installation, source preparation, target configuration, cache restore, host tools and MIPS toolchain. Kernel compilation itself completes. The first fatal condition remains the explicit ABI safety gate: generated .vermagic is dfa12458efebcf50327079c65701d158; required router ABI is bcd3946ab03a646ea54610bdb622252d. The corrected run #37 uses proper CR/LF trimming; no earlier genuine compiler error appears.
- Driver compile, external module MODPOST, package verification and artifact upload are skipped. Neither run produced a candidate IPK.
- The package Makefile's driver compatibility edits are downstream of the failed ABI gate; no package Makefile change is justified. The exact GL.iNet 4.3.31 kernel configuration/build provenance remains unavailable. Do not guess profile options, relax the ABI check, or label the dfa124... build as compatible.

### Plan

1. Keep the strict router ABI gate.
2. Obtain the exact firmware 4.3.31 kernel .config/.config.set, build manifest, or matching SDK output.
3. Reproduce the effective kernel config and require computed .vermagic = bcd3946ab03a646ea54610bdb622252d.
4. Only then resume driver compilation, MODPOST, package metadata/ELF/vermagic checks and artifact inspection.

No source or workflow fix is justified by these logs. A docs-only record is being committed; the workflow push filter excludes docs/**, so this commit will not trigger a build. The available GitHub connector does not expose a workflow-dispatch action; manual dispatch remains unavailable here.


## CI follow-up — 2026-12-04 03:30 Europe/Berlin

- Reviewed the two newest push-triggered runs on `ci/gl-ar300m-nand`: run #34 (`47198283366`, commit `87030f566eb8a169d0cc0d880a9c10428e938ef3`, job `144582447848`) and run #35 (`47198459110`, commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6`, job `144583075366`). Both are completed failures.
- Retrieved the complete available logs and job summaries for both jobs. Setup, checkout, dependency installation, OpenWrt source preparation, GL-AR300M NAND configuration, cache restore, host tools and MIPS toolchain all passed. The Linux 5.10.176 kernel compile/link also completed.
- First genuine fatal condition in both jobs is the intentional post-kernel ABI guard: generated `.vermagic` is `dfa12458efebcf50327079c65701d158`; the router requires `bcd3946ab03a646ea54610bdb622252d`. Run #35 confirms the corrected newline-trimming command works. There is no earlier compiler error in either available log.
- Cache save, RTL8812EU module compilation, MODPOST, package checks and artifact upload were skipped. Neither run produced a driver IPK.
- Compared `package/rtl8812eu/Makefile` with `docs/development.md`, `docs/build-log.md` and `docs/scheduled_tasks.md`. The Makefile's driver-specific compatibility and compile steps occur after the ABI gate and were not reached. No source change in that Makefile is justified by these logs.

### Development plan and decision

1. Preserve the hard router ABI gate; never relabel or publish a `dfa124...` package as compatible with the router's `bcd394...` ABI.
2. Recover authoritative GL.iNet 4.3.31 kernel configuration provenance: exact `.config` / `.config.set`, a matching build manifest/diffconfig, or output from the exact SDK/build environment.
3. Reproduce the kernel configuration and require generated `.vermagic` to equal `bcd3946ab03a646ea54610bdb622252d` before driver compilation.
4. After the gate passes, validate driver compile/MODPOST, IPK dependency, MIPS big-endian ELF, module vermagic and downloaded artifact contents.

No speculative code/configuration patch or redundant build was made. The exact GL.iNet kernel configuration/build provenance remains the blocker. The workflow is path-filtered; a documentation-only commit does not trigger it, and the available GitHub connector exposes no workflow-dispatch action. No claim is made that a new build has started.

- Next review: **2026-12-04 04:10 Europe/Berlin**, one-time. Recheck new Actions activity and search for authoritative GL.iNet 4.3.31 kernel configuration/build metadata; inspect driver compilation only if the ABI gate passes.


## CI follow-up — 2026-12-04 03:36 Europe/Berlin

- Re-inspected the latest known branch workflow run, #35 (run ID `47198459110`, commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6`, job `144583075366`). GitHub reports the job completed with failure. Retrieved the complete 14,045,314-character job log and all available job-step summaries.
- Steps 1–7 passed: runner setup, checkout, dependency installation, OpenWrt source preparation, GL-AR300M NAND configuration, cache restore, and host tools/MIPS toolchain. The Linux 5.10.176 kernel build and link work completed.
- First progress-blocking fatal condition remains the deliberate ABI gate: generated `.vermagic` is `dfa12458efebcf50327079c65701d158`; router-required ABI is `bcd3946ab03a646ea54610bdb622252d`. The log confirms the CR/LF trimming command works. Exit 1 occurs immediately after the mismatch diagnostic.
- The log also contains earlier configure/autoconf and Kconfig diagnostics during host/tool preparation; these did not stop the job because the corresponding build steps continued and were reported successful. They are not the terminal blocker for this run. The job summary and final log identify step 8's ABI guard as the failure.
- Steps 9–12 were skipped: cache save, RTL8812EU compilation, module ABI/ELF/vermagic verification, and artifact upload. No driver object or IPK was produced.
- Recompared `package/rtl8812eu/Makefile` and the three development records. The package recipe is only entered after the kernel ABI gate; its cfg80211, symvers and module compilation edits were not exercised. No package Makefile patch is justified by this failure.

### Development plan

1. Preserve the strict router ABI gate; do not build, label, install, or publish a `dfa124...` package as compatible with the router.
2. Obtain authoritative GL.iNet firmware 4.3.31 kernel configuration provenance: exact `.config` / `.config.set`, matching build manifest/diffconfig, or the exact SDK/build output.
3. Reproduce the effective kernel config and require generated `.vermagic` to equal `bcd3946ab03a646ea54610bdb622252d`.
4. Only after that gate passes, resume driver compilation/MODPOST and validate the IPK dependency, MIPS 24kc big-endian ELF, module vermagic, and downloaded artifact contents.

### Decision and trigger status

No code/configuration fix is justified by the current evidence. The exact matching firmware build configuration remains the blocker. This review does not start a new Actions run. A documentation-only commit is excluded by the workflow's path filters, and the available GitHub connector does not expose a workflow-dispatch operation. No successful build or compatible artifact is claimed.


## ABI provenance review — 2026-12-04 03:40 Europe/Berlin

- Latest available Actions evidence remains run ID `47198459110`, job `144583075366`, tested commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6` (the corrected ABI-gate workflow revision). GitHub reports the job completed with failure. The complete decoded job log was retrieved again (14,045,314 characters) and the complete job-step summary was checked.
- Steps 1–7 passed, including GL source preparation, target config generation, cache restore, host tools and MIPS toolchain. The Linux 5.10.176 kernel compile/link completed. First genuine blocking failure is the deliberate ABI check: CI generated `dfa12458efebcf50327079c65701d158`; router requires `bcd3946ab03a646ea54610bdb622252d`. Steps 9–12 (cache save, RTL8812EU compile, module verification, artifact upload) were skipped. No driver object/IPK exists from this run.
- Re-read `package/rtl8812eu/Makefile`; its build steps are downstream of the ABI gate and were not exercised. No package-source change is justified.
- Re-inspected the pinned builder source `FUjr/gl-infra-builder@54419b12e8cc08116ab8c3138e93de00ccd2afe9`: `configs/config-22.03.4.yml` defaults to OpenWrt commit `94adc23fa693d1b129ce1718573dfb12594f20f8`, while this workflow deliberately overrides it with `38ccc4768719c4a5f67e04383a299e17b6b825cb` (matching the router's reported revision lineage). Its target profile selects ath79/nand and public GL feeds `common` and `22.03.2`. The separate `profiles/glinet_ar300m.yml` adds a private GitLab SDK4 feed plus a substantial package list and diffconfig. CI deliberately omits that profile and uses an empty kernel-only profile because the private feed is inaccessible. These additional selections are a plausible source of different effective kernel symbols, but the inspected material does not prove that they alone account for the hash.
- Firmware identity: repository records the user's router as GL.iNet firmware `4.3.31` (reported `/etc/glversion`), OpenWrt `22.03.4`, Linux `5.10.176`; the supplied archive's build lineage was recorded earlier. Public GL.iNet firmware status pages identify AR300M as OpenWrt 22.03.4 but currently list a different stable release; an unofficial firmware mirror lists AR300M 4.3.31 release1 build 484 dated 2026-11-24. Neither provides the matching kernel .config/.config.set or confirms the user's exact image build. Treat 4.3.31 as the user's device-reported version, not a reproducible build manifest.
- Exact missing input: GL.iNet 4.3.31 build 484's effective kernel configuration (`.config.set` or the source inputs and exact feed/profile revisions needed to regenerate it), or an authenticated matching SDK/build output containing that configuration and ABI provenance. The router has no readable config.gz/.config in the locations already checked. The public builder's private SDK4 feed is not accessible to this workflow.
- Decision: no speculative config changes, no ABI-label changes, no package metadata bypass, and no new build. Keep the hard `bcd394...` gate. Documentation-only updates do not match workflow push paths (`.github/workflows/**`, `package/rtl8812eu/**`, `include/**`); no Actions dispatch operation is exposed in the connected GitHub tools. No compatible artifact is claimed.


## Router ABI investigation — 2026-12-04 03:40 Europe/Berlin

- Latest branch Actions run reviewed: #35, run ID `47198459110`, job `144583075366`, commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6`; completed with failure. Retrieved the complete job log (14,045,314 characters). Setup, source preparation, target configuration, cache restore, host tools, MIPS toolchain and Linux 5.10.176 kernel compile/link completed. The first fatal condition is the explicit ABI gate: CI generated `dfa12458efebcf50327079c65701d158`, while the router's installed kernel package proves the required ABI is `bcd3946ab03a646ea54610bdb622252d`. Driver compile, MODPOST, package checks and artifact upload were skipped; no IPK was produced by this run.
- Confirmed router facts from direct user output: OpenWrt 22.03.4 revision r20123-38ccc47687, target ath79/nand, architecture mips_24kc, kernel 5.10.176, installed kernel package `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. Architecture matches; kernel ABI does not.
- Reviewed `.github/workflows/build-gl-ar300m-nand.yml`: it pins GL infra builder revision `54419b12e8cc08116ab8c3138e93de00ccd2afe9` and OpenWrt source revision `38ccc4768719c4a5f67e04383a299e17b6b825cb`. It selects `target_ath79_gl-ar300m-nand` but substitutes a minimal `ar300m-kernel-only` function profile. This deliberately avoids the standard `glinet_ar300m.yml` profile, which declares the GL SDK4 GitLab feed and carries a non-empty diffconfig. The target profile itself names `glinet_gl-ar300m-nand` as its product profile and declares GL feeds. The minimal profile omission is therefore a concrete configuration provenance gap worth testing, but its effect on the kernel ABI has NOT yet been demonstrated.
- The pinned builder's `configs/config-22.03.4.yml` uses OpenWrt v22.03.4 and patches-22.03.4. The builder's `profiles/glinet_ar300m.yml` includes GL product package selections and diffconfig entries (including `CONFIG_TARGET_INITRAMFS_COMPRESSION_LZMA=y` and other package/config selections). No accessible exact kernel `.config`, `.config.set`, or build manifest proving the router's bcd394... symbol set has yet been located.
- Firmware version is not established by the router output supplied so far. The public GL.iNet firmware-version page lists GL-AR300M 4.3.25 on OpenWrt 22.03.4; an unofficial community mirror lists 4.3.31. Do not assume either is the installed firmware. Obtain `/etc/glversion`, `/etc/version`, or equivalent from the router before pinning a release-specific builder profile.
- Package Makefile comparison: no recipe change is justified because the driver recipe is downstream of the ABI guard and was not executed. Preserve the strict ABI, vermagic, ELF and IPK checks. Do not alter metadata or force-install.

### Next engineering steps

1. Confirm the installed GL firmware version from the router and obtain its kernel config if available (`/proc/config.gz`, `/boot/config-5.10.176`, or the exact GL SDK/build artifact).
2. Compare the standard GL AR300M function-profile diffconfig against the current kernel configuration, preferably by reproducing the profile without inaccessible proprietary package feeds while retaining its config deltas. Measure whether this changes the generated ABI; do not infer compatibility from profile names.
3. If the standard profile still does not produce bcd394..., stop and request the exact firmware kernel config/build metadata. Keep the hard ABI gate.
4. Resume RTL8812EU compile/MODPOST and IPK verification only after generated kernel ABI equals bcd3946ab03a646ea54610bdb622252d.

No source or workflow patch was made in this review because the exact installed GL firmware release and matching kernel configuration are still unverified. Documentation-only commits are excluded by the workflow push path filters (`.github/workflows/build-gl-ar300m-nand.yml`, `package/rtl8812eu/**`, `include/**`); they will not trigger Actions. The connected GitHub actions do not expose workflow dispatch.


## Profile alignment retest — 2026-12-04 03:45 Europe/Berlin

Run #35 remains blocked by a real kernel package ABI mismatch, not a driver compile error. Its full log and step summaries were rechecked: kernel compile/link passed; generated ABI was `dfa12458efebcf50327079c65701d158`, while the router requires `bcd3946ab03a646ea54610bdb622252d`. Driver compilation and package verification never ran.

A concrete build-configuration omission was found in the pinned GL builder: `profiles/glinet_ar300m.yml` contains a stock GL function-profile `diffconfig`, but the workflow's custom `ar300m-kernel-only.yml` profile had been empty apart from its description. The builder's `scripts/gen_config.py` appends this profile diffconfig to the generated OpenWrt `.config`. The stock profile also adds a private SDK4 feed and product packages; those remain intentionally excluded because the private feed is inaccessible and unnecessary for kernel-module compilation.

Workflow commit `b8d8f7419f9e2224d0cffd7935f82d701c0517c8` copies the stock GL AR300M diffconfig into the kernel-only profile without adding the private feed or product packages. This is a bounded, evidence-based configuration correction intended to test whether the missing GL config deltas account for the ABI discrepancy. It is not yet evidence that the ABI now matches. The strict ABI guard is unchanged; do not build or install an incompatible IPK.

The package Makefile remains unchanged because its driver-specific recipes are downstream of the failed ABI gate. Next: verify a push-triggered Actions run for the workflow commit; inspect its complete log and confirm whether generated `.vermagic` equals the router's `bcd3946ab03a646ea54610bdb622252d`. If not, obtain the exact installed firmware kernel config/build metadata before further changes.

Firmware identity: the user's earlier direct router output included `/etc/glversion = 4.3.31`; that identifies the reported GL firmware version but does not supply the exact effective kernel `.config` or reproduce its ABI hash.


## ABI profile retest — 2026-12-04 04:13 Europe/Berlin

- Latest branch workflow run #36 (47254077404), job 144776829631, tested workflow commit b8d8f7419f9e2224d0cffd7935f82d701c0517c8. Run completed with failure. Retrieved the complete decoded job log (14,057,167 characters) and all available step summaries.
- Steps 1–7 passed: runner setup, checkout, dependencies, GL source preparation, target configuration, cache restore, host tools and MIPS toolchain. Kernel compile/link completed. Step 8 failed only when the strict ABI guard compared generated dfa12458efebcf50327079c65701d158 with the router's required bcd3946ab03a646ea54610bdb622252d. Steps 9–12 (cache save, RTL8812EU module compile, module/IPK verification and artifact upload) were skipped.
- The workflow's copied stock GL AR300M profile diffconfig was visibly applied during configuration. It did not change the generated kernel ABI: the result remains exactly dfa12458efebcf50327079c65701d158. The diffconfig primarily changes package, userspace and image settings; this retest provides no evidence that these deltas reconstruct the installed firmware's effective kernel config.
- Kconfig reported a recursive dependency between PACKAGE_dnsmasq_full_nftset and PACKAGE_nftables-json, and feeds emitted missing-package warnings. These were non-terminal diagnostics: make defconfig completed, configuration was written, and the kernel build proceeded to completion before the explicit ABI check failed.
- No RTL8812EU source compilation, MODPOST, module ELF check, vermagic validation, IPK metadata verification or artifact upload occurred. The package Makefile remains untested and unchanged; no Makefile patch is justified.
- Decision: stop speculative changes. Preserve the hard ABI gate and do not force-install or publish an artifact. Obtain the exact effective kernel .config/.config.set for the installed GL-AR300M firmware 4.3.31 build, or an authenticated matching SDK/build output and its source/feed/profile revisions. The firmware version alone is not sufficient to reproduce the ABI. Compare the effective kernel CONFIG_* set and reproduce the ABI only from that authoritative provenance.
- Latest Actions run remains #36 for workflow commit b8d8f741... Current branch HEAD after this run's documentation updates is 578cf52c2a3abed82015e7e7748c594d4021af56; documentation-only commits do not match workflow push filters, so no new Actions run is expected from this documentation update.


## Kernel ABI reconstruction iteration 1 — 2026-12-04

The corrected ABI-guard run 47198459110 (job 144583075366) completed its kernel build and failed at the intended pre-driver gate. The generated kernel .vermagic was dfa12458efebcf50327079c65701d158; the router requires bcd3946ab03a646ea54610bdb622252d. This confirms the previous mismatch is reproducible and that the guard prevents an incompatible driver package from being built/uploaded.

The workflow already applies the product profile's public diffconfig selections (without adding its inaccessible private SDK4 feed/packages). The next controlled reconstruction iteration now adds CONFIG_PACKAGE selections for the standard kmod packages present in the router's supplied installed-kmod inventory, while deliberately excluding GL-private SDK4 and proprietary shortcut-fe modules. These package selections are fed through make defconfig so only symbols supported by the pinned public source/feeds remain effective. The workflow logs the retained kmod selections, then still requires an exact .vermagic match before driver compilation. This is a measured reconstruction attempt, not a claim that the ABI is solved. Do not install or publish any artifact unless bcd394... is matched exactly.


## Router package inventory config fragment — 2026-12-04

The ABI-guard run 47198459110 / job 144583075366 completed the kernel build and correctly rejected the minimal-profile result: .vermagic dfa12458efebcf50327079c65701d158 versus the router's required bcd3946ab03a646ea54610bdb622252d. Driver/package stages were skipped.

A version-controlled input fragment, configs/gl-ar300m-nand-kernel.config, now captures the public portion of the GL product diffconfig plus CONFIG_PACKAGE selections for the 99 standard kmod packages in the router's installed package inventory. Proprietary GL SDK4 and shortcut-fe modules are excluded because their source packages are unavailable in the public build. The workflow appends this fragment to .config before make defconfig; the ABI guard remains strict and unchanged. This is a reconstruction iteration, not proof of an exact config match.

The workflow file was restored from the previously validated ABI-gated baseline after malformed intermediate edits caused Actions runs to fail before creating a job. The current workflow again parses and has an active run (47259388811 / job 144794795539, commit b28d987ab2357691c0d6a8db55a54c09233400f6). Its kernel ABI check is pending. No package is approved until the exact router ABI and all module/package checks pass.


## Kernel ABI reconstruction iteration 2 — 2026-12-04

GitHub Actions run #47 (47259388811), job 144794795539, tested workflow commit b28d987ab2357691c0d6a8db55a54c09233400f6. The run completed with failure at the intended pre-driver ABI gate. The full decoded job log (14,083,909 characters) and all available step summaries were retrieved.

- Steps 1–7 passed: checkout, dependencies, GL source preparation, target configuration, cache restore, host tools and MIPS toolchain.
- The Linux 5.10.176 kernel compilation/link completed. Its generated .vermagic ABI was 5b1d1437929b15ed5199c7cbc04b442b.
- The router's installed kernel package still requires bcd3946ab03a646ea54610bdb622252d. The strict comparison failed; steps 9–12 (cache save, RTL8812EU compile, module verification and artifact upload) were skipped.
- The versioned config fragment configs/gl-ar300m-nand-kernel.config, including the public GL product diffconfig and 99 standard installed-kmod selections, changed the generated ABI from the earlier dfa12458efebcf50327079c65701d158 to 5b1d1437929b15ed5199c7cbc04b442b, but did not reproduce the router ABI.
- Autoconf, Kconfig recursive-dependency and missing-feed diagnostics in the log were non-terminal. The first genuine blocking failure was the explicit ABI mismatch after kernel compilation.
- package/rtl8812eu/Makefile remains unchanged and was not executed. No driver compile, MODPOST, module/ELF/vermagic verification, IPK generation or artifact upload occurred.

**Decision:** stop speculative config reconstruction. Obtain the exact effective firmware kernel .config / .config.set, or authenticated matching GL.iNet SDK/build output together with source, feed and profile revisions. Do not change the expected ABI, force-install, publish an artifact, or make further guessed config edits. Branch HEAD at review time is docs-only commit 3d910637f71ce60f4698729da43c41a1889c65b8.


## User-supplied router configuration evidence — 2026-12-04

Two files were supplied for the ABI investigation. They were inspected locally; **no passwords, password hashes, private keys, certificates, tokens, VPN credentials, or other secret values from the router archive have been copied into this repository or this documentation.** The original archives are not committed.

### Kernel configuration: `config.gz`

- Compressed file size: 37,726 bytes.
- SHA-256 of supplied compressed file: `80338c399995013ccad33616cdd50ea8775e5c68e5dca455282d2cf3ac7ca1ec`.
- Decompressed size: 172,294 bytes; 6,660 lines.
- Header identifies an automatically generated `Linux/mips 5.10.176 Kernel Configuration`.
- Compiler metadata: `mips-openwrt-linux-musl-gcc`, OpenWrt GCC 11.2.0, revision `r20123-38ccc47687`; binutils version metadata `237000000` (2.37).
- The configuration enables `CONFIG_MIPS=y`, `CONFIG_CPU_BIG_ENDIAN=y`, and `CONFIG_MODULES=y`.
- There are 1,894 active `CONFIG_*=y` or `CONFIG_*=m` entries.
- MD5 calculated from the alphabetically sorted active `CONFIG_*=y/m` lines, newline-terminated: `833b9943aad3be9dfd630b4e35b359ee`.

This is useful evidence of the running kernel's configuration and build lineage. However, the calculated hash is **not** the router's installed package ABI `bcd3946ab03a646ea54610bdb622252d`. The supplied `/proc/config.gz`-style configuration is not proof of the original build's exact `.config.set` input or package ABI. It therefore does not remove the ABI blocker or authorize a package build/install.

### Runtime configuration archive: `config.tar.gz`

- Compressed file size: 26,085 bytes.
- SHA-256 of supplied archive: `ae5a85668f8f7bc41702fdc6bb34ff6882c836858512f3ff62bdf1c3d2ced460`.
- Archive listing contains 85 entries, primarily router `/etc/config` and system configuration files.
- The archive includes sensitive account and cryptographic material (including password databases, SSH host keys, TLS keys/certificates and VPN-related files).

The archive was not copied into the repository, and its secret-bearing file contents were not added to this report. It is not the kernel build configuration needed to reproduce the module ABI. Only its existence, size, digest, and high-level contents classification are recorded.

### Updated conclusion

The new kernel config narrows the evidence gap and confirms the expected MIPS big-endian Linux 5.10.176 / GCC 11.2.0 build family. Its active-option hash `833b9943aad3be9dfd630b4e35b359ee` still differs from the router's required ABI `bcd3946ab03a646ea54610bdb622252d`. Continue to require the exact matching build-time `.config.set` (or equivalent authenticated GL.iNet SDK/build provenance). Keep the strict workflow ABI guard unchanged. Do not guess, force-install, or publish an unverified IPK.
