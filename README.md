# RTL8812EU driver — GL-AR300M NAND development

This repository contains the Realtek RTL8812EU/RTL8822EU Linux driver and OpenWrt package work for the GL.iNet GL-AR300M NAND.

## Start here

**[Documentation index](docs/INDEX.md)**

For a new development session, read [the current handoff](docs/development.md), then the [documentation index](docs/INDEX.md).

## Current target

- Device: GL.iNet GL-AR300M NAND (QCA9533)
- Firmware: GL.iNet 4.3.31, OpenWrt 22.03.4
- Target: ath79/nand; kernel 5.10.176
- Architecture: mips_24kc
- Required kernel ABI: `bcd3946ab03a646ea54610bdb622252d`

**The package is not yet verified or installable on the target.** Do not install or describe an artifact as compatible unless its exact kernel dependency and module checks match the router.

## Developer tools and external guide

- [OpenWrt helper tools](docs/tools/README.md) — ABI hash calculator and recursive config candidate finder for Termux/Linux.
- [ABI calculator](docs/tools/owrt-abi)
- [Configuration candidate finder](docs/tools/owrt-config-find)
- [External GL-AR300M build guide (PDF)](docs/external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf)

## Scope and safety

All active development for this target stays on branch `ci/gl-ar300m-nand`. Do not change router firmware, force-install packages, merge the branch, or publish a release without explicit authorization.
