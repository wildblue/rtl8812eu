# GL-AR300M NAND build log

_Last updated: 2026-12-02 (UTC)_

This is the chronological engineering log for `ci/gl-ar300m-nand`. A run is marked successful only after the workflow and uploaded package artifact have been inspected. Run IDs and outcomes below are limited to evidence recorded in the repository/session; unconfirmed runs are explicitly marked.

## Target and success criteria

- GL.iNet GL-AR300M NAND, QCA9533
- OpenWrt 22.03.4, revision `r20123-38ccc47687`
- `ath79/nand`, `mips_24kc`, big-endian MIPS
- Linux `5.10.176`
- Expected kernel package ABI: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`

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

## Current state

**No successful RTL8812EU build is verified. No installable IPK artifact is verified.**

Latest completed run: #26, ID 46931466590, job 143641008636, commit aa8dece51a172288651c18980e1f753cbf1b609b. The complete job log confirms that the OpenWrt host tools, MIPS toolchain, kernel compile, cache save, and mac80211/cfg80211 backports build passed. The corrected file path $(KERNEL_BUILD_DIR)/symvers/mac80211.symvers existed, so the path fix from run #25 was valid.

Run #26's first genuine failure was the symbol preflight for regulatory_set_wiphy_regd_sync_rtnl. That legacy 5.10 API symbol is absent from the 5.15.92 backports Module.symvers. The RTL8812EU compiler and MODPOST were not invoked; all ABI/ELF/vermagic steps and artifact upload were skipped.

The API mismatch is now addressed in commit e685ef0b597c2e64f2e3a6073f157af3eefdab9e: the Makefile verifies and pre-includes the staged backports autoconf/cfg80211 headers, changes the target-specific regulatory call to regulatory_set_wiphy_regd_sync() with wiphy locking, and checks/imports that matching symbol from the merged backports symvers file.

Push-triggered run #27, ID 46935389080, job 143655526083, is testing that change. At the latest inspection (2026-12-02 19:02:52 Europe/Berlin), setup, checkout and dependencies had passed; matching source preparation was in progress. Driver compile/MODPOST and all final checks remain pending.

Run #25 uploaded no artifacts; run #26 also failed before package compilation and uploaded no artifacts. Do not claim a successful build or IPK until a later workflow passes and its actual artifact is downloaded and inspected.

## Session/tooling limitation

The connected GitHub integration can list Actions runs and retrieve complete logs for known job IDs. Pushes to the package Makefile path trigger this workflow automatically. Always verify run status and artifact contents rather than assuming a push succeeded.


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

### Run 27 — staged backports header/API fix under test

- Run ID: 46935389080; tested commit: e685ef0b597c2e64f2e3a6073f157af3eefdab9e; job ID: 143655526083.
- Trigger: confirmed push event to ci/gl-ar300m-nand.
- Started: 2026-12-02 18:01:43 UTC (19:01:43 Europe/Berlin).
- At 2026-12-02 19:06:27 Europe/Berlin, steps 1–6 had passed through cache restore; host tools and the MIPS toolchain were in progress. Package configuration, host/toolchain/kernel compilation, RTL8812EU compile/MODPOST, ABI checks, and artifact upload were pending.
- Next: retrieve the complete log after completion; verify the new symbol preflight and actual header selection; inspect the first C compiler/MODPOST result; continue through ABI, MIPS big-endian ELF, vermagic, and downloaded IPK inspection.
- No successful build or IPK is claimed.
