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

- Run #63 exposed a package-selection regression: the import helper declared WireGuard exclusions but still wrote both excluded packages into the OpenWrt top-level `.config`; the workflow also retained `CONFIG_ALL_KMODS=y`, which selected every kernel-module package.
- Corrected in commits [`1dbedf7`](https://github.com/wildblue/rtl8812eu/commit/1dbedf7f80f33fb7470369cdb6c4f0f8479e48a2) (apply the WireGuard exclusions when writing selections) and [`22b994f`](https://github.com/wildblue/rtl8812eu/commit/22b994f1df03cb7b5adfa2253eac294a699494f3) (remove `CONFIG_ALL_KMODS=y`). The installed package inventory remains complete; only the two conflicting selections are excluded from kernel configuration.
- Run #65 ([47428657948](https://github.com/wildblue/rtl8812eu/actions/runs/47428657948)) completed and still failed the strict ABI gate: CI generated `9d1155fa43593e4e80624b5d3e9933b3`, expected `bcd3946ab03a646ea54610bdb622252d`. The final normalized kernel config differs from the router capture only in compiler text and two router-only symbols, but those two symbols are already present in `.config.set`; they do not explain the hash mismatch.
- Follow-up comparison of the #62 and #65 diagnostic artifacts shows their `.config.set` active entries are identical except for five WireGuard-related lines (`CONFIG_CRYPTO_LIB_CHACHA`, `CONFIG_CRYPTO_LIB_CHACHA20POLY1305`, `CONFIG_CRYPTO_LIB_CURVE25519`, `CONFIG_CRYPTO_LIB_POLY1305`, and `CONFIG_WIREGUARD`). This confirms the all-kmods test contributed only those five extra selections; it did not otherwise move the ABI toward the router hash.
- The current CI profile had replaced the vendor's `profiles/glinet_ar300m.yml` with an empty profile. That also discarded its package list and `diffconfig`; importing installed opkg packages is not necessarily equivalent to the original build profile. Workflow commits `ff235e6` and `595aabd` now preserve that vendor profile and remove only its private GitLab feed declaration. **This is an unverified corrective test, not a confirmed ABI fix.** The connector commit did not create an Actions run; manually dispatch the workflow on `ci/gl-ar300m-nand` to validate it.
- Run #65's `.config.set` has 2,019 active `y/m` entries, while the normalized kernel `.config` has 1,892. 131 active pre-normalization entries are discarded by Kconfig (including foreign-architecture symbols); because `.config.set` is the ABI hash input, these entries must be traced rather than ignored. See [build-log.md](build-log.md#run-65--abi-input-still-differs-after-package-selection-cleanup) and artifact [15894760549](https://github.com/wildblue/rtl8812eu/actions/runs/47428657948/artifacts/15894760549).


- The strict ABI requirement remains `bcd3946ab03a646ea54610bdb622252d`; no force-install or bypass is permitted.
- Latest completed run #67 ([47465731597](https://github.com/wildblue/rtl8812eu/actions/runs/47465731597), commit `595aabdefc5baabb26fabbe01cd1446d6edbaddd`) reached the ABI gate after successfully restoring the vendor GL-AR300M profile, preparing configuration, and building the host tools/MIPS toolchain. It still generated `9d1155fa43593e4e80624b5d3e9933b3` instead of required `bcd3946ab03a646ea54610bdb622252d`; driver compilation and package verification were skipped. Run #66's preceding profile-path scripting error was fixed by #67.
- Run #62 steps 1–7 passed, step 8 failed at the ABI guard, step 9 diagnostics upload passed, steps 10–13 were skipped, and step 14's GitHub issue #1 notifier passed.
- Run #62 diagnostic artifact [15858746143](https://github.com/wildblue/rtl8812eu/actions/runs/47364222770/artifacts/15858746143), SHA-256 `028b684c16ffbcdb35a4288bbc7769fcd4afc7b84bf5e942632d5dc3e48ef6f8`, was downloaded and inspected.
- The artifact's `.config.set` contains 8,063 symbols and 2,024 enabled `y/m` entries. Recomputing `grep '=[ym]' .config.set | LC_ALL=C sort | md5sum` reproduces `28ce3a6392b66ef6d74fb85cccceda50` exactly.
- **New diagnosis from run #62 artifact:** the 14 final kernel-config deltas are now explained more narrowly. The firmware package inventory includes both `kmod-wireguard` and `wireguard-tools`; OpenWrt 22.03.4's `wireguard-tools` package explicitly depends on `kmod-wireguard`. Selecting those packages produces `.config.override` entries for `CONFIG_CRYPTO_LIB_CHACHA=m`, `CONFIG_CRYPTO_LIB_CHACHA20POLY1305=m`, `CONFIG_CRYPTO_LIB_CURVE25519=m`, `CONFIG_CRYPTO_LIB_POLY1305=m`, and `CONFIG_WIREGUARD=m`, while the owner-captured router kernel config explicitly has these set to `n`. This is a real provenance conflict, not a compiler warning. The inventory is retained as evidence, but these two package selections must not override the captured kernel config for this external-module build. The ABI gate remains unchanged.
- The final normalized kernel config comparison is now close: router 5,185 symbols / 1,894 active `y/m`; CI 5,187 / 1,902; 14 differing or missing values remain. The deltas are compiler text, crypto/ChaCha/Poly1305/Curve25519 options, WireGuard options, and router-only `CONFIG_NF_CONNTRACK_CHAIN_EVENTS=y` / `CONFIG_SHORTCUT_FE=y`.
- Important correction: the compiler string in the final CI `.config` says `r19160+1016-7ea2f3d6e2`, but `.config.set`—the actual ABI hash input—records the expected router revision string `r20123-38ccc47687`. The compiler text discrepancy is therefore not itself an enabled-symbol input to the ABI hash. Trace why final normalization rewrites it, but prioritize enabled-symbol differences.
- `.config.override` explicitly enables generic ChaCha libraries and WireGuard while `.config.target` disables some corresponding selections. Trace the package-derived overrides and kernel Kconfig dependencies before making any correction. Do not blindly force symbols.
- Run #61 ([47363774241](https://github.com/wildblue/rtl8812eu/actions/runs/47363774241)) also completed and failed at the strict ABI gate; the `CONFIG_ALL_KMODS=y`-only hypothesis did not solve the mismatch. Run #60's broad config delta is documented in [build-log.md](build-log.md).
- The owner supplied a `fw_printenv` snapshot from the same router. It is documented separately in [hardware/gl-ar300m-uboot-environment.md](hardware/gl-ar300m-uboot-environment.md); it is bootloader reference material only and does not alter kernel ABI requirements.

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
