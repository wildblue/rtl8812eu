# RTL8812EU OpenWrt development status

_Last updated: 2026-12-02 (UTC)_

## Project goal

Produce a verified, installable OpenWrt kernel-module package (`.ipk`) for the Realtek RTL8812EU USB Wi-Fi adapter, initially targeting the GL.iNet GL-AR300M NAND router. Work for this target is isolated on the `ci/gl-ar300m-nand` branch.

## Target device and build environment

The target details supplied from the router are:

- Device: GL.iNet GL-AR300M NAND
- OpenWrt: 22.03.4, revision `r20123-38ccc47687`
- Target/subtarget: `ath79/nand`
- SoC: Qualcomm Atheros QCA9533
- CPU/package architecture: `mips_24kc`
- Kernel: `5.10.176`
- Expected kernel package ABI/version: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`
- Root filesystem: squashfs
- Endianness: big-endian, as confirmed by the target kernel build output

These values are target constraints, not evidence that a package has successfully built or installed.

## Work completed

### Earlier byte-order compatibility fixes

The earlier failed builds established:
- Run 13 failed because Linux 5.10 does not provide the driver's included `<linux/byteorder.h>`.
- Run 14 failed after a little-endian-specific replacement conflicted with the MIPS kernel's big-endian byte-order definitions.
- Commit `79ee40ab8f2de16bb461bc7f9205a6cc686d63f2` changed the source preparation to use `<asm/byteorder.h>`, selected `CONFIG_BIG_ENDIAN`, and made the artifact validation expect big-endian MIPS ELF.

### Run 16 — latest fully inspected failure

- Run: [#16](https://github.com/wildblue/rtl8812eu/actions/runs/46760876979)
- Run ID: `46760876979`
- Tested commit: `79ee40ab8f2de16bb461bc7f9205a6cc686d63f2`
- Result: failed during the RTL8812EU module compilation.
- The host tools and MIPS toolchain build step completed. The build reached the driver compile; package verification and artifact upload were skipped.

The first fatal compiler error was:

```
include/rtw_byteorder.h:20:10: error:
#error "Shall be CONFIG_LITTLE_ENDIAN or CONFIG_BIG_ENDIAN, but not both!"
```

Root cause was identified in the pinned driver source's top-level `Makefile`:
- It defaults `CONFIG_PLATFORM_I386_PC = y`.
- The I386 platform block adds `-DCONFIG_LITTLE_ENDIAN`.
- Our OpenWrt package build separately supplies `-DCONFIG_BIG_ENDIAN` for the ath79 MIPS target.
- Both macros therefore reached the driver compile and triggered the explicit guard in `rtw_byteorder.h`.

The earlier byte-order header change was not the cause of this particular failure. The conflict came from the driver's default x86 platform selection.

### Corrective commit for run 16

- Commit: `06cb004b8ff417c9f0a6bea69baa9322e270b750`
- Message: `fix: disable x86 driver defaults for big-endian MIPS`
- File changed: `package/rtl8812eu/Makefile`
- Change: pass `CONFIG_PLATFORM_I386_PC=n` to the external-module make invocation. This overrides the driver's default x86 platform selection, preventing its `CONFIG_LITTLE_ENDIAN` flag from being added while retaining the explicit target `CONFIG_BIG_ENDIAN` flag.

This is a minimal, targeted correction. The push affects a path watched by the CI workflow and should start a new build. Its outcome must still be checked.

## CI workflow and verification requirements

Workflow: `.github/workflows/build-gl-ar300m-nand.yml`

The workflow is configured to:
- Run on manual dispatch and pushes to `ci/gl-ar300m-nand` affecting the workflow, package, or include paths.
- Use Ubuntu 22.04 with a 180-minute job timeout.
- Build against pinned OpenWrt 22.03.4 and GL infrastructure-builder revisions.
- Configure the GL-AR300M NAND kernel and build `kmod-rtl8812eu`.
- Verify the package's kernel dependency, module MIPS architecture, big-endian ELF format, and kernel vermagic.
- Upload the `.ipk`, `8812eu.ko`, and `build-info.txt` as `rtl8812eu-gl-ar300m-nand` only after all checks pass.

A successful compilation alone is not enough. The final artifact must contain the expected files and match the router's kernel ABI.

## Run 17 — corrective build in progress

- Run: [#17](https://github.com/wildblue/rtl8812eu/actions/runs/46828979583)
- Run ID: `46828979583`
- Tested commit: `06cb004b8ff417c9f0a6bea69baa9322e270b750`
- Status at the latest check (2026-12-02, approximately 07:25 UTC): `in_progress`.
- Setup, checkout, dependency installation, OpenWrt source preparation, and GL-AR300M NAND configuration have completed successfully.
- The `Build OpenWrt host tools and MIPS toolchain` step is still running. The driver compile, ABI/module verification, and artifact upload steps are pending.
- The partial log shows the MIPS GCC 11.2.0 toolchain build underway. Some configuration/download and optional documentation diagnostics have appeared, but the job has continued; none has yet been confirmed as the terminating failure.

Run 17 is the first workflow run testing `CONFIG_PLATFORM_I386_PC=n`. No claim can yet be made that this change fixed the module build.

### Run 17 — cfg80211 backport API mismatch

- Run: [#17](https://github.com/wildblue/rtl8812eu/actions/runs/46828979583)
- Run ID: `46828979583`
- Tested commit: `06cb004b8ff417c9f0a6bea69baa9322e270b750`
- Result: failed after the full host-tools/toolchain stage and during module MODPOST.
- The driver compiled all translation units and linked `8812eu.o`; MODPOST then failed on the single undefined symbol `regulatory_set_wiphy_regd_sync_rtnl`.
- The build log confirms that OpenWrt built `cfg80211.ko` from `backports-5.15.92-1`, although the base kernel reports Linux 5.10.176.
- The pinned Realtek source in `os_dep/linux/wifi_regd.c` selects `regulatory_set_wiphy_regd_sync_rtnl()` for kernels older than 5.12 and `regulatory_set_wiphy_regd_sync()` for 5.12+. That test is insufficient for OpenWrt 22.03 because its cfg80211 API comes from 5.15 backports, not the 5.10 base-kernel version.
- Upstream Linux 5.10 does export the older API; this is specifically the OpenWrt backports API mismatch, not a MIPS/endian failure.

### Corrective commit for run 17

- Commit: `bfa16a0a6e7dd49b02540c6fbf5064bb083d3252`
- Message: `fix: use OpenWrt backported cfg80211 regulatory API`
- File changed: `package/rtl8812eu/Makefile`
- Build preparation now patches the pinned driver source to use the backported `regulatory_set_wiphy_regd_sync()` API and brackets the call with `wiphy_lock()/wiphy_unlock()`, as required by the newer API. The patch asserts that the expected source block occurs exactly once and checks that the resulting source contains the new API and lock calls.
- This is target-specific to the OpenWrt 22.03 build using cfg80211 backports 5.15.92. It does not alter the upstream driver source or other targets.
- The push should trigger run 18. Verify the actual run status and logs; do not assume the trigger succeeded.

## Current status — not yet successful

Run 17 has failed. The next build must verify the cfg80211 backport API correction from commit `bfa16a0a6e7dd49b02540c6fbf5064bb083d3252`. No verified IPK exists yet.

**No verified successful build or installable IPK exists yet.** Run 16's endian-macro conflict has a targeted correction committed on the CI branch, and run 17 is actively testing it. The latest observed state is an in-progress toolchain build, not a successful package build.

Run 15 (`46756195567`, old commit `86971a5609acedb93218437eae8e4a1e6eea1e64`) is an older build using the obsolete little-endian configuration; do not base further fixes on that run.

## Next actions

1. Continue monitoring run 17 until it completes or fails.
2. Inspect the complete job log. If it fails, identify the first genuine fatal error, distinguish it from non-fatal toolchain warnings, and make the smallest correction on `ci/gl-ar300m-nand` only.
3. Let each package/workflow change trigger a fresh push build; do not create duplicate runs while a relevant build is already active.
4. Once compilation succeeds, verify all of the following from the actual output:
   - package filename is a `kmod-rtl8812eu_*.ipk`;
   - package control metadata depends on the exact expected kernel package ABI/version;
   - module is `8812eu.ko`;
   - ELF machine is MIPS and ELF endianness is big-endian;
   - vermagic starts with `5.10.176`;
   - package architecture/dependencies match the OpenWrt target;
   - uploaded artifact `rtl8812eu-gl-ar300m-nand` contains the IPK, matching module, and build metadata.
5. Report success only after the workflow completes successfully and its artifact is actually inspected.

Do not merge to the default branch, publish a release, change router firmware, or claim installation/testing on hardware unless explicitly authorized and actually completed.

## Repository access and permissions

Use only the permissions actually granted to the connected GitHub integration or another explicitly authorized GitHub session. This document does not grant permissions. Full repository administration, workflow execution, secrets management, or other privileged rights cannot be assumed; they depend on GitHub authorization and repository settings. If an operation is denied, report the exact permission blocker instead of claiming full access.

## Important operating rule

Keep this work on `ci/gl-ar300m-nand`. Preserve the target-specific source and ABI pins. Record each meaningful code change, commit, workflow run, failure cause, and verified artifact here so subsequent work resumes from evidence rather than assumptions.
