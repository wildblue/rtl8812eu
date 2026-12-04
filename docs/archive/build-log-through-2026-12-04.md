# GL-AR300M NAND build log

_Last updated: 2026-12-03 (Europe/Berlin)_

This is the chronological engineering log for `ci/gl-ar300m-nand`. A run is marked successful only after the workflow and uploaded package artifact have been inspected. Run IDs and outcomes below are limited to evidence recorded in the repository/session; unconfirmed runs are explicitly marked.

## Target and success criteria

- GL.iNet GL-AR300M NAND, QCA9533
- OpenWrt 22.03.4, revision `r20123-38ccc47687`
- `ath79/nand`, `mips_24kc`, big-endian MIPS
- Linux `5.10.176`
- Required kernel package ABI reported by the running router: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. The earlier CI build used a different ABI (`dfa124...`) and is not device-compatible.

Deliverable must be a `kmod-rtl8812eu_*.ipk` with matching `8812eu.ko` and `build-info.txt`. Verify package kernel dependency, architecture/dependencies, ELF machine and endianness, vermagic, and module identity before calling it done.

## Chronological attempts

### Run 13 — byte-order header failure

- Result: failed.
- Fatal issue: driver included `<linux/byteorder.h>`, which is not present in the Linux 5.10 headers used by this target.
- Follow-up: replace the unavailable generic header with the architecture-appropriate byte-order header.

### Run 14 — conflicting endianness definitions

- Result: failed.
- Fatal issue: the attempted `<linux/byteorder/little_endian.h>` replacement conflicted with the MIPS kernel's already selected big-endian byte-order definitions.
- Follow-up: use `<asm/byteorder.h>`, select `CONFIG_BIG_ENDIAN`, and verify the resulting module ELF is big-endian.

### Run 15 — obsolete configuration; do not use as current evidence

- Run ID: `46756195567`
- Tested commit: `86971a5609acedb93218437eae8e4a1e6eea1e64`
- Result: older build using the obsolete little-endian configuration.
- Instruction: do not use this run to judge the later big-endian fix.

### Run 16 — x86 and MIPS endianness macro conflict

- Run ID: `46760876979`
- Tested commit: `79ee40ab8f2de16bb461bc7f9205a6cc686d63f2`
- Result: failed during driver compilation.
- First fatal error: `Shall be CONFIG_LITTLE_ENDIAN or CONFIG_BIG_ENDIAN, but not both!`
- Cause: the Realtek driver's top-level Makefile defaults `CONFIG_PLATFORM_I386_PC=y`, injecting `CONFIG_LITTLE_ENDIAN` into the MIPS build.
- Correction: commit `06cb004b8ff417c9f0a6bea69baa9322e270b750` passes `CONFIG_PLATFORM_I386_PC=n` to the external-module build.

### Run 17 — cfg80211 backports symbol mismatch

- Run ID: `46828979583`
- Tested commit: `06cb004b8ff417c9f0a6bea69baa9322e270b750`
- Result: failed during MODPOST after compiling driver translation units and linking `8812eu.o`.
- First reported fatal issue: undefined symbol `regulatory_set_wiphy_regd_sync_rtnl`.
- Evidence/context: OpenWrt 22.03 built cfg80211 from `backports-5.15.92-1` while the base kernel is 5.10.176. The vendor driver's base-kernel version check therefore selected an API not exported by the backported cfg80211 module.
- Correction commit: `bfa16a0a6e7dd49b02540c6fbf5064bb083d3252`, message `fix: use OpenWrt backported cfg80211 regulatory API`.
- Target-specific patch: use `regulatory_set_wiphy_regd_sync()` and bracket it with `wiphy_lock()/wiphy_unlock()`.
- Validation state: correction is committed, but no successful subsequent build has been verified.

### Run 18 and later — not confirmed

- A run was expected to be triggered by the push of `bfa16a0a6e7dd49b02540c6fbf5064bb083d3252`.
- Actual run ID, status, logs and artifact: **not confirmed** in the available GitHub session.
- Do not write “started”, “running”, or “passed” without checking GitHub Actions evidence.

## Current state — router ABI mismatch discovered

**The CI build passed, but the produced IPK does not match the actual router ABI. Do not install it.**

Run #33 built an IPK declaring `kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158)`. The user's running GL-AR300M reports installed kernel package `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. The `mips_24kc` architecture matches, but the kernel ABI dependency does not. The earlier conclusion that run #33 was verified for the real device is withdrawn.

The router details are: GL.iNet firmware 4.3.31; OpenWrt 22.03.4, revision `r20123-38ccc47687`; target `ath79/nand`; Linux 5.10.176; MIPS big-endian; architecture `mips_24kc`. Installed `kmod-cfg80211` and `kmod-mac80211` are `5.10.176+5.15.92-1-1` and depend on the router's `bcd394...` ABI. `opkg update` succeeded against the configured GL.iNet feeds but did not change the installed ABI or establish a matching public SDK.

### Firmware archive evidence

User-supplied archive: `ar300m-4.3.31_release1-484-1124-1795455077.tar`; size 14,951,279 bytes; SHA-256 `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b`.

Archive entries: `sysupgrade-glinet_gl-ar300m-nand/CONTROL`, `kernel`, and `root`. CONTROL identifies `BOARD=glinet_gl-ar300m-nand`. The kernel is a MIPS uImage containing Linux 5.10.176, OpenWrt revision `r20123-38ccc47687`, GCC 11.2.0, binutils 2.37, build timestamp 2023-04-09 12:27:46 UTC. The root image is SquashFS 4.0, XZ-compressed. The kernel payload was decompressed and inspected; the ABI hash was not found in the kernel payload. The archive therefore confirms kernel lineage but does not independently reveal the package ABI.

### External build-source check

`jcleng/gl-ar300m-ext-nand` builds ImmortalWrt 25.12.2, not GL.iNet 4.3.31. It is not a compatible source/SDK for this target. The public GL.iNet SDK's documented `ath79-1907` target is based on OpenWrt 19.07.7 and is likewise not the required 22.03.4 `ath79/nand` build environment.

### Required next step

Locate or reconstruct the exact GL.iNet 4.3.31 kernel/package build environment that produces ABI `bcd3946ab03a646ea54610bdb622252d`. Rebuild the module against it and verify exact package dependency equality before considering installation. Do not force dependencies or architecture. Do not install the current IPK. Hardware testing remains pending.

## Session/tooling limitation

