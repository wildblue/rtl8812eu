# ABI reconstruction findings — 2026-12-08

## Required target

- Router: GL.iNet GL-AR300M NAND, ath79/nand, MIPS 24Kc big-endian.
- Firmware base: OpenWrt 22.03.4, source revision `38ccc4768719c4a5f67e04383a299e17b6b825cb`.
- Kernel: `5.10.176`.
- Required kernel package: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`.
- Required ABI: `bcd3946ab03a646ea54610bdb622252d`.
- Captured runtime kernel configuration: `configs/gl-ar300m-nand-kernel.config`.

## Latest authoritative full build evidence

Run [#73](https://github.com/wildblue/rtl8812eu/actions/runs/48035792185), commit `b4f3e81a29488462d3d85814731b4b763c960fd8`, completed on 2026-12-08. It compiled the kernel and stopped at the strict ABI comparison. Driver compile and package verification were correctly skipped.

Diagnostic artifact: [gl-ar300m-kernel-abi-diagnostics, artifact 16160716416](https://github.com/wildblue/rtl8812eu/actions/runs/48035792185/artifacts/16160716416).

Independent recomputation from the artifact's actual `.config.set` confirms:
- 8,063 lines.
- 2,019 active `=y` / `=m` entries.
- Sorted-active MD5: `9d1155fa43593e4e80624b5d3e9933b3`.
- Expected ABI: `bcd3946ab03a646ea54610bdb622252d`.

The artifact's final normalized kernel `.config` has 5,183 symbols / 1,892 active entries, versus the captured router runtime `.config` at 5,185 / 1,894. Only three final-config value differences were reported: compiler identification, `CONFIG_NF_CONNTRACK_CHAIN_EVENTS`, and `CONFIG_SHORTCUT_FE`. Those final-config differences are not a substitute for the ABI input comparison.

## Critical distinction and missing evidence

OpenWrt calculates this kernel ABI from sorted active entries in the pre-Kconfig merged `.config.set`, not from `/proc/config.gz`, the captured runtime `.config`, or the final normalized kernel `.config`.

The captured router configuration is a final runtime configuration. It does **not** contain the exact pre-normalization `.config.set` that was hashed by the original firmware build. Comparing its active-entry hash (`833b9943aad3be9dfd630b4e35b359ee`) with the router ABI would be a category error.

Run #73 provides the CI-side `.config.set`, but no original-router-side `.config.set` was present in the artifact. Therefore the exact target hash cannot currently be reconstructed from the captured runtime config alone.

## Decisions

1. Keep the ABI gate unchanged. No fallback to kernel release-only matching, no forced dependency installation, and no fabricated ABI.
2. Do not blindly add the three final-config differences to fragments. Two router-only options were already present in CI's `.config.set`; the compiler text does not explain active-symbol hash divergence.
3. Treat the next work as source-input reconstruction, not another blind kernel rebuild.
4. Obtain the original firmware build's exact `.config.set` or reproduce its complete build inputs: exact GL builder profile and `diffconfig`, immutable GL feed revisions, kernel-config fragments, package metadata/selection state, and OpenWrt merge scripts.
5. Compare the candidate and original `.config.set` as sorted active symbol/value sets, then compute the hash locally before spending another full compile.
6. If the original pre-Kconfig input cannot be recovered, report that limitation explicitly; do not claim exact reproduction.

## Next actions

- Check whether the 4.3.31 release bundle or its builder artifacts preserve `.config.set`, `.config.target`, `.config.override`, or the top-level `.config`.
- Pin feed revisions to the release build timestamp only when supported by package/version evidence; the older 4.3.6 manifest is corroboration, not proof of the 4.3.31 feed lock.
- Generate a concise diff report that separates symbol additions, removals, and value changes between the original and candidate ABI inputs.
- Only then run the expensive kernel build and preserve the exact ABI inputs as artifacts.

## Evidence integrity

Run #73 also confirmed the workflow cached the completed host/toolchain/kernel build after the ABI guard failed. That cache is reusable build work, not evidence that the kernel ABI is correct.
