# Development handoff — GL-AR300M NAND

_Last verified: 2026-12-04 (Europe/Berlin)_

> This is the current operational source of truth for a new development session. Keep it short. Put chronological evidence in the build log or archive, not here.

## 1. Session startup — read this first

1. Confirm the working branch is `ci/gl-ar300m-nand`. Never work on another branch for this task.
2. Inspect the latest GitHub Actions run for this branch before making build changes. Retrieve all job-step summaries and the complete log once the run has finished.
3. Identify the **first terminal/blocking error**. Separate it from warnings that the build continued past.
4. Read only the relevant workflow, package recipe, config fragment, or helper script for that failure.
5. Make the smallest evidence-based correction, commit it to this branch, and verify the resulting Actions run.
6. Update this handoff only when the current state or next action changes. Put detailed chronology in [build-log.md](build-log.md).

**Context-window discipline:** Do not read the archive by default. Do not paste complete historical logs into session context. Use the index, this handoff, the latest run summary, and only the relevant log excerpt. Retrieve an archived record only when a specific historical comparison or evidence is needed. Summarize findings in a few durable bullets with run ID, commit, first failure, and next action.

## 2. Build-status notification loop

- GitHub Actions completion events are mirrored to the public repository issue [#1 — automated build status feed](https://github.com/wildblue/rtl8812eu/issues/1).
- The build workflow `.github/workflows/build-gl-ar300m-nand.yml` has an `if: always()` reporting step. It uses the Actions API to collect the final run and failed-step details, then posts success/failure, commit, run URL, and failed step(s) to issue #1 using the built-in `GITHUB_TOKEN`. It runs on the development branch itself; no default-branch merge, personal token, or extra secret is required.
- ChatGPT has no inbound GitHub webhook endpoint in this setup. Therefore GitHub cannot directly wake this chat on each webhook. A ChatGPT scheduled task checks the feed and Actions run history daily at approximately 08:00 Europe/Berlin and notifies this conversation when it finds a new completed run. On an active build session, inspect Actions directly rather than waiting for that daily check.
- The issue is a durable event log; the automation is the bridge into this conversation. The notifier/automation loop must never replace full job-log inspection or the strict ABI acceptance gate.

## 3. Authoritative target — do not infer or change

| Property | Required value |
|---|---|
| Device | GL.iNet GL-AR300M NAND |
| SoC | Qualcomm Atheros QCA9533 |
| GL.iNet firmware | 4.3.31 (`release1-484`) |
| Firmware build timestamp | `2026-11-24 01:29:40` (metadata: `20261124012940`) |
| Firmware archive | `ar300m-4.3.31_release1-484-1124-1795455077.tar` |
| Firmware archive SHA-256 | `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b` |
| OpenWrt base | 22.03.4, revision `r20123-38ccc47687` |
| OpenWrt source revision | `38ccc4768719c4a5f67e04383a299e17b6b825cb` |
| Target / subtarget | `ath79/nand` |
| Kernel | `5.10.176` |
| opkg architecture | `mips_24kc` |
| Required kernel package | `5.10.176-1-bcd3946ab03a646ea54610bdb622252d` |
| Required ABI hash | `bcd3946ab03a646ea54610bdb622252d` |

The required ABI comes from the running router's installed kernel package metadata. Kernel version, ELF architecture, or vermagic alone do not prove package compatibility.

## 4. Current state

**Status: NOT VERIFIED — no compatible IPK exists yet.**

- The previous CI artifact from run #33 is **invalid for this router**. It was built against ABI `dfa12458efebcf50327079c65701d158`, while the router requires `bcd3946ab03a646ea54610bdb622252d`. Do not install it or use force flags.
- The current workflow retains a strict equality gate against the required ABI. Do not weaken or remove it.
- The owner supplied the running router's complete final Linux kernel `.config` via `/proc/config.gz`; it is tracked at `configs/gl-ar300m-nand-kernel.config`. The router's `configs.ko` module exposes the `IKCFG_ST` marker, and `modinfo` identifies it as a 5.10.176 module. This confirms that `/proc/config.gz` is the kernel's embedded configuration, not a guessed reconstruction.
- Important distinction: OpenWrt computes the kernel package ABI from enabled `=[ym]` entries in the pre-Kconfig `.config.set`, not from the final normalized `.config` exported through `/proc/config.gz`. The runtime config is authoritative for comparing final Kconfig state, but it is not itself the exact ABI input. See `configs/README.md`.
- Run #59 ([47324841324](https://github.com/wildblue/rtl8812eu/actions/runs/47324841324), commit `5447b04c1084a5c6a7b48bb5ec449c1ffe3bd29a`) completed kernel compilation and diagnostic upload, then failed at the strict ABI gate: generated `6d0055959d5c7570f2f28b14d0a5d9f4`, expected `bcd3946ab03a646ea54610bdb622252d`.
- Run #58 ([47324558699](https://github.com/wildblue/rtl8812eu/actions/runs/47324558699), commit `971bd4aea06a78c873585246f58638f132d54890`) failed with the same ABI. Its `.config.set`, `.config.target`, `.config.override`, and `.vermagic` are byte-for-byte identical to run #59. This proves that the previous incorrect append of the captured kernel config to OpenWrt's top-level package `.config` did not affect the kernel ABI input.
- Both diagnostic artifacts were downloaded and inspected. CI `.config.set` has 7,752 lines and 944 enabled `y`/`m` entries; its SHA-256 is `00c723f41f0cc912008ab3058d87c23d712be65415e7866f5f5c2c426d1af003`. Run #59 artifact: [15837538728](https://api.github.com/repos/wildblue/rtl8812eu/actions/artifacts/15837538728); run #58 artifact: [15839005965](https://api.github.com/repos/wildblue/rtl8812eu/actions/artifacts/15839005965).
- The captured runtime config has 1,894 enabled `y`/`m` entries; its sorted-active MD5 is `833b9943aad3be9dfd630b4e35b359ee`. Do not compare this directly with the required ABI: it hashes the final `.config`, while OpenWrt hashes `.config.set`.
- The incorrect top-level append was removed in commit `5447b04c1084a5c6a7b48bb5ec449c1ffe3bd29a`. The captured config is now being integrated through OpenWrt's supported `env/kernel-config` input; run #62 tests this path.
- The pinned GL builder's normal `glinet_ar300m.yml` profile adds a private GitLab SDK feed and selects `kmod-gl-sdk4-hw-info` / `kmod-gl-sdk4-tertf`; the public kernel-only CI profile omits it. Both packages are installed on the router, but later public GL.iNet package recipes show no explicit KCONFIG selections for these modules (their dependencies are already in the firmware inventory). Treat this as a confirmed feed metadata gap, but not as the proven ABI cause. Details are in `configs/README.md`.
- A separate archived GL-AR300M NAND 4.3.6 manifest lists the same kernel package ABI and OpenWrt revision as this router. It corroborates the expected ABI historically, but does not supply the exact 4.3.31 build configuration. The same reference records older pinned feed revisions; the 4.3.31 feed lock is still unknown. See `configs/README.md`.
- Run #60 ([47358414722](https://github.com/wildblue/rtl8812eu/actions/runs/47358414722), commit `cb5bb07900f9a6e471bab693d0ff05243f29527c`) completed kernel compilation and uploaded diagnostic artifact [15855579146](https://github.com/wildblue/rtl8812eu/actions/runs/47358414722/artifacts/15855579146), then failed at the strict ABI gate: generated `6d0055959d5c7570f2f28b14d0a5d9f4`, expected `bcd3946ab03a646ea54610bdb622252d`.
- Run #60's captured final-config comparison found 5,185 router symbols / 1,894 active `y/m` versus 2,681 CI symbols / 906 active `y/m`, with 2,919 value differences. Of these, 998 router-active options were disabled or absent in CI, while only 10 CI-active options were disabled or absent on the router. This points to a broad kernel-module selection difference, not a driver compile issue.
- OpenWrt 22.03 defines `CONFIG_ALL_KMODS` as “Select all kernel module packages by default”. Run #61 ([47363774241](https://github.com/wildblue/rtl8812eu/actions/runs/47363774241), commit `dc77400d94a9591d7d69b624d0da21e08572db95`) tests this hypothesis while preserving the strict ABI gate and includes the top-level OpenWrt `.config` in diagnostics. It was still in progress at the last check.
- Source inspection found the supported kernel-config injection point: OpenWrt 22.03 `include/target.mk` adds `$(TOPDIR)/env/kernel-config` to `LINUX_KCONFIG_LIST` when the file exists. Run #62 ([47364222770](https://github.com/wildblue/rtl8812eu/actions/runs/47364222770), commit `df4ca88e6b05f0efa277a03f87c3665615e65eac`) now copies the captured full router config to `env/kernel-config` after top-level `make defconfig`. The normal package-derived `.config.override` merge remains active, and the exact ABI gate remains unchanged.


## 5. Immediate next engineering action

1. Inspect run #61 ([47363774241](https://github.com/wildblue/rtl8812eu/actions/runs/47363774241)) after completion to determine whether `CONFIG_ALL_KMODS=y` alone closes the ABI gap.
2. Inspect run #62 ([47364222770](https://github.com/wildblue/rtl8812eu/actions/runs/47364222770)), which seeds `env/kernel-config` from the captured router config using OpenWrt's documented-in-source config list hook.
3. Compare `.config.target`, `.config.override`, `.config.set`, final `.config`, and `.vermagic` with the captured reference. Confirm the effect of Kconfig normalization and package overrides; do not assume the hook alone guarantees an exact match.
4. Keep the strict ABI comparison against `bcd3946ab03a646ea54610bdb622252d`. Do not compile/package the driver past the gate or ship an artifact unless exact ABI and package acceptance checks pass.

## 6. Build and verification contract

Workflow: [`.github/workflows/build-gl-ar300m-nand.yml`](../.github/workflows/build-gl-ar300m-nand.yml)

Pinned build inputs:
- OpenWrt source revision: `38ccc4768719c4a5f67e04383a299e17b6b825cb`
- GL infrastructure builder revision: `54419b12e8cc08116ab8c3138e93de00ccd2afe9`
- Firmware archive: `tmp/ar300m-4.3.31_release1-484-1124-1795455077.tar`
- Expected firmware archive SHA-256: `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b`

Relevant inputs:
- `configs/gl-ar300m-nand-kernel.config` — complete captured Linux kernel `.config` supplied for the target (Linux/MIPS 5.10.176, ath79, 32-bit big-endian); provenance and use policy are in [`configs/README.md`](../configs/README.md).

**Important configuration distinction:** this is the final Linux kernel `.config` exported by `/proc/config.gz`, not OpenWrt's pre-Kconfig `.config.set` ABI input and not the OpenWrt top-level firmware/package `.config`. OpenWrt hashes enabled entries in `.config.set` to produce `.vermagic`. Run #62 seeds the kernel Kconfig input through `env/kernel-config`; OpenWrt still merges its package-derived `.config.override` and normalizes the result. The exact ABI match remains to be demonstrated.
- `scripts/import-firmware-package-selections.py` — imports installed package selections from the extracted firmware's opkg status database.
- `package/rtl8812eu/Makefile` — OpenWrt package recipe.

A package is accepted only after all of the following are true:

1. The workflow completes successfully.
2. The IPK control metadata has the exact dependency `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`.
3. Package architecture is `mips_24kc`.
4. The module is ELF32 MIPS big-endian.
5. Module vermagic is for kernel `5.10.176` and the matching build.
6. The IPK's embedded `8812eu.ko` matches the inspected module.
7. The uploaded artifact is downloaded and its contents/checksums are inspected.

Compilation alone, an uploaded artifact, or matching `uname -r` is not sufficient.

## 7. Operating boundaries

- Work only on `ci/gl-ar300m-nand`.
- Do not alter router firmware or install anything on the router.
- Never use `--force-depends` or `--force-architecture`.
- Do not merge, tag, or publish a release.
- Do not claim a package is ready until the verification contract above passes.
- Do not ask the user to decide routine engineering details. Ask only when authorization or a genuinely user-specific decision is required.

## 8. Where details belong

See [INDEX.md](INDEX.md) for the documentation map. [build-log.md](build-log.md) contains only the latest concise run ledger. The full former development notes, task schedule, feedback requests, and chronological build log are retained under [archive/](archive/).
