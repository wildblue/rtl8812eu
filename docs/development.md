# RTL8812EU OpenWrt development status

_Last updated: 2026-12-02 (UTC)_

## Project goal

Produce a verified, installable OpenWrt kernel-module package (`.ipk`) for the Realtek RTL8812EU USB Wi-Fi adapter, initially targeting the GL.iNet GL-AR300M NAND router. Work for this target is being isolated on the `ci/gl-ar300m-nand` branch.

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

These values are target constraints, not evidence that a package has successfully built or installed.

## Work completed and verified in the repository

### CI branch and latest known commit

- Working branch: `ci/gl-ar300m-nand`
- Latest known relevant commit: `79ee40ab8f2de16bb461bc7f9205a6cc686d63f2`
- Commit message: `Fix ath79 MIPS big-endian byte order`
- Commit timestamp: `2026-12-01T22:32:48Z`

The commit changes the build to account for the ath79 MIPS big-endian target:
- Changes the workflow's ELF endianness expectation to big-endian.
- Records `Endianness: big-endian` in the build information.
- Uses the architecture-specific `<asm/byteorder.h>` header in place of `<linux/byteorder.h>`.
- Changes the compile define from `CONFIG_LITTLE_ENDIAN` to `CONFIG_BIG_ENDIAN`.

### Workflow inspected

Workflow file: `.github/workflows/build-gl-ar300m-nand.yml`

The workflow on the CI branch was inspected. It is configured for:
- Manual `workflow_dispatch` runs and pushes to `ci/gl-ar300m-nand` affecting the workflow, package, or include paths.
- Ubuntu 22.04 runner with a 180-minute job timeout.
- OpenWrt 22.03.4 / the specified GL-AR300M NAND target.
- Pinned OpenWrt and GL infrastructure-builder revisions.
- Kernel-only target configuration plus `CONFIG_PACKAGE_kmod-rtl8812eu=m`.
- Building tools, toolchain, kernel and the RTL8812EU package.
- Checking the generated package's kernel dependency, MIPS architecture, big-endian ELF format, and kernel vermagic (expected to start with `5.10.176`).
- Uploading the `.ipk`, module `.ko`, and `build-info.txt` as the `rtl8812eu-gl-ar300m-nand` artifact only after the checks pass.

## Current status — not yet verified successful

**There is currently no verified successful build or installable artifact recorded here.**

The latest known commit was confirmed to exist, but the available GitHub integration's commit-workflow-runs lookup returned no runs for that commit. That lookup is limited to pull-request-triggered runs and therefore does not establish whether the push-triggered CI workflow ran. The latest failed push-triggered run and its job logs could not be identified through the currently exposed GitHub actions.

Do not infer success from a commit existing, a workflow being present, or a run being queued. Do not report a build as successful until the actual run completes and the expected artifact and validation checks are confirmed.

## Next actions

1. Obtain the exact URL (or run ID) of the latest failed workflow run from the repository's Actions page:
   https://github.com/wildblue/rtl8812eu/actions
2. Retrieve that run's jobs and complete logs; identify the first genuine failure rather than treating later cascading errors as root causes.
3. Fix the issue on `ci/gl-ar300m-nand` only, keeping the target kernel and package ABI constraints intact.
4. Re-run the workflow and inspect the resulting logs.
5. Verify the artifact exists and contains the expected `.ipk`, `.ko`, and build information. Check package architecture, kernel dependency/ABI, ELF endianness, and vermagic against the target.
6. Only then report a successful build. Do not merge to the default branch, change router firmware, or claim installation/testing on hardware unless explicitly authorized and actually completed.

## Repository access and permissions

Development actions must be performed only through the permissions actually granted to the connected GitHub integration or another explicitly authorized GitHub session. The existence of this document does not grant permissions. Full repository administration, workflow execution, secrets management, or other privileged rights cannot be assumed; they depend on the GitHub account/token authorization and repository settings. If an operation is denied, report the exact permission blocker instead of claiming full access.

## Important operating rule

Keep this work on `ci/gl-ar300m-nand`. Preserve the target-specific pins and checks. Record each meaningful code change, commit, workflow run, failure cause, and verified artifact here so that subsequent work can resume from evidence rather than assumptions.
