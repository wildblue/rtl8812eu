# Development handoff — GL-AR300M NAND RTL8812EU

_Last verified: 2026-12-09; branch head `12d3932b9cc8b1602cfcfe9ca982915d0d8512e0`.

> Operational source of truth for the next session. Keep this concise; chronological run evidence belongs in [build-log.md](build-log.md).

## 1. Target and acceptance gate

| Property | Required value |
|---|---|
| Device | GL.iNet GL-AR300M NAND |
| SoC | Qualcomm Atheros QCA9533 |
| Firmware target | 4.3.31 release1-484 |
| Firmware archive | `ar300m-4.3.31_release1-484-1124-1795455077.tar` |
| Firmware archive SHA-256 | `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b` |
| Extracted board identity | `glinet_gl-ar300m-nand` |
| OpenWrt base | 22.03.4, `r20123-38ccc47687` |
| OpenWrt source revision | `38ccc4768719c4a5f67e04383a299e17b6b825cb` |
| Target / subtarget | `ath79/nand` |
| Kernel | `5.10.176` |
| opkg architecture | `mips_24kc` |
| Required kernel package | `5.10.176-1-bcd3946ab03a646ea54610bdb622252d` |
| Required ABI | `bcd3946ab03a646ea54610bdb622252d` |

The firmware archive SHA and `BOARD=glinet_gl-ar300m-nand` were validated by the firmware-extraction workflow (run #52). The required ABI is taken from the router's installed kernel package metadata.

**Status: NOT VERIFIED — no compatible RTL8812EU IPK exists yet.** Never relax the ABI gate or use `--force-depends` / `--force-architecture`.

A package is accepted only when all checks pass:
1. Exact IPK dependency: `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`.
2. Architecture `mips_24kc`.
3. Embedded module is ELF32 MIPS big-endian.
4. Module vermagic matches Linux 5.10.176 and the target build.
5. The module inside the IPK is byte-identical to the inspected module.
6. Artifact is downloaded and its contents/checksums are independently verified.

## 2. Parallel workstreams

See [parallel-development.md](parallel-development.md) for the operating model, task intake, branch ownership and integration gates.

| Path | Issue / branch | Current state | Next independent action |
|---|---|---|---|
| A — ABI reconstruction | [#3](https://github.com/wildblue/rtl8812eu/issues/3), `ci/gl-ar300m-nand` | Run #74 ([48097721695](https://github.com/wildblue/rtl8812eu/actions/runs/48097721695)) failed at kernel compilation after toolchain success; ABI diagnostic upload and cache save succeeded. Two duplicate full builds on the same commit are now active: #84 ([48175231891](https://github.com/wildblue/rtl8812eu/actions/runs/48175231891)) and #93 ([48175493927](https://github.com/wildblue/rtl8812eu/actions/runs/48175493927)). Both are still in host-tools/MIPS-toolchain step at last check. | Inspect #74's uploaded ABI diagnostic first. Do not start another full build; compare the two active runs and avoid duplicating work. |
| B — Vendor SDK | [#4](https://github.com/wildblue/rtl8812eu/issues/4), `work/vendor-sdk` | SDK build run #32 ([48175748851](https://github.com/wildblue/rtl8812eu/actions/runs/48175748851)) is active. Probe runs #125/#126 ([48176641004](https://github.com/wildblue/rtl8812eu/actions/runs/48176641004), [48176775628](https://github.com/wildblue/rtl8812eu/actions/runs/48176775628)) failed on commit `60db4259…`; exact terminal cause not yet recorded in this handoff. | Inspect run #32 after completion and inspect the probe failure logs before changing the SDK recipe. |
| C — Driver/source audit | [#5](https://github.com/wildblue/rtl8812eu/issues/5) | Read-only audit; no speculative source patch. | Continue checking Linux 5.10 API compatibility, USB IDs and runtime assumptions; change source only with evidence. |
| D — Artifact verifier | [#7](https://github.com/wildblue/rtl8812eu/issues/7), `work/package-verification` | Draft [PR #8](https://github.com/wildblue/rtl8812eu/pull/8) adds strict IPK/module verification; 11 unit tests passed previously. No real IPK has been tested. | Keep verifier isolated; integrate after review and once a real candidate IPK exists. |

## 3. Current technical findings

### Full OpenWrt path (A)
- Current branch head: `224ddf33b4fb66ccf5b0aca84d00c91a36e75c12`, commit message “Capture feed commit provenance and key build cache by feed state” (2026-12-08 15:46:39Z).
- Latest completed full build: run #74 ([48097721695](https://github.com/wildblue/rtl8812eu/actions/runs/48097721695)) passed checkout, dependency installation, source preparation, configuration, feed-revision capture, cache restore, host tools/toolchain and kernel compilation setup; the kernel compile step failed. ABI diagnostics uploaded and cache save succeeded; driver compile, verification and package upload were skipped. The exact generated ABI and symbol delta must be read from its diagnostic artifact/log before diagnosing the failure.
- Two full builds for the same branch head are concurrently active: run #84 ([48175231891](https://github.com/wildblue/rtl8812eu/actions/runs/48175231891)) and run #93 ([48175493927](https://github.com/wildblue/rtl8812eu/actions/runs/48175493927)). At last inspection both were still in “Build OpenWrt host tools and MIPS toolchain”; kernel compilation had not started. This duplicates expensive work and must not be repeated.
- Recent workflow change records resolved feed commit provenance and keys the build cache by feed state. Run #74 shows cache restore and cache save steps succeeded, but does not prove ABI compatibility.
- The strict acceptance ABI remains `bcd3946ab03a646ea54610bdb622252d`. Do not infer the run #74 hash from earlier runs; inspect its own diagnostics.

### Vendor SDK path (B)
- The checksum-pinned GL.iNet AR300M SDK 4.3.6 archive has SHA-256 `bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9`. Its public glbuilder manifest declares the same kernel ABI and `base-files` revision string as the target, making it a strong candidate, but it is not proven identical to the 4.3.31 build after later vendor updates.
- The SDK omits `package/kernel/mac80211`; the workflow now stages that recipe and patches from the exact OpenWrt source revision above (backports `5.15.92-1`).
- The stripped SDK references private GL.iNet feed servers unavailable to the runner. Its pre-generated `tmp/.config-package.in` conflicts with the injected cfg80211 recipe (`bool` vs `tristate`), and inherited package selections fan out into many unrelated kmod builds.
- Next correction: regenerate package metadata after staging the recipe, remove inherited `CONFIG_PACKAGE_*` / all-kmods selections, explicitly select only `kmod-cfg80211` and RTL8812EU, and omit cfg80211's optional userspace runtime dependencies from the temporary symvers-only recipe. Do not bypass MODPOST or fabricate symbols.
- Public GL SDK repository documentation lists its ath79 SDK as OpenWrt 19.07.7, so it is not a replacement for this 22.03.4 / 5.10.176 target.

### Artifact verifier path (D)
- Draft PR #8 contains the independent IPK parser and tests for package identity, ABI dependency, ELF class/machine/endianness, vermagic and embedded-module identity.
- It previously passed 11 unit tests in [run 48038108313](https://github.com/wildblue/rtl8812eu/actions/runs/48038108313). It has not yet verified a real driver IPK.


### E — ABI forensic reconstruction (created 2026-12-09)
- Added `scripts/analyze-kernel-abi.py` to reproduce OpenWrt's sorted-active-`.config.set` MD5 and produce CSV/JSON difference reports. It optionally attributes differences to `.config.target` and `.config.override`.
- Added `.github/workflows/analyze-gl-ar300m-abi.yml`, which runs after the full GL-AR300M workflow and analyzes its diagnostics artifact; it can also be manually dispatched with an existing run ID. It does not compile a kernel or relax the ABI gate.
- Added `.github/workflows/validate-abi-analysis.yml` for Python smoke tests and actionlint, plus `docs/abi-reconstruction.md`.
- Inspected existing run #74 artifact [16187943747](https://github.com/wildblue/rtl8812eu/actions/runs/48097721695/artifacts/16187943747): generated ABI is `9d1155fa43593e4e80624b5d3e9933b3`; CI `.config.set` has 2,019 active entries. Against final normalized CI `.config`, 132 active entries do not survive normalization. Of those, 110 appear active in `.config.target` and 24 in `.config.override` (overlap possible).
- This is a source-tracing lead, not proof that those entries should be removed. OpenWrt computes vermagic from `.config.set` before final Kconfig normalization. Next: map the differing symbols to the pinned Linux 5.10.176 Kconfig definitions and exact generic/ath79 config fragments and package-override generator.
- Latest analyzer validation workflow run is pending: [run #5](https://github.com/wildblue/rtl8812eu/actions/runs/48237226079). Earlier validation runs were cancelled by rapid follow-up commits; the corrected validator is now on the branch and should be checked to completion.

## 4. Build and repository references

- Authoritative full build: [build-gl-ar300m-nand.yml](../.github/workflows/build-gl-ar300m-nand.yml)
- Vendor SDK build: [build-glinet-sdk-rtl8812eu.yml](../.github/workflows/build-glinet-sdk-rtl8812eu.yml)
- Vendor workflow syntax validation: [validate-vendor-workflow.yml](../.github/workflows/validate-vendor-workflow.yml)
- Firmware package importer: [import-firmware-package-selections.py](../scripts/import-firmware-package-selections.py)
- Driver package recipe: [package/rtl8812eu/Makefile](../package/rtl8812eu/Makefile)
- Build event feed: [issue #1](https://github.com/wildblue/rtl8812eu/issues/1)
- Task tracker: issues [#3](https://github.com/wildblue/rtl8812eu/issues/3), [#4](https://github.com/wildblue/rtl8812eu/issues/4), [#5](https://github.com/wildblue/rtl8812eu/issues/5), [#7](https://github.com/wildblue/rtl8812eu/issues/7)
- Chronological evidence: [build-log.md](build-log.md)
- Documentation map: [INDEX.md](INDEX.md)

## 5. Operating boundaries

- Keep A on `ci/gl-ar300m-nand`; keep independent experiments on their documented workstream branches.
- Run separate workstreams concurrently, but integrate shared build inputs serially and review one focused PR at a time.
- Use one active expensive run per workflow/branch; batch changes and avoid redundant cold builds.
- No router installation, firmware change, merge to the default branch, tag or release without explicit owner approval.
- Do not claim a package is ready until every acceptance check in section 1 passes.
- Do not ask the owner to decide routine engineering details; ask only when authorization or a genuinely user-specific decision is required.

## 6. Session startup

1. Read this handoff and [parallel-development.md](parallel-development.md).
2. Inspect active workstream issues and the latest Actions run/job-step summaries on each active branch.
3. Identify the first terminal failure, not a warning the build continued past.
4. Work on a path that does not depend on the active compile.
5. When a run completes, inspect its full log and artifacts, then update the owning issue and [build-log.md](build-log.md).


### ABI analysis trigger repair — 2026-12-09
- Root cause of the fast analysis failure: on a push event, `github.event.workflow_run.id` and `inputs.run_id` are empty. The artifact download step did not use the existing-run fallback ID, so `actions/download-artifact` returned `Not Found`.
- Fixed every run-ID reference and set the manual dispatch default to existing diagnostic run `48097721695`.
- Successful analysis run #2: https://github.com/wildblue/rtl8812eu/actions/runs/48239233831
- Forensic artifact: https://github.com/wildblue/rtl8812eu/actions/runs/48239233831/artifacts/16253663834
- Corrected report: CI .config.set hash `9d1155fa43593e4e80624b5d3e9933b3`; expected router ABI `bcd3946ab03a646ea54610bdb622252d`; 134 active config differences; no single differing symbol toggled toward runtime config reproduces the expected hash. See `docs/abi-reconstruction.md`.
- The separate validator workflow is still failing with no job records exposed by the Actions API; investigate its workflow-level validation/configuration separately. The ABI-analysis workflow itself now completes successfully.


### Latest local SDK investigation — 2026-12-09
- The checksum-verified AR300M SDK 4.3.6 archive is `sdk-ar300m-4.3.6.tar.xz` (SHA-256 `bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9`). It contains an ath79-nand OpenWrt SDK and a prebuilt MIPS kernel tree at `build_dir/target-mips_24kc_musl/linux-ath79_nand/linux-5.10.176`; kernel release is `5.10.176`.
- Confirmed config fragments: `target/linux/generic/config-5.10`, `target/linux/ath79/config-5.10`, `target/linux/ath79/generic/config-default`, and `target/linux/ath79/nand/config-default`. The NAND fragment is present and relevant; it enables NAND/UBI/UBIFS options. Do not omit it from config reconstruction.
- The SDK archive contains final kernel `.config`, `Module.symvers` and generated Kconfig metadata, but the searched archive contains no original `.config.set`, `.config.target`, `.config.override` or `.vermagic`. Its final `.config` active-symbol hash is `72655cf9d3962c317a81d9758682ef9c`; this is **not** the ABI hash because it is not `.config.set`.
- The glbuilder checkout currently selects AR750 (`CONFIG_GL_MODEL_ar750=y`), so its top-level model config must not be mistaken for AR300M. The AR300M manifest does declare the required kernel package `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. The glbuilder repository is a wrapper; its `sdk/compile` path prepares package SDK content rather than rebuilding the router kernel.
- Detailed evidence and next steps: [sdk-4.3.6-inspection.md](sdk-4.3.6-inspection.md) and [abi-reconstruction.md](abi-reconstruction.md).
- The fragment-vs-final-config diagnostic is still running on the Termux device. Await its output before drawing conclusions about fragment entries dropped or changed by Kconfig. No source config or ABI gate has been changed.


## Session update — 2026-12-09 (GitHub Actions and vendor SDK)

- Current branch head checked: `12d3932b9cc8b1602cfcfe9ca982915d0d8512e0` (`docs: log SDK 4.3.6 inspection findings`). Repository: `wildblue/rtl8812eu`; active branch: `ci/gl-ar300m-nand`.
- The current `.github/workflows/build-glinet-sdk-rtl8812eu.yml` includes a feed-file normalizer that removes the recursive `src-include defaults feeds.conf.default` line and identical duplicate feed declarations while failing on conflicting definitions. This workflow revision has **not** yet been executed; the latest repository commits since the last vendor build were documentation/forensics updates, so do not claim the normalizer has passed in CI.
- Latest actual vendor driver build remains workflow run [#9](https://github.com/wildblue/rtl8812eu/actions/runs/47616130949), commit `46116925df8c09938c3ab5d14d4163f17d45cc7a`. SDK checksum verification, extraction, kernel 5.10.176 discovery, and compilation of the RTL8812EU C objects succeeded. The terminal failure was MODPOST: cfg80211 symbols such as `cfg80211_external_auth_request`, `cfg80211_rx_mgmt_khz`, `cfg80211_mgmt_tx_status`, `wiphy_new_nm`, and `wiphy_register` were unresolved. No IPK was produced.
- The run's SDK report found 11,620 lines in the vendor kernel `Module.symvers` and no mac80211/backports development files in `staging_dir`. This points to missing OpenWrt wireless backports build inputs/symbol data, not a C compiler or MIPS toolchain failure.
- The feed normalizer is not a substitute for the wireless-symbol fix. Next: inspect the exact OpenWrt 22.03.4 `package/kernel/mac80211` recipe and backports patches for the vendor SDK's Linux 5.10.176 baseline; stage the matching source/build metadata into the SDK package build; ensure cfg80211/mac80211 are built and their real `Module.symvers` are supplied to dependent module MODPOST. Never suppress MODPOST, add fabricated exports, or weaken the router ABI gate.
- Re-run the vendor workflow only after this source/symbol integration is implemented. Keep the acceptance gate unchanged: IPK kernel dependency must equal `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`, architecture `mips_24kc`, and the embedded module must pass MIPS big-endian ELF and 5.10.176 vermagic checks.
