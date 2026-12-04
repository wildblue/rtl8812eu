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
| GL.iNet firmware | 4.3.31 |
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
- Runs #52 ([47309387165](https://github.com/wildblue/rtl8812eu/actions/runs/47309387165)) and #53 ([47309444453](https://github.com/wildblue/rtl8812eu/actions/runs/47309444453), job `144960729600`, commit `6269dc2026de5750096ee41b1f97e75fee9aec50`) both failed in configuration step 5.
- In both runs, source preparation passed; firmware archive SHA-256 and board identity checks passed; nested `CONTROL` and `root` files were found. `unsquashfs` extracted ordinary files but returned exit code 2 because the unprivileged runner could not create `/dev/console`. Package inventory import and all build stages after extraction were skipped.
- The Kconfig recursive-dependency diagnostic for `PACKAGE_dnsmasq_full_nftset` / `PACKAGE_nftables-json` and missing-feed/core-package override warnings were non-terminal; `make defconfig` completed before extraction.
- The diagnostic artifact step found no files because the kernel build had not started.
- Run #54 (`47311907668`, commit `20f9315b652a4a0463272e6f94c7d7176038666a`) failed because Ubuntu 22.04 `unsquashfs -help` does not advertise `-no-dev`. Commit `30cc3c126de97ae1228f372d44335a06df71a6f1` changed extraction to `sudo unsquashfs -f` into runner-temp and restored ownership. Run #55 (`47314475808`) has now passed the full configuration/extraction/import step 5 and is restoring the build cache. Run #56 (`47314806229`) tests the same fix plus the in-workflow status notifier; dependency installation is in progress.

## 5. Immediate next engineering action

Monitor runs #55 and #56. Step 5 passing in #55 confirms privileged extraction, status-file discovery, package inventory import, and `make defconfig` all completed. Next confirm kernel compilation and compare generated ABI against `bcd3946ab03a646ea54610bdb622252d`; #56 additionally verifies that the final notifier step posts to issue #1.

Do not change the ABI gate or start speculative kernel-config edits until the workflow reaches the kernel build again. After that, inspect the generated ABI and compare it with `bcd3946ab03a646ea54610bdb622252d`.

## 6. Build and verification contract

Workflow: [`.github/workflows/build-gl-ar300m-nand.yml`](../.github/workflows/build-gl-ar300m-nand.yml)

Pinned build inputs:
- OpenWrt source revision: `38ccc4768719c4a5f67e04383a299e17b6b825cb`
- GL infrastructure builder revision: `54419b12e8cc08116ab8c3138e93de00ccd2afe9`
- Firmware archive: `tmp/ar300m-4.3.31_release1-484-1124-1795455077.tar`
- Expected firmware archive SHA-256: `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b`

Relevant inputs:
- `configs/gl-ar300m-nand-kernel.config` — complete captured Linux kernel `.config` supplied for the target (Linux/MIPS 5.10.176, ath79, 32-bit big-endian); provenance and use policy are in [`configs/README.md`](../configs/README.md).

**Important configuration distinction:** this is a Linux kernel `.config`, not the OpenWrt top-level firmware/package `.config`. The workflow previously appended it to the latter; that incorrect operation has been removed. CI does not yet apply the captured file in the kernel build directory. Treat it as the authoritative captured reference until a proper kernel-level integration and ABI verification step is implemented. The exact ABI gate remains mandatory.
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
