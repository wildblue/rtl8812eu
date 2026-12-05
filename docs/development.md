# Development handoff — GL-AR300M NAND

_Last verified: 2026-12-05 (Europe/Berlin)_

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

The required ABI comes from the running router's installed kernel package metadata. Kernel version, architecture, final `.config`, or vermagic alone do not prove package compatibility.

## 4. Current state

**Status: NOT VERIFIED — no compatible IPK exists yet.**

- Runs #66 and #67 fixed the profile-path scripting error. Run #67 ([47465731597](https://github.com/wildblue/rtl8812eu/actions/runs/47465731597), commit `595aabdefc5baabb26fabbe01cd1446d6edbaddd`) completed host tools, MIPS toolchain, and kernel compilation, then failed at the strict ABI gate: generated `9d1155fa43593e4e80624b5d3e9933b3`, expected `bcd3946ab03a646ea54610bdb622252d`. Driver compilation and package checks were correctly skipped.
- Run #67 artifact [15910865449](https://github.com/wildblue/rtl8812eu/actions/runs/47465731597/artifacts/15910865449) was downloaded and inspected. Its `.config.set` contains 8,063 symbols / 2,019 active `y/m` entries; recomputing OpenWrt's sorted-active MD5 reproduces `9d1155fa43593e4e80624b5d3e9933b3` exactly.
- The final Kconfig-normalized Linux `.config` differs from the router's captured `/proc/config.gz` export in only three entries: compiler text, `CONFIG_NF_CONNTRACK_CHAIN_EVENTS`, and `CONFIG_SHORTCUT_FE`. The two router-only options are present in CI's pre-normalization `.config.set`/override inputs but are absent from the final normalized config. This near-match is useful, but it does **not** prove that the ABI hash input matches.
- **Critical distinction:** pinned OpenWrt 22.03.4 `include/kernel-defaults.mk` calculates `.vermagic` from `grep '=[ym]' .config.set | LC_ALL=C sort | mkhash md5`. It hashes the pre-Kconfig `.config.set`, not the final Linux `.config`. The router's `config.gz` and `configs/gl-ar300m-nand-kernel.config` are runtime/final kernel configs; they cannot be substituted for or reverse-engineered into the original `.config.set` from its MD5.
- The SDKs inspected on 2026-12-05 are not suitable ABI references: `~/glinet/sdk/sdk/1907/ath79` is an OpenWrt 19.07.7 SDK with Linux 4.14.221; `~/glinet/openwrt-cc_sdk` is an older Linux 3.18 tree and has no matching kernel build output. Neither contains the required 5.10.176 `.config.set`.
- **Next engineering action: obtain or reproduce the matching GL.iNet 22.03.4 / Linux 5.10.176 vendor build output**, specifically `build_dir/target-mips_24kc_musl/linux-ath79_nand/linux-5.10.176/.config.set` from the exact firmware build (ideally also its `.config.target`, `.config.override`, `.config`, and `.vermagic`). Then compare the vendor and CI active entries to identify the exact provenance of the hash difference. Do not make another speculative Kconfig change or weaken the ABI gate before this comparison.
- Previously tested package-selection corrections remain: commits `1dbedf7` and `22b994f` exclude the WireGuard selections from kernel configuration and remove `CONFIG_ALL_KMODS=y`; restoring the vendor `glinet_ar300m.yml` profile and removing only its private feed declaration did not resolve the ABI mismatch.
- No actual vendor-build `.config.set` has been supplied or found in the inspected SDKs. The router's `config.gz`, `config.tar.gz`, and installed kernel package metadata are not that file.

## 5. Build and verification contract

Workflow: [`.github/workflows/build-gl-ar300m-nand.yml`](../.github/workflows/build-gl-ar300m-nand.yml)

Pinned build inputs:
- OpenWrt source revision: `38ccc4768719c4a5f67e04383a299e17b6b825cb`
- GL infrastructure builder revision: `54419b12e8cc08116ab8c3138e93de00ccd2afe9`
- Firmware archive: `tmp/ar300m-4.3.31_release1-484-1124-1795455077.tar`
- Expected firmware archive SHA-256: `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b`

Relevant inputs:
- `configs/gl-ar300m-nand-kernel.config` — complete captured Linux kernel `.config` supplied for the target; it is not the build-time `.config.set`.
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

## 6. Operating boundaries

- Work only on `ci/gl-ar300m-nand`.
- Do not alter router firmware or install anything on the router.
- Never use `--force-depends` or `--force-architecture`.
- Do not merge, tag, or publish a release.
- Do not claim a package is ready until the verification contract above passes.
- Do not ask the user to decide routine engineering details. Ask only when authorization or a genuinely user-specific decision is required.

## 7. Where details belong

See [INDEX.md](INDEX.md) for the documentation map. [build-log.md](build-log.md) contains the chronological run ledger. The full former development notes and task schedule are retained under [archive/](archive/).


## 8. Helper tools and external build guide

- [Termux/Linux tool installation and usage](tools/README.md)
- [ABI calculator](tools/owrt-abi) — calculates the sorted active-entry MD5 and compares it with the router's reference ABI.
- [Configuration candidate finder](tools/owrt-config-find) — recursively ranks likely configuration files by name, size, Kconfig symbol count, and ath79/MIPS indicators.
- [External GL-AR300M build guide (PDF)](external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf) — moved unchanged from the top-level docs folder on 2026-12-05.

The PDF is present in the repository, but its text could not be extracted in this session. Its build procedure has therefore **not** been independently reviewed or executed. Do not treat compilation as attempted or successful based on this documentation move alone. Once the guide is available as readable text, compare its source revision, feeds, profile, kernel config generation, and build commands with the pinned target before running the procedure.
