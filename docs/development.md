# Development handoff — GL-AR300M NAND RTL8812EU

_Last verified: 2026-12-08 (Europe/Berlin)_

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
| A — ABI reconstruction | [#3](https://github.com/wildblue/rtl8812eu/issues/3), `ci/gl-ar300m-nand` | Latest authoritative full OpenWrt run #73 completed and failed at the strict ABI guard: generated `9d1155fa43593e4e80624b5d3e9933b3`, expected `bcd3946ab03a646ea54610bdb622252d`. No driver compile or IPK verification occurred. | Inspect the next run's corrected `.config.set` report; identify why the generated ABI input diverges before starting another expensive kernel build. |
| B — Vendor SDK | [#4](https://github.com/wildblue/rtl8812eu/issues/4), `work/vendor-sdk` | Two SDK runs (#15/#16) are active. The pinned SDK archive is verified and the exact OpenWrt `package/kernel/mac80211` recipe (backports 5.15.92-1) is staged. Actionlint passes on the workflow. | After current runs finish, clear stale package metadata, disable inherited all-kmods selections, select only cfg80211/RTL8812EU, and verify `mac80211.symvers`. |
| C — Driver/source audit | [#5](https://github.com/wildblue/rtl8812eu/issues/5) | Read-only audit; no speculative source patch. | Continue checking Linux 5.10 API compatibility, USB IDs and runtime assumptions; change source only with evidence. |
| D — Artifact verifier | [#7](https://github.com/wildblue/rtl8812eu/issues/7), `work/package-verification` | 11 tests pass. Draft [PR #8](https://github.com/wildblue/rtl8812eu/pull/8) adds strict IPK/module verification; no real IPK has been tested yet. | Keep the verifier isolated; wire it into the authoritative build after review and once a real candidate IPK exists. |

## 3. Current technical findings

### Full OpenWrt path (A)
- Run #73 ([48035792185](https://github.com/wildblue/rtl8812eu/actions/runs/48035792185)) completed kernel compilation but failed the strict ABI check: generated `9d1155fa43593e4e80624b5d3e9933b3`, expected `bcd3946ab03a646ea54610bdb622252d`. The failure is at `Compile the matching OpenWrt kernel`; driver/package steps were not reached. The final normalized kernel `.config` differs from the captured router config in only three entries (compiler text, `CONFIG_NF_CONNTRACK_CHAIN_EVENTS`, `CONFIG_SHORTCUT_FE`), but those three display differences do not explain the much broader `.config.set` hash mismatch by themselves.
- Its final normalized kernel config is close to the router capture, but that does not prove ABI equality: OpenWrt hashes sorted active `=y/m` entries from `.config.set`, not the final normalized `.config`.
- The corrected diagnostics now compare the actual ABI input and report symbol/value differences. Run #73 is a cold-cache build intended to seed the revised cache and produce the clearer report.
- The two router-only options `CONFIG_NF_CONNTRACK_CHAIN_EVENTS=y` and `CONFIG_SHORTCUT_FE=y` already appear in CI's pre-normalization `.config.set`; re-adding them is not a justified fix.

### Vendor SDK path (B)
- The checksum-pinned GL.iNet AR300M SDK 4.3.6 archive has SHA-256 `bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9`. Its public glbuilder manifest declares the same kernel ABI and `base-files` revision string as the target, making it a strong candidate, but it is not proven identical to the 4.3.31 build after later vendor updates.
- The SDK omits `package/kernel/mac80211`; the workflow now stages that recipe and patches from the exact OpenWrt source revision above (backports `5.15.92-1`).
- The stripped SDK references private GL.iNet feed servers unavailable to the runner. Its pre-generated `tmp/.config-package.in` conflicts with the injected cfg80211 recipe (`bool` vs `tristate`), and inherited package selections fan out into many unrelated kmod builds.
- Next correction: regenerate package metadata after staging the recipe, remove inherited `CONFIG_PACKAGE_*` / all-kmods selections, explicitly select only `kmod-cfg80211` and RTL8812EU, and omit cfg80211's optional userspace runtime dependencies from the temporary symvers-only recipe. Do not bypass MODPOST or fabricate symbols.
- Public GL SDK repository documentation lists its ath79 SDK as OpenWrt 19.07.7, so it is not a replacement for this 22.03.4 / 5.10.176 target.

### Artifact verifier path (D)
- Draft PR #8 contains the independent IPK parser and tests for package identity, ABI dependency, ELF class/machine/endianness, vermagic and embedded-module identity.
- It has passed 11 unit tests in [run 48038108313](https://github.com/wildblue/rtl8812eu/actions/runs/48038108313). It has not yet verified a real driver IPK.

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
