# Development handoff — GL-AR300M NAND

_Last verified: 2026-12-05 (Europe/Berlin)_

## Current status

**NOT VERIFIED — no compatible IPK exists yet.** The latest inspected CI run #67 failed the strict ABI gate: generated `9d1155fa43593e4e80624b5d3e9933b3`, expected `bcd3946ab03a646ea54610bdb622252d`. Driver compilation and package checks were correctly skipped.

## Authoritative target

| Property | Required value |
|---|---|
| Device | GL.iNet GL-AR300M NAND |
| SoC | Qualcomm Atheros QCA9533 |
| Firmware | GL.iNet 4.3.31 release1-484 |
| OpenWrt base | 22.03.4, revision r20123-38ccc47687 |
| Target | ath79/nand |
| Kernel | 5.10.176 |
| Architecture | mips_24kc |
| Required kernel package | 5.10.176-1-bcd3946ab03a646ea54610bdb622252d |
| Required ABI | bcd3946ab03a646ea54610bdb622252d |

## ABI investigation

OpenWrt computes the kernel ABI from the pre-normalization `.config.set`, using sorted active `y/m` entries. The router's `/proc/config.gz` and saved final kernel `.config` are not substitutes and cannot reconstruct the original input from its MD5.

The inspected 19.07/Linux 4.14 and older Linux 3.18 SDK trees are not ABI references for this target. The missing evidence remains the exact GL.iNet 22.03.4 / Linux 5.10.176 vendor build output, especially `linux-5.10.176/.config.set`.

## New local tools and guide

- [Tool usage and installation](tools/README.md)
- [ABI calculator](tools/owrt-abi)
- [Recursive config candidate finder](tools/owrt-config-find)
- [External build guide PDF](external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf)

The PDF was supplied in the repository's documentation and has been moved unchanged into `docs/external/`. Its text has not yet been extracted in this session, so no build steps from it have been treated as verified or executed. Review the guide before changing the workflow or attempting its vendor build procedure.

## Build acceptance contract

A package is accepted only when CI completes and the IPK dependency is exactly `kernel (=5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`, architecture is `mips_24kc`, the module is ELF32 MIPS big-endian, vermagic matches kernel 5.10.176 and the build, the embedded module matches the inspected module, and the downloaded artifact is checked.

## Operating boundaries

- Work only on `ci/gl-ar300m-nand`.
- Do not alter router firmware or install anything on the router.
- Never bypass ABI/dependency checks or use force-install flags.
- Do not merge, tag, or publish a release.
- Do not claim compatibility until every acceptance check passes.

See [INDEX.md](INDEX.md) for navigation and [build-log.md](build-log.md) for run history.
