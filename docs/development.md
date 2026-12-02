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

**No successful build and no verified IPK artifact have been established.**

The last failure that reached RTL8812EU C object compilation was run 17, ID `46828979583`, tested commit `06cb004b8ff417c9f0a6bea69baa9322e270b750`. It compiled the driver objects and linked `8812eu.o`, but failed during MODPOST because `regulatory_set_wiphy_regd_sync_rtnl` was undefined. The newer run #23 failed earlier, during the kernel make invocation in `Build/Compile`, before RTL8812EU C compilation. The recipe defect was fixed in commit `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`; push-triggered run #24 (`46911384169`) is still in progress at target configuration. Driver compilation and artifact verification have not yet started.

Commit `bfa16a0a6e7dd49b02540c6fbf5064bb083d3252` addresses that mismatch by selecting `regulatory_set_wiphy_regd_sync()` and surrounding the call with `wiphy_lock()/wiphy_unlock()`. Run #23 passed the target-specific `Build/Prepare` step, so the exact source-block patch now has workflow evidence that it applies. It still needs validation through driver compilation and MODPOST.

The connected GitHub tools can list Actions runs, inspect job status, retrieve logs for known job IDs, and update repository files. Manual workflow dispatch is not available in this integration; pushing a package/workflow change triggers the configured branch workflow. Confirm the run in GitHub before describing it as started.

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

- Linux 5.10 lacks `<linux/byteorder.h>`; target build preparation now uses `<asm/byteorder.h>`.
- The target kernel is big-endian. The driver build explicitly sets `CONFIG_BIG_ENDIAN` and disables its default x86 platform selection with `CONFIG_PLATFORM_I386_PC=n`.
- The driver's x86 default previously injected `CONFIG_LITTLE_ENDIAN`, conflicting with the MIPS big-endian setting.
- OpenWrt 22.03 uses cfg80211 backports 5.15.92. The base-kernel `LINUX_VERSION_CODE` check in the vendor driver selected an obsolete `*_sync_rtnl` function. Commit `bfa16a0a6e7dd49b02540c6fbf5064bb083d3252` changes the target-specific source preparation to use the newer backports API with the wiphy lock.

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

1. Inspect run #24 (commit `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`) through completion and retrieve its complete job log.
2. Confirm that the corrected single-backslash recipe continuations allow the external kernel make to start; then diagnose the first real C compile or MODPOST failure, if any.
3. Continue with the existing MIPS big-endian, exact kernel ABI, and vermagic checks.
4. Inspect the uploaded artifact itself, including IPK control metadata, package architecture/dependencies, embedded module identity, and `build-info.txt`, before declaring success.
5. Update this document and `build-log.md` from the actual run evidence.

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


### Run 25 — cfg80211 backports symbol-table import under test

- Corrective commit: `b67262892b418fbd7b424333d03db975f9dec758`, message `fix: import cfg80211 backports symbols for MODPOST`.
- GitHub Actions run #25: `46924758630`, tested commit `b67262892b418fbd7b424333d03db975f9dec758`; push-triggered run confirmed at 2026-12-02 16:21:22 UTC. [Workflow](https://github.com/wildblue/rtl8812eu/actions/runs/46924758630).
- Evidence behind the change: the exact pinned OpenWrt revision's `package/kernel/mac80211/Makefile` pins cfg80211/mac80211 backports to `5.15.92-1`. Run 24's compiler diagnostic explicitly suggests the declared `regulatory_set_wiphy_regd_sync_rtnl` API when the invalid non-`_rtnl` API is called. The vendor source's Linux 5.10 branch already selects the `_rtnl` API. The function requires RTNL; the driver already takes RTNL for the asynchronous workqueue path and is called from the regulatory notifier with RTNL held for the synchronous path.
- The previous run 17 MODPOST failure is now being tested as a missing external-module symbol-table input, rather than assuming the API is absent from cfg80211. The package recipe removes the forced non-`_rtnl` compatibility rewrite, checks that `$(KERNEL_BUILD_DIR)/backports-5.15.92-1/Module.symvers` exists and contains `regulatory_set_wiphy_regd_sync_rtnl`, and passes that file through `KBUILD_EXTRA_SYMBOLS` to kernel MODPOST.
- Run #25 latest observed state at 2026-12-02 16:22:25 UTC: job `143616205075` in progress; checkout, dependency installation and matching OpenWrt source preparation passed; target configuration was in progress. Cache restore, kernel/toolchain, driver compile, MODPOST, ABI checks and artifact upload had not yet run. This is a validation hypothesis, not a verified fix.
- No successful driver compile, ABI/module architecture/endianness/vermagic verification, uploaded IPK, or inspected artifact is established.
- Next: inspect run #25's complete job log. If the symbol-table preflight fails, correct the exact backports path/export issue; if it passes, continue from compiler/MODPOST diagnostics. Do not mark complete until the full artifact validation succeeds.
