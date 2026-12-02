# RTL8812EU OpenWrt development status

_Last updated: 2026-12-02 (UTC)_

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
- Expected kernel package ABI/version: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`

These are required target constraints, not evidence of a successful package build.

## Current verified state

**No successful RTL8812EU build and no verified IPK artifact have been established.**

Latest completed workflow: run #26, ID 46931466590, job 143641008636, tested commit aa8dece51a172288651c18980e1f753cbf1b609b. The complete job log was retrieved. Steps 1–9 passed, including OpenWrt host tools, MIPS toolchain, kernel compilation, mac80211/cfg80211 backports compilation, and cache save. The first genuine failure occurred in step 10, before the driver compiler was invoked:

    grep -Eq '[[:space:]]regulatory_set_wiphy_regd_sync_rtnl[[:space:]]' "$KERNEL_BUILD_DIR/symvers/mac80211.symvers"

The corrected merged-symbol-table path was valid: the file existed. The required legacy regulatory_set_wiphy_regd_sync_rtnl symbol was not present in the 5.15.92 backports symbol table, so the preflight correctly stopped. RTL8812EU C compilation and MODPOST did not run; ABI/ELF/vermagic checks and artifact upload were skipped.

The logs and source evidence explain the API mismatch. The base kernel is 5.10.176, whose headers declare the older *_sync_rtnl API. OpenWrt 22.03 supplies cfg80211 from backports 5.15.92, whose regulatory implementation exports regulatory_set_wiphy_regd_sync and whose header supplies wiphy_lock()/wiphy_unlock(). Run #24 had already shown that calling the newer API while still compiling against the base 5.10 header fails with implicit declarations. The missing piece was to make the external module consume the staged backports headers as well as the backports symbol table.

Corrective commit e685ef0b597c2e64f2e3a6073f157af3eefdab9e updates package/rtl8812eu/Makefile to:
- Assert that the staged mac80211 cfg80211 header and backport autoconf header exist.
- Pre-include the staged backport autoconf and cfg80211 headers for the external module.
- Use the 5.15 synchronous regulatory API with wiphy locking, retaining the existing RTNL handling.
- Print the regulatory exports from the actual merged symvers/mac80211.symvers and require regulatory_set_wiphy_regd_sync.
- Continue passing that merged symbol table through KBUILD_EXTRA_SYMBOLS.

Push-triggered run #27, ID 46935389080, job 143655526083, is testing commit e685ef0b597c2e64f2e3a6073f157af3eefdab9e. GitHub confirmed event push. At 2026-12-02 19:06:27 Europe/Berlin, steps 1–6 had passed (setup, checkout, dependencies, source preparation, target configuration, and cache restore); step 7 (Build OpenWrt host tools and MIPS toolchain) was in progress. Kernel compilation, driver compile/MODPOST, ABI checks, and artifact upload were pending.

The current branch head is e685ef0b597c2e64f2e3a6073f157af3eefdab9e. No kernel ABI, MIPS ELF machine, big-endian ELF, vermagic, uploaded IPK, or artifact-content verification is established yet.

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
- OpenWrt 22.03 uses cfg80211 backports 5.15.92 while the base kernel is 5.10.176. Run #26 proved that the merged symbol table is at $(KERNEL_BUILD_DIR)/symvers/mac80211.symvers, but it does not export the old 5.10 regulatory_set_wiphy_regd_sync_rtnl name. Commit e685ef0b597c2e64f2e3a6073f157af3eefdab9e now pre-includes the staged 5.15 backports headers/autoconf, uses regulatory_set_wiphy_regd_sync() with wiphy_lock()/wiphy_unlock(), and checks/imports the matching exported symbol. Run #27 is the first validation of this combined header/API/symbol fix.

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

1. Inspect run #27 (46935389080) to completion and retrieve its complete job log.
2. Confirm that the staged backports headers/autoconf are found, the merged symvers/mac80211.symvers lists regulatory_set_wiphy_regd_sync, and the external compile sees the matching declaration and wiphy lock API.
3. Inspect the first RTL8812EU compiler failure or success, then the external-module link and MODPOST result. Do not treat object compilation alone as success.
4. If MODPOST passes, verify the exact kernel package ABI, MIPS machine, big-endian ELF, and Linux 5.10.176 vermagic.
5. Download the successful run's artifact and inspect the IPK archive/control metadata, embedded module, standalone 8812eu.ko, and build-info.txt. Do not claim success before this inspection.
6. Record exact run IDs, tested commit SHAs, checks, and artifact inspection results in this file and build-log.md; keep scheduled_tasks.md aligned with the next review.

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

### Run 27 — backports header/API alignment under test

- Run ID: 46935389080; job ID: 143655526083; tested commit: e685ef0b597c2e64f2e3a6073f157af3eefdab9e.
- Trigger: confirmed push event on ci/gl-ar300m-nand.
- Started: 2026-12-02 18:01:43 UTC (19:01:43 Europe/Berlin).
- At 2026-12-02 19:06:27 Europe/Berlin, job status was in_progress: steps 1–6 passed through cache restore; step 7 (Build OpenWrt host tools and MIPS toolchain) was in progress. Kernel compilation, driver compile/MODPOST, ABI checks, and artifact upload were pending.
- Next: retrieve the complete job log after completion. Confirm the new symbol preflight and backports header use, then inspect driver compilation/MODPOST and continue through ABI, ELF, vermagic, and actual IPK inspection.
- No successful driver compile or IPK artifact is claimed.