The connected GitHub integration can list Actions runs and retrieve complete logs for known job IDs. The workflow is configured for pushes affecting package/rtl8812eu/**, but commit e098 had no associated Actions run/check suite at the latest check (2026-12-02 20:10:52 Europe/Berlin). Verify each push-triggered run rather than assuming it exists; the current connector exposes no manual workflow-dispatch action.


### CI cache implementation — 2026-12-02

- Commit: `4dd106170c05350ee8fafd0fccc85226a823c864`
- Added GitHub Actions cache restore/save for OpenWrt downloads, host tools, MIPS toolchain, target staging files, and host/toolchain/target build directories.
- Cache identity is tied to runner OS, pinned OpenWrt revision, pinned GL infrastructure-builder revision, and the RTL8812EU package Makefile hash. A compatible restore prefix supports reuse when the package recipe changes.
- Split kernel compilation from external driver compilation. The cache is saved only after `make target/linux/compile` succeeds and before the driver compile begins. This preserves the expensive kernel/toolchain work even if the driver later fails at compile or MODPOST.
- Expected effect: first run still performs the full build; later runs restore the cached build tree and let OpenWrt make rebuild only invalidated components.
- Validation state: workflow YAML and cache behavior have not yet been exercised by a completed Actions run. Actual cache hit, cache size, and elapsed-time reduction remain to be measured. No build success or IPK is implied by this CI optimization.


### Run 21 — cfg80211 patch matcher failure

- Run ID: `46881076580`
- Commit: `b0615433769317b511fcd41d892624f386b0ca0b`
- Result: failed before driver C compilation in `Build/Prepare`.
- Fatal error: `AssertionError: expected one cfg80211 compatibility block, found 0`.
- Cause: the Python regular expression had double-escaped metacharacters and whitespace tokens. It did not match the actual tab-indented source block in the pinned `wifi_regd.c`.
- Host tools, MIPS toolchain, target kernel compile and cache save all completed.
- Fix commit: `1ce8fb25a78511ddea954aa45ed08ecc86cb323e`. Replaced the regex with a literal old-block/new-block replacement and an exact occurrence-count assertion.
- Next: verify the new push run passes preparation and reaches driver compilation. No package artifact exists yet.


### Run 22 — exact-block matcher fix under test

- Run ID: `46887834401`
- Commit: `1ce8fb25a78511ddea954aa45ed08ecc86cb323e`
- Push-triggered automatically by the Makefile fix.
- At 2026-12-02 13:06 UTC, job was in progress in the OpenWrt source preparation step; checkout and apt dependency installation had passed.
- Logs were not yet downloadable while the job was active.
- Pending: cache restore, host/toolchain, kernel, driver compile, ABI verification and artifact upload. No success is established.


### Run 22 — cfg80211 exact-block matcher failure

- Run ID: `46887834401`
- Commit: `1ce8fb25a78511ddea954aa45ed08ecc86cb323e`
- Result: failed in package `Build/Prepare`, not during C compilation.
- The full job log shows the host tools, MIPS toolchain, kernel compile, and cache-save steps completed successfully. Driver source extraction and the byteorder header replacement also completed.
- Fatal error at 2026-12-02 13:42:09 UTC: `AssertionError: expected one exact cfg80211 compatibility block, found 0`.
- Cause: the Python string used doubled escapes for tab and newline, which represent literal backslash sequences and therefore did not match the actual tab-indented source block.
- Fix: commit `58c16a04bf0494fe25d0ab3472396d9243da59ae` changes the Python string to single escapes, which Python decodes to actual tabs/newlines. The replacement still asserts one exact match and preserves the conditional fallback.
- Run #23 (`46901883297`) was triggered by that commit at 2026-12-02 14:22:46 UTC. It was queued at initial inspection. Follow-up scheduled for 16:07:46 Europe/Berlin.
- No verified IPK artifact exists yet.


### Run 23 — kernel make recipe passed a literal backslash target

- Run ID: `46901883297`
- Commit: `58c16a04bf0494fe25d0ab3472396d9243da59ae`
- Result: failed in workflow step `Compile RTL8812EU module`.
- Completed successfully before failure: checkout, dependency installation, GL.iNet/OpenWrt source preparation, GL-AR300M NAND configuration, cache restore, host tools/MIPS toolchain, matching kernel compile, and cache save. The corrected cfg80211 source-block replacement passed Build/Prepare.
- First fatal log line: `make[3]: *** No rule to make target '\\'. Stop.`
- Diagnosis: `Build/Compile` in `package/rtl8812eu/Makefile` ended each of its three continued command lines with two literal backslashes. That escapes the backslash itself and breaks the intended shell continuation; make receives a standalone `\` target. No RTL8812EU C source compilation or MODPOST result can be inferred from this run.
- Fix: commit `ca09399163e4a99fc2e789edd9d9dc1135e94bc8` reduces each trailing pair to one backslash. The resulting three lines were fetched and checked after commit.

### Run 24 — single-backslash continuation fix

- Run ID: `46911384169`
- Commit: `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`
- Trigger: confirmed push event for the Makefile correction.
- Latest observed state: `in_progress`; checkout, dependency installation, and matching GL.iNet/OpenWrt source preparation passed; target configuration was in progress. Cache restore, host/toolchain build, kernel compile, RTL8812EU compile, ABI checks, and artifact upload were still pending.
- No successful build or IPK artifact is verified. Next: inspect run #24's complete job log after completion and proceed from the first actual compiler/MODPOST/verification error.


### Run 24 — Makefile recipe fixed; cfg80211 compatibility still unresolved

- Run ID: `46911384169`; commit: `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`; completed with failure.
- Complete job log retrieved for job ID `143567449173`.
- Passed: checkout, dependency installation, GL.iNet/OpenWrt source preparation, GL-AR300M NAND configuration, cache restore, host tools/MIPS toolchain, kernel compilation, and cache save.
- The RTL8812EU module compile started successfully and compiled numerous driver objects. This verifies that the doubled-backslash recipe defect from run 23 is fixed.
- First compiler failure: `wifi_regd.c` reports implicit declarations for `wiphy_lock`, `regulatory_set_wiphy_regd_sync`, and `wiphy_unlock`. The Makefile's injected compatibility replacement selected APIs absent from the actual OpenWrt 22.03 backports headers.
- Cross-check: run 17 (ID `46828979583`) compiled and linked `8812eu.o`, but MODPOST failed because `regulatory_set_wiphy_regd_sync_rtnl` was undefined. Complete relevant log retrieved from job `143281046695`.
- Diagnosis: both candidate call paths are currently known to fail on this target: the vendor `*_rtnl` path reaches MODPOST but is not exported/resolved; the attempted non-`_rtnl` API and wiphy lock path does not compile against the actual headers. Need inspect the pinned OpenWrt cfg80211 backports source/header and symbol exports before selecting a replacement.
- No speculative source fix committed. ABI/module architecture/endianness/vermagic checks and artifact upload were skipped. No IPK exists from this run.
- Next: inspect the exact backports declarations, implementation and `Module.symvers`/export map, and driver registration lifecycle; implement the smallest valid API/lifecycle adjustment; push and verify the resulting Actions run.


### Run 25 — OpenWrt relocates the backports Module.symvers file

- Run ID: `46924758630`; tested commit: `b67262892b418fbd7b424333d03db975f9dec758`; job: `143616205075`; result: failure.
- Complete 17.28 MB job log retrieved and inspected.
- The host tools, MIPS toolchain, kernel compile, cache save, and OpenWrt mac80211/backports package compile all passed.
- Backports MODPOST generated `build_dir/target-mips_24kc_musl/linux-ath79_nand/backports-5.15.92-1/Module.symvers`. OpenWrt then merged and moved it to `build_dir/target-mips_24kc_musl/linux-ath79_nand/symvers/mac80211.symvers`.
- First fatal command at 2026-12-02 16:54:30 UTC was the package preflight checking the old `backports-5.15.92-1/Module.symvers` path. Because OpenWrt had already moved the file, `test -s` returned 1. The RTL8812EU compiler and MODPOST were never invoked.
- No ABI checks ran, no artifact was uploaded, and run #25 has no artifacts.
- Corrective commit: `aa8dece51a172288651c18980e1f753cbf1b609b` (`fix: use OpenWrt merged mac80211 symbol table`). It changes the preflight, required-symbol grep, and `KBUILD_EXTRA_SYMBOLS` to `$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers`.

### Run 26 — merged symvers path valid; wrong regulatory symbol requested

- Run ID: 46931466590; tested commit: aa8dece51a172288651c18980e1f753cbf1b609b; job ID: 143641008636.
- Result: failed in Compile RTL8812EU module; complete job log retrieved and inspected.
- Passed: checkout, dependencies, GL.iNet/OpenWrt source preparation, GL-AR300M NAND configuration, cache restore, host tools/MIPS toolchain, matching kernel compilation, cache save, and mac80211/cfg80211 backports compilation.
- The package's test -s "$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers" passed. The first fatal command was the grep for regulatory_set_wiphy_regd_sync_rtnl, which returned 1. The merged 5.15.92 backports symbol table does not export the old 5.10 *_sync_rtnl name.
- RTL8812EU C compilation and MODPOST did not start. ABI/ELF/vermagic checks and artifact upload were skipped; run #26 has no artifacts.
- The matching backports 5.15 API exports regulatory_set_wiphy_regd_sync; its header also provides wiphy_lock()/wiphy_unlock(). Run #24's attempt to use these APIs failed because the external driver still saw the base 5.10 header.
- Corrective commit: e685ef0b597c2e64f2e3a6073f157af3eefdab9e. The package Makefile now checks for the staged backports header/autoconf, pre-includes them for the external module, selects the synchronous 5.15 API with wiphy locking, prints the matching regulatory exports, and requires regulatory_set_wiphy_regd_sync in the merged symvers file.

### Run 27 — symvers import passed; cfg80211 header compile failed

- Run ID: `46935389080`; tested commit: `e685ef0b597c2e64f2e3a6073f157af3eefdab9e`; job ID: `143655526083`.
- Trigger: confirmed push event to `ci/gl-ar300m-nand`; result: failure in step 10, `Compile RTL8812EU module`.
- Complete job log retrieved and inspected. Steps 1–9 passed: checkout, dependencies, source preparation, target configuration, cache restore, host tools/MIPS toolchain, matching kernel compile, backports build, and cache save.
- The package found `build_dir/target-mips_24kc_musl/linux-ath79_nand/symvers/mac80211.symvers`. The log printed the `regulatory_set_wiphy_regd_sync` line as `EXPORT_SYMBOL`; the required-symbol grep passed. The external-module command passed that same path via `KBUILD_EXTRA_SYMBOLS`.
- First fatal compiler error at 2026-12-02 18:23:31 UTC: `LINUX_VERSION_IS_LESS` was undefined at staged `mac80211/net/cfg80211.h:14`. Follow-on errors showed incomplete `nl80211_sae_pwe_mechanism`, `nl80211_sar_type`, and `rfkill_hard_block_reasons`, plus missing `RFKILL_HARD_BLOCK_SIGNAL` and newer nl80211 commands.
- A second independent include-order defect was visible: the global staged mac80211 include directory supplied `sta_info.h` ahead of the vendor driver's `include/sta_info.h`, producing enum/macro and structure errors in `core/rtw_cmd.o`.
- RTL8812EU compilation did not complete; external link/MODPOST, ABI/ELF/vermagic checks, and artifact upload were skipped. Artifact list for run #27 was empty. No IPK exists from this run.

### Commit e0982bdb — cfg80211 header isolation correction

- Commit: `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707`; parent: `7f886c8f940e33f189299fe47d6391ea208f6799`.
- The package Makefile now generates a small compatibility header defining `LINUX_VERSION_IS_LESS` from the target's `LINUX_VERSION_CODE` and the rfkill reason enum missing from Linux 5.10 but expected by cfg80211 5.15.
- It pre-includes staged `nl80211` UAPI, `ieee80211`, `regulatory`, and `cfg80211` headers in order. It removes the broad staged mac80211/backport `-I` paths so the vendor's `sta_info.h` is no longer shadowed.
- The synchronous `regulatory_set_wiphy_regd_sync()` call with wiphy locking and the merged `mac80211.symvers` preflight/import remain unchanged.
- The commit is present on `ci/gl-ar300m-nand`. As of 2026-12-02 20:10:52 Europe/Berlin, `fetch_commit_workflow_runs(event=push)` returned no runs, the commit check-runs list was empty, and the repository's latest Actions run remained #27. A run for e098 is **not confirmed**.
- Next: verify the push-triggered run. If it remains absent, ask the repository owner to manually dispatch the existing workflow; the current connector has no dispatch action. Once a run exists, inspect its complete logs and continue through driver compile/MODPOST, ABI/ELF/vermagic, and actual IPK download/inspection.


## Run #28 — e098 header-isolation fix under validation

- Run ID: `46949041116`; job ID: `143705019471`; tested commit: `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707`; push-triggered run confirmed by GitHub.
- At 2026-12-02 20:59 Europe/Berlin, job status was `in_progress`. Steps 1–8 had completed successfully, including matching Linux 5.10.176 kernel compilation. Step 9, cache save, was in progress; steps 10–12 (driver compile, ABI/architecture/vermagic verification, artifact upload) were pending.
- The complete job log was not yet downloadable while the job remained active. No first failure has been observed in run #28 yet. Do not infer success from the completed preparation stages.
- Run #27 is confirmed failed in driver compilation. Its merged cfg80211 `Module.symvers` import passed, including exported `regulatory_set_wiphy_regd_sync` and `KBUILD_EXTRA_SYMBOLS`; failure was in staged backports header integration. Run #27 artifact list was empty.
- No new source correction is made in this review: run #28 is testing the existing e098 correction, and its module compile has not begun.
- Next: retrieve complete logs after completion; check compatibility macro/header ordering, compiler result and MODPOST. If successful, verify kernel ABI, MIPS big-endian ELF and vermagic, then download and inspect the actual IPK. If failed, patch only the first genuine cause and verify the resulting push-triggered run.


## Run #28 — generated cfg80211 compatibility header redeclared its enum

- Run ID: `46949041116`; job ID: `143705019471`; commit: `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707`.
- Result: failed in workflow step `Compile RTL8812EU module`. Steps 1–9 passed, including matching kernel compilation, cache save, and the merged cfg80211/mac80211 `Module.symvers` preflight/import. The log showed `regulatory_set_wiphy_regd_sync` as `EXPORT_SYMBOL` and its required-symbol grep passed.
- First fatal diagnostics: redeclaration of `enum rfkill_hard_block_reasons` and its enumerators `RFKILL_HARD_BLOCK_SIGNAL` and `RFKILL_HARD_BLOCK_NOT_OWNER`, all reported from the generated `cfg80211-backport-compat.h` during compilation of `core/rtw_cmd.o`.
- Diagnosis: the generated compatibility header lacked an include guard. Repeated forced inclusion caused its compatibility enum to be declared more than once. Earlier run #27's missing version predicate and staged-header shadowing errors were no longer the first failure in this run.
- No module/MODPOST success, ABI/ELF/vermagic verification, or uploaded artifact. Run #28 artifact list was empty.
- Corrective commit `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee` adds `RTL8812EU_CFG80211_BACKPORT_COMPAT_H` include guards and a preparation check. The next required evidence is a push-triggered workflow run for this commit and its complete log.
- No successful RTL8812EU build or verified IPK exists as of 2026-12-03 01:45 Europe/Berlin.


## Run #29 — include-guard correction under test (2026-12-03 01:46 Europe/Berlin)

- GitHub confirmed push-triggered run #29: ID `47006014950`, commit `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee`; [Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47006014950).
- Job `build`, ID `143911223731`, is `in_progress`. At inspection, steps 1–2 passed; step 3 (dependency installation) was in progress; source preparation, cached toolchain/kernel work, driver compilation, verification, and artifact upload had not yet run.
- The include-guard correction is therefore confirmed to have triggered Actions, but it has not yet been validated by compilation. No successful build or IPK is claimed.
- Next: inspect run #29's complete log after completion; verify whether the duplicate enum error is resolved, then continue from the first actual compiler/MODPOST/ABI/artifact result.


### Run 29 — include guard fixed; next cfg80211 API mismatch

- Run ID: `47006014950`; commit: `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee`; job: `143911223731`; result: **failure**.
- Retrieved the complete 17.3 MB job log. Steps 1–9 passed. The compatibility-header include guard resolved run #28's duplicate enum declaration: the driver compiled numerous objects, including core, crypto and OS-dependent objects, before reaching `os_dep/linux/ioctl_cfg80211.c`.
- First fatal error: line 532 calls `cfg80211_ch_switch_started_notify(adapter->pnetdev, &chdef, 0)`; staged `mac80211/net/cfg80211.h` declares the backports 5.15 function with four arguments (`dev`, `chandef`, `count`, `quiet`). The vendor code chooses the three-argument pre-5.11 branch because the base kernel reports 5.10.176, although the active cfg80211 API is backported from 5.15.
- No driver link/MODPOST, ABI/ELF/vermagic verification, or package upload. Run #29 artifact list was empty.
- Minimal correction: commit `dd0820f1e457c59e5348d20426a0cbd8a5339e89` patches exactly one legacy channel-switch call in Build/Prepare to supply `false` for the backports API's quiet argument; exact match count and post-patch grep are enforced.
- Push-triggered run #30 confirmed: ID `47013072552`, job status was `in_progress` at 2026-12-03 02:36 Europe/Berlin. [Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47013072552). Await its complete logs and proceed from its first genuine result.
- Still no successful RTL8812EU module and no inspected IPK.


### Run 30 — RTL8812EU module linked; package verifier used the wrong IPK container format

- Run ID `47013072552`; job ID `143935599840`; commit `dd0820f1e457c59e5348d20426a0cbd8a5339e89`; completed with failure in verification step 11.
- Full job log retrieved and inspected (17,351,540 characters). The driver compile succeeded: all objects compiled, `8812eu.o` linked, MODPOST completed, `8812eu.mod.o` compiled, and `8812eu.ko` linked. OpenWrt also built `kmod-rtl8812eu_5.10.176+5.15.0.1-1_mips_24kc.ipk`.
- First fatal error: `ar p "$IPK" control.tar.gz` returned “file format not recognized”. The pinned OpenWrt 22.03 ipkg-build format is gzip(tar) with `debian-binary`, `data.tar.gz`, and `control.tar.gz`, not a Debian ar container. Therefore the ABI/control extraction stopped before the kernel dependency check, readelf, vermagic, or artifact copy/upload.
- Workflow fix: commit `1ab4d4fdd4994d00868a6b76272c89abcca55ae0` replaces the ar assumption with outer-tar extraction, validates the inner `debian-binary` value is `2.0`, then extracts `./control` from the nested `control.tar.gz`.
- Push-triggered run for `1ab4d4fdd4994d00868a6b76272c89abcca55ae0` is not yet confirmed by the GitHub commit-run query. No source or Makefile change was made in this review.
- No verified package artifact exists yet. The IPK was created only inside the failed run's workspace; upload was skipped.


## Run #31 — package built; verifier exposed stale expected kernel ABI (2026-12-03 09:38 Europe/Berlin)

- GitHub confirmed push-triggered run #31 for commit `1ab4d4fdd4994d00868a6b76272c89abcca55ae0`: run ID `47060341876`, job ID `144093971922`. [Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47060341876).
- Complete job log retrieved and inspected (17,350,224 characters). Steps 1–10 passed. RTL8812EU compiled all objects, linked `8812eu.o`, passed MODPOST, linked `8812eu.ko`, and OpenWrt produced `kmod-rtl8812eu_5.10.176+5.15.0.1-1_mips_24kc.ipk`.
- First genuine failure: verification step 11 rejected the package control dependency. Actual control metadata says `kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158)`; workflow expected `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. This is a stale expected ABI constant, not a compiler or driver failure. Because the check stopped there, MIPS ELF endianness, vermagic, and artifact upload were not reached. Run #31 has no uploaded artifacts.
- Minimal correction: update only `EXPECTED_KERNEL_PACKAGE_VERSION` in the workflow to the exact kernel ABI emitted by this pinned OpenWrt build. Preserve the strict exact dependency check; do not weaken it or accept a wildcard.
- Next run must pass ABI check, then verify ELF machine/endianness and vermagic, upload the artifact, and inspect the downloaded IPK contents and embedded module. The driver compile/MODPOST success is now established; a verified installable package is not.


## 2026-12-03 review — run #31 ABI check and run #32 validation

- Run #31: ID `47060341876`; job `144093971922`; tested commit `1ab4d4fdd4994d00868a6b76272c89abcca55ae0`; conclusion: failure in package verification. Full job log inspected (17,350,224 characters). Driver compilation, external link, MODPOST, `8812eu.ko` link, and IPK creation passed. The first fatal check was the kernel ABI comparison: package control metadata reports `5.10.176-1-dfa12458efebcf50327079c65701d158`, while the workflow expected stale `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. The verifier stopped before ELF/vermagic and upload; no artifact was produced.
- Minimal correction: workflow-only update of `EXPECTED_KERNEL_PACKAGE_VERSION` to the exact package metadata value. Commit `abb8ca7532e86f9ffd6216d56f1143039c423ae6`.
- Run #32: ID `47068483502`; job `144121529443`; push-triggered on the correction commit. At 2026-12-03 09:42 Europe/Berlin, job setup, checkout, dependency installation, and OpenWrt source preparation passed; target configuration was in progress. Remaining steps were pending. Job logs were not yet available during execution.
- Package Makefile `package/rtl8812eu/Makefile` reviewed; no changes warranted by the ABI verifier failure.
- Outstanding: inspect run #32's complete log after completion; verify ABI, MIPS big-endian ELF, 5.10.176 vermagic, artifact upload, then download and inspect the actual IPK, including package control and embedded module identity. No end-to-end success or artifact is claimed.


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


## Run #33 — successful build, verification, download and IPK inspection (2026-12-03 13:46 Europe/Berlin)

- Commit: `2ccceb23071234f85dd10d5db3074e566d1176a2`; run ID `47075451090`; job ID `144145376063`; [GitHub Actions run #33](https://github.com/wildblue/rtl8812eu/actions/runs/47075451090).
- The complete job log was retrieved (17,353,563 characters). All steps completed successfully: source preparation, target configuration, cache restore, host tools, MIPS toolchain, kernel build, RTL8812EU compile, external module link, MODPOST, final module link, ABI/ELF/vermagic verification, and artifact upload.
- The previous run #32's first genuine failure was a whitespace-sensitive ABI grep. The package's exact ABI value was correct; OpenWrt formats the dependency without a space after `=`. Commit `2ccceb23071234f85dd10d5db3074e566d1176a2` fixed only the verifier expression to accept optional whitespace while retaining exact version matching. No package Makefile change was required.
- Run #33 control metadata: `Package: kmod-rtl8812eu`; `Version: 5.10.176+5.15.0.1-1`; `Architecture: mips_24kc`; dependency `kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158)`, `kmod-cfg80211`, and `kmod-usb-core`.
- Build-time module checks passed: ELF32, MIPS R3000, big-endian; vermagic `5.10.176 mod_unload MIPS32_R2 32BIT`.
- Artifact `rtl8812eu-gl-ar300m-nand` uploaded successfully, ID `15705782391`, size 1,739,048 bytes. GitHub digest: `sha256:a08f83767144de496fb805f7be3c8915c65a8cfba855d49776c39a1730258fe4`.
- Downloaded ZIP SHA-256 matched GitHub's artifact digest. Archive contains `8812eu.ko`, `build-info.txt`, and `kmod-rtl8812eu_5.10.176+5.15.0.1-1_mips_24kc.ipk`.
- Inspected IPK: outer gzip-tar members are `debian-binary` (value `2.0`), `data.tar.gz`, and `control.tar.gz`. Package data includes `etc/modules.d/rtl8812eu` and `lib/modules/5.10.176/8812eu.ko`.
- Embedded module independently reports ELF32/MIPS/big-endian, vermagic `5.10.176 mod_unload MIPS32_R2 32BIT`, name `8812eu`, and dependencies `usbcore,cfg80211`. The embedded copy is smaller and lacks debug sections because OpenWrt's package stripping step removes debug information; its byte hash therefore differs from the standalone pre-strip module, while architecture and module metadata match.
- IPK SHA-256: `97f09746566a4d7e254936a6b7aa5f7c188d01416fcf9701b9b394d2625a2fa4`.
- **Result: successful reproducible build/package verification for the pinned GL-AR300M NAND target.** Physical installation and Wi-Fi operation on router hardware remain untested.


## Verification review — 2026-12-03 14:27 Europe/Berlin

- Latest completed workflow remains run #33: ID `47075451090`, job `144145376063`, tested driver commit `2ccceb23071234f85dd10d5db3074e566d1176a2`; GitHub reports success for every job step, including module compilation, MODPOST, final link, ABI/ELF/vermagic checks, and artifact upload.
- The complete job log (17,353,563 characters) was retrieved again. The corrected ABI verifier accepted the actual dependency token `kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158)`; ELF output confirms ELF32, MIPS R3000, big-endian; vermagic is `5.10.176 mod_unload MIPS32_R2 32BIT`.
- The earlier first genuine failure remains run #32's verifier-only whitespace mismatch, not a C compilation defect. Run #33 resolves it without changing the package recipe.
- The package Makefile was compared with this development record and `docs/build-log.md`: its staged cfg80211 compatibility shim, guarded declarations, single-call API adaptation, wiphy lock around the synchronous regulatory API, merged symvers import, and target build flags are the exact changes exercised by the successful build. No further Makefile modification is warranted.
- Artifact `rtl8812eu-gl-ar300m-nand` (ID `15705782391`) uploaded successfully; digest `sha256:a08f83767144de496fb805f7be3c8915c65a8cfba855d49776c39a1730258fe4`. Package/IPK inspection recorded in the build log passed. The router's physical installation and wireless operation are still outside CI and remain unverified.
- Later branch commits are documentation/status changes; no workflow run is returned for them yet. The known-good tested driver commit is unchanged. No speculative code patch was made.
- Next: check the workflow triggered by the documentation commit, then prioritize a controlled on-device test with the exact OpenWrt 22.03.4 / kernel 5.10.176 / mips_24kc package match. Never treat a successful cross-build as proof of hardware operation.


## Latest re-check — 2026-12-03 20:42 Europe/Berlin (run #33, attempt 2)

- Latest workflow attempt: run ID `47075451090`, run number 33, attempt 2; job ID `144325635967`; commit `2ccceb23071234f85dd10d5db3074e566d1176a2`; [GitHub Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47075451090).
- GitHub reports the job completed successfully. All substantive steps 1–8 and 10–12 passed; cache save was skipped because a cache was restored. RTL8812EU compile, module link/MODPOST, package creation, ABI/ELF/vermagic verification and artifact upload all passed.
- Complete job log retrieved: 17,355,370 characters. The first genuine failure in the previous failed run remains run #32's whitespace-sensitive ABI grep; no new failure occurred in this successful attempt.
- Control metadata: kernel dependency `kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158)`; architecture `mips_24kc`; dependencies `kmod-cfg80211`, `kmod-usb-core`.
- Module: ELF32, MIPS R3000, big-endian; vermagic `5.10.176 mod_unload MIPS32_R2 32BIT`.
- Artifact `rtl8812eu-gl-ar300m-nand`, ID `15739385744`, uploaded size 1,738,930 bytes. GitHub ZIP digest: `sha256:a343525eb4c420f37a1e907f2f71d1d805cbcd0ad70610ec709e9d9c7bf039ac`. Downloaded ZIP SHA-256 matched exactly.
- Artifact contents: `build-info.txt`, `8812eu.ko`, and `kmod-rtl8812eu_5.10.176+5.15.0.1-1_mips_24kc.ipk`.
- IPK outer archive contains `debian-binary` (2.0), `control.tar.gz`, and `data.tar.gz`; data contains `etc/modules.d/rtl8812eu` and `lib/modules/5.10.176/8812eu.ko`. Embedded module reports ELF32/MIPS/big-endian, name `8812eu`, dependencies `usbcore,cfg80211`, and the expected vermagic.
- IPK SHA-256: `91fedd55a867910c15826a49b9c6ecea554c2b1156a7e304f32e2916e59fcedb`.
- Package Makefile comparison: no change warranted; this exact recipe passed. No source patch was made.
- **Result:** build and package artifact verified for the pinned GL-AR300M NAND target. Physical installation and wireless operation remain untested.


## 2026-12-03 — Actual router ABI and firmware archive inspection

- Router output established the installed kernel package ABI as `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`.
- This contradicts the CI builder ABI assumed by the previous target docs. The run #33 package declares `5.10.176-1-dfa12458efebcf50327079c65701d158`. Architecture is `mips_24kc` in both cases, but opkg kernel ABI dependency is different. **The run #33 IPK is not compatible with the running router and must not be installed.**
- User-provided firmware archive SHA-256: `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b`; size 14,951,279 bytes.
- TAR contains the GL-AR300M NAND CONTROL, kernel, and root entries. Kernel uImage payload confirms Linux 5.10.176, OpenWrt revision `r20123-38ccc47687`, GCC 11.2.0, binutils 2.37, and 2023-04-09 12:27:46 UTC build timestamp. Root is SquashFS 4.0 XZ.
- The ABI hash was not recovered from the archive. The running router's installed kernel package record remains the source of truth for the required ABI.
- `jcleng/gl-ar300m-ext-nand` is an ImmortalWrt 25.12.2 build and is not a matching GL.iNet firmware source. The public GL.iNet `ath79-1907` SDK is based on OpenWrt 19.07.7 and is not a match either.
- Next: find/reproduce the exact GL.iNet 4.3.31 build/package environment, then rebuild and check exact ABI equality. No forced install, router firmware change, merge, or release.


## 2026-12-03 — ABI generation and GL profile investigation

- Inspected the pinned OpenWrt 22.03.4 source at `38ccc4768719c4a5f67e04383a299e17b6b825cb`.
- `include/kernel-defaults.mk` generates `$(LINUX_DIR)/.vermagic` as the MD5 of the sorted kernel configuration entries enabled as `=y` or `=m` in `.config.set`.
- `include/kernel.mk` uses that `LINUX_VERMAGIC` value in the exact kernel dependency string for kmod packages. Therefore ABI differences can arise from kernel config differences even when kernel version, source revision, target and compiler appear to match.
- Inspected GL builder revision `54419b12e8cc08116ab8c3138e93de00ccd2afe9`. Its target profile `profiles/target_ath79_gl-ar300m-nand.yml` selects the GL-AR300M NAND board. Its separate `profiles/glinet_ar300m.yml` profile contains many package selections and diffconfig overrides and references a GL.iNet GitLab feed.
- The current CI workflow invokes the target profile plus a minimal custom `ar300m-kernel-only` profile; it does not merge `glinet_ar300m.yml`. The omitted profile's package/config selections are a plausible cause of the CI `dfa124...` ABI differing from the router's `bcd394...` ABI. This is a hypothesis pending reproduction, not a confirmed root cause.
- Do not simply edit the expected ABI string or rewrite IPK metadata. First reconstruct the actual device's effective kernel config and make the build's computed `.vermagic` equal `bcd3946ab03a646ea54610bdb622252d`.
- Next evidence request: actual router `opkg list-installed | grep '^kmod-'` output and whether `/proc/config.gz` exists/is readable. Then update the CI configuration to reproduce the confirmed kernel config and add an early exact ABI preflight.
- No workflow or driver source changes were made in this investigation. Existing run #33 artifact remains not installable on the actual router.


## 2026-12-03 — Router kmod inventory and missing config.gz

- User checked `[ -r /proc/config.gz ]`; it returned false and printed `/proc/config.gz unavailable`.
- User supplied the full `opkg list-installed | grep '^kmod-' | sort` output from the GL-AR300M NAND running GL.iNet 4.3.31 / OpenWrt 22.03.4 / kernel 5.10.176.
- Inventory confirms installed wireless/backports, USB host/storage/network/serial, filesystem, crypto, netfilter/nftables, PPP, WireGuard and GL-specific kernel-module packages. Standard kernel modules mostly show `5.10.176-1`; wireless backports show `5.10.176+5.15.92-1-1`; GL-specific modules have separate release strings.
- The installed-package inventory is a useful constraint for reconstructing the firmware profile, but it does not uniquely determine the enabled kernel config symbols and cannot independently reproduce `.vermagic`/ABI `bcd3946ab03a646ea54610bdb622252d`.
- The pasted terminal output appears to have lost line breaks between `kmod-slhc`/`kmod-tun` and `kmod-usb2`/`kmod-wifidog-ng`; do not infer combined package names from those display joins.
- No source, workflow or package changes were made. Next: inspect the supplied firmware SquashFS root for package status/config artifacts and compare the actual inventory with the GL builder's `glinet_ar300m.yml` and diffconfig. Treat profile omission as a hypothesis until the computed `.vermagic` matches the router's ABI.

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


### 2026-12-03 — Confirmed GL builder feed split and corrected ABI-guard run

- Re-read the pinned builder profile files directly. The target profile target_ath79_gl-ar300m-nand.yml includes public GL feeds gl-inet/gl-feeds branches common and 22.03.2. The separate glinet_ar300m.yml product/function profile adds the private GL SDK4 collection feed, extensive product package selections, and diffconfig.
- This confirms that public GL target feeds are already present in the current workflow; the omitted element is the separate product/function profile, not all GL feed configuration.
- Corrected ABI-guard workflow run 47198459110 / job 144583075366: source preparation, target configuration, and cache restore passed. Host-tools/toolchain installation is currently running; kernel compile and the exact bcd3946ab03a646ea54610bdb622252d ABI comparison have not yet completed. No package is approved.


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


## Scheduled review — 2026-12-04 03:15 Europe/Berlin

### Runs #36 and #37 — ABI gate repeats

- Run #36: 47198283366, commit 87030f566eb8a169d0cc0d880a9c10428e938ef3, job 144582447848; completed failure.
- Run #37: 47198459110, commit e7b6b4b227aaf8be7980a00258a8d17cddd836c6, job 144583075366; completed failure.
- Retrieved the complete available logs and job-step summaries for both jobs. Steps 1–7 passed, including source prep, target configuration, cache restore, host tools and MIPS toolchain. The Linux 5.10.176 kernel compile/link completed successfully.
- First genuine fatal condition in both runs is the explicit kernel ABI gate, not a compiler error: actual .vermagic = dfa12458efebcf50327079c65701d158; expected router ABI suffix = bcd3946ab03a646ea54610bdb622252d.
- Run #37 confirms corrected tr -d '\\r\\n' newline handling. Both runs skip cache save, RTL8812EU module compilation, MODPOST, package checks and artifact upload. No IPK was produced.
- Comparison with the current package Makefile: its byte-order/cfg80211/backports changes are not reached and do not explain this failure. No package Makefile edit is warranted.
- Decision: preserve the hard ABI gate. Exact GL.iNet 4.3.31 kernel config/build provenance is still missing; avoid speculative config changes or weakening the check. Docs-only update does not match workflow path filters, and no workflow-dispatch action is exposed by the connected GitHub tools.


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


## CI follow-up — 2026-12-04 03:45 Europe/Berlin

- Queried GitHub Actions for the latest reviewed head commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6`; run #35 (`47198459110`) remains the latest run returned for that commit, completed with failure. Retrieved the complete job log again (14,045,314 characters) and all available job-step summaries.
- Steps 1–7 passed, including source preparation, GL-AR300M NAND config generation, cache restore, host tools, MIPS toolchain and Linux 5.10.176 kernel compile/link. The first progress-blocking failure is still the explicit ABI gate: expected `bcd3946ab03a646ea54610bdb622252d`, actual `dfa12458efebcf50327079c65701d158`. The logged Autoconf/Kconfig diagnostics earlier in the job were non-terminal; the corresponding build steps completed successfully.
- Steps 9–12 were skipped: cache save, RTL8812EU module compilation, ABI/ELF/vermagic checks and artifact upload. No IPK was produced.
- Compared `package/rtl8812eu/Makefile` with `docs/development.md`, `docs/build-log.md` and `docs/scheduled_tasks.md`. The driver Makefile's cfg80211 preparation, symbol checks and module compilation are downstream of the ABI guard and were not exercised. No driver Makefile change is justified by this run.
- Inspected the pinned builder's `profiles/glinet_ar300m.yml` and `scripts/gen_config.py`. The standard GL AR300M function profile has a distinct `diffconfig` block in addition to its private SDK4 feed and product package list. The workflow's minimal kernel-only profile previously discarded that entire diffconfig block. Since the profile generator directly appends profile diffconfig to the generated OpenWrt `.config`, this was a concrete configuration provenance omission, not a driver source failure.
- Corrective workflow commit: `b8d8f7419f9e2224d0cffd7935f82d701c0517c8`. The kernel-only profile now carries the stock GL AR300M profile's complete diffconfig while still omitting the inaccessible private feed and GL package list. This preserves the public kernel-only build while testing the strongest supported profile-alignment hypothesis. The hard router ABI gate remains unchanged.
- The commit changes the workflow path, which is included in the push trigger. Verify the new Actions run for this exact commit before considering the test started. If the ABI still differs, the remaining blocker is the exact firmware build's kernel configuration/build provenance; do not make further speculative changes or relax the ABI check.


## Run #36 — 2026-12-04 04:13 Europe/Berlin

- GitHub Actions run 47254077404, job 144776829631, workflow commit b8d8f7419f9e2224d0cffd7935f82d701c0517c8, completed with failure. Full decoded job log retrieved: 14,057,167 characters. All available job-step summaries retrieved.
- Steps 1–7 passed. The kernel compile/link completed. Step 8 failed at the deliberate kernel ABI gate: generated dfa12458efebcf50327079c65701d158; expected router ABI bcd3946ab03a646ea54610bdb622252d. The copied stock GL AR300M diffconfig was applied but did not change the ABI.
- Kconfig recursive-dependency diagnostics (PACKAGE_dnsmasq_full_nftset / PACKAGE_nftables-json) and missing-feed warnings were non-terminal. make defconfig and the kernel build completed. The first actual blocking failure was the explicit ABI comparison.
- Steps 9–12 were skipped: cache save, RTL8812EU module compile, ABI/ELF/vermagic checks and artifact upload. No IPK or module artifact was produced. No driver compiler error has been observed because the driver compilation was never reached.
- Package Makefile was reviewed and remains unchanged. No driver-specific changes are justified until the ABI matches.
- Next required input: exact effective kernel .config/.config.set from the user's GL-AR300M NAND firmware 4.3.31 build, or authenticated matching SDK/build provenance. Do not infer this from firmware version or public OpenWrt config; do not relax the ABI gate.


### 2026-12-04 — Kernel ABI reconstruction iteration 1

- Run 47198459110 / job 144583075366 completed the host/toolchain and kernel build; the strict pre-driver ABI gate failed as intended.
- Actual generated .vermagic: dfa12458efebcf50327079c65701d158. Required router ABI: bcd3946ab03a646ea54610bdb622252d.
- No driver compilation, IPK generation, or artifact upload occurred in this run.
- Confirmed the active workflow already includes the stock GL product profile's public diffconfig selections, while avoiding the private SDK4 feed/packages.
- Commit 9a37e5b0468380a6dc592734667efdffa9116653 adds package selections for the standard kmod packages listed as installed on the router (excluding GL-private modules) and logs which selections survive make defconfig. The exact ABI gate remains unchanged.
- Next: inspect the new run's retained package list and computed .vermagic. If still mismatched, compare the effective kernel config against available public GL product profile settings and identify unsupported/private modules or source/feed revision differences. No package is approved until exact ABI and downstream module/package checks pass.


### 2026-12-04 — Router package inventory config fragment

- Run 47198459110 / job 144583075366 completed the kernel build; its strict ABI guard reported dfa12458efebcf50327079c65701d158 instead of the required bcd3946ab03a646ea54610bdb622252d. Driver compile, package creation, and upload were correctly skipped.
- Added configs/gl-ar300m-nand-kernel.config with the public GL product diffconfig and 99 standard installed-kmod package selections from the user's router inventory. GL SDK4 proprietary and shortcut-fe modules are excluded.
- The workflow appends this fragment before make defconfig and retains the exact ABI guard.
- Intermediate workflow edits briefly produced invalid workflow definitions (runs 47258854870 through 47259267330 had no jobs). The workflow was restored from known-good commit e7b6b4b... and the config fragment is now a separate versioned file, avoiding nested profile/heredoc complexity.
- Current corrected run: 47259388811 / job 144794795539, commit b28d987ab2357691c0d6a8db55a54c09233400f6. At latest check, dependency installation was in progress; ABI result pending.
- Next: inspect the new run's effective config/ABI. Do not treat package selections as proof; only the generated .vermagic can confirm the match.


## Run #47 — 2026-12-04 10:00 Europe/Berlin review

- Run ID 47259388811, job 144794795539, workflow commit b28d987ab2357691c0d6a8db55a54c09233400f6; completed with failure.
- Retrieved the complete decoded job log (14,083,909 characters) and all available job-step summaries. Steps 1–7 passed; step 8 completed the Linux 5.10.176 kernel build and failed at the strict ABI comparison. Steps 9–12 were skipped.
- Generated .vermagic: 5b1d1437929b15ed5199c7cbc04b442b. Required router ABI: bcd3946ab03a646ea54610bdb622252d.
- The package-inventory config fragment improved the generated hash from the previous dfa12458efebcf50327079c65701d158, but still does not match. The ABI gate correctly prevented driver compilation and artifact creation.
- The Autoconf configure diagnostics, Kconfig recursive-dependency warnings and missing-feed warnings were non-terminal. The first genuine blocker is the explicit ABI mismatch.
- Driver Makefile was reviewed and remains unchanged; it is downstream of the ABI guard and was not exercised. No RTL8812EU compile, MODPOST, module checks, IPK or artifact was produced.
- Decision: stop speculative configuration edits. Obtain the exact effective firmware kernel .config / .config.set, or authenticated matching GL.iNet SDK/build output and source/feed/profile revisions. Preserve the strict ABI gate; do not force-install or publish.
- Branch HEAD at review time: docs-only commit 3d910637f71ce60f4698729da43c41a1889c65b8.


## User-supplied configuration files — 2026-12-04

The user supplied `config.gz` and `config.tar.gz` for the kernel ABI investigation. Both were inspected locally. The original files are not committed, and no passwords, password hashes, private keys, certificates, tokens, or VPN credentials are reproduced here.

### `config.gz` — kernel configuration

- Compressed size: 37,726 bytes; SHA-256: `80338c399995013ccad33616cdd50ea8775e5c68e5dca455282d2cf3ac7ca1ec`.
- Decompressed size: 172,294 bytes / 6,660 lines.
- Header: automatically generated Linux/mips 5.10.176 kernel configuration.
- Compiler metadata: OpenWrt GCC 11.2.0, revision `r20123-38ccc47687`; binutils 2.37.
- Key settings: `CONFIG_MIPS=y`, `CONFIG_CPU_BIG_ENDIAN=y`, `CONFIG_MODULES=y`.
- Active `CONFIG_*=y/m` entries: 1,894.
- MD5 of alphabetically sorted active entries with a terminating newline: `833b9943aad3be9dfd630b4e35b359ee`.

The calculated configuration hash is not equal to the router's installed kernel package ABI `bcd3946ab03a646ea54610bdb622252d`. The file is valuable configuration/build-lineage evidence but does not prove the exact build-time `.config.set` or resolve package ABI compatibility.

### `config.tar.gz` — runtime configuration archive

- Size: 26,085 bytes; SHA-256: `ae5a85668f8f7bc41702fdc6bb34ff6882c836858512f3ff62bdf1c3d2ced460`.
- Archive listing: 85 entries, mostly router `/etc/config` and system files.
- It contains sensitive account and cryptographic material, including password databases, SSH host keys, TLS material and VPN-related files. Secret-bearing contents were not copied into GitHub or this documentation.

This archive is not the kernel build configuration required to reproduce the module ABI. The next required evidence remains the matching build-time `.config.set` or authenticated GL.iNet SDK/build provenance. Preserve the strict ABI guard; do not force-install or publish an unverified package.


### 2026-12-04 — Firmware package inventory import attempt (run #51)

- Run 47308635317 / job 144957978905 reached the configuration step after source preparation succeeded.
- The first genuine blocking error was the archive extraction command: it requested TAR members named exactly `CONTROL` and `root`, but the supplied vendor archive stores them beneath a versioned top-level directory. This was a workflow path assumption, not a compiler or driver failure.
- The run's log also reported a Kconfig recursive-dependency diagnostic for `PACKAGE_dnsmasq_full_nftset` / `PACKAGE_nftables-json`; OpenWrt continued through configuration generation, and the terminal failure was the subsequent TAR extraction command.
- Corrected the workflow to verify the known firmware archive SHA-256, extract its complete directory tree, locate `CONTROL` and the root SquashFS image by filename, validate the board ID, then unpack the rootfs and import installed opkg selections.
- Added the workflow archive path fix in commit e5541b5dd6e89dc5c36f2cc515dca854463cdcfd. Run #52 (47309387165) was started from that commit; source preparation is in progress at the time of this log update.
- The strict router ABI gate remains unchanged. No kernel ABI was calculated in run #51, no driver compilation occurred, and no package was produced.
