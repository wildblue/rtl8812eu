# RTL8812EU driver — GL-AR300M NAND development

This repository contains the Realtek RTL8812EU/RTL8822EU Linux driver and the OpenWrt package work for the GL.iNet GL-AR300M NAND.

## Start here

**Development documentation index:** [docs/INDEX.md](docs/INDEX.md)

For a new AI/developer session, read only these files first, in order:

1. [Session start and current handoff](docs/development.md)
2. [Documentation index and reading rules](docs/INDEX.md)
3. The specific build/package source or workflow relevant to the next action

Do not load the archived logs or historical handoffs by default. They are retained for evidence and recovery, not as current instructions.

## Current development target

- Device: GL.iNet GL-AR300M NAND
- Firmware: GL.iNet 4.3.31, OpenWrt 22.03.4
- Target: `ath79/nand`
- Kernel: `5.10.176`
- Package architecture: `mips_24kc`
- Required kernel package ABI: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`

The package is **not yet verified or installable on the target**. Never install or describe an artifact as compatible unless its exact kernel dependency and module checks match the router.

## Target kernel configuration

The complete captured Linux kernel configuration is maintained at [configs/gl-ar300m-nand-kernel.config](configs/gl-ar300m-nand-kernel.config). Its provenance, architecture checks, and current CI integration status are documented in [configs/README.md](configs/README.md). This is a kernel-level `.config`, not an OpenWrt top-level package configuration fragment. CI must not concatenate it into the firmware `.config`.

## Developer tools and external build guide

- [OpenWrt helper tools](docs/tools/README.md) — Termux/Linux ABI calculator and recursive config finder.
- [ABI calculator](docs/tools/owrt-abi)
- [Configuration candidate finder](docs/tools/owrt-config-find)
- [External OpenWrt 22.03.4 build guide (PDF)](docs/external/OpenWrt_22.03.4_GL-AR300M_rtl8812eu_Build_Guide.pdf) — upstream reference only; its ABI differs from the GL.iNet firmware ABI. See the [technical review](docs/development.md#8-helper-tools-and-external-build-guide).

## Scope and safety

All active development for this target stays on branch `ci/gl-ar300m-nand`. Do not change router firmware, force-install packages, merge the branch, or publish a release unless the repository owner explicitly authorizes it.

## Driver background

The upstream driver feature and hardware notes are preserved in [the driver reference](docs/archive/upstream-driver-readme.md). The archive contains upstream-oriented usage material; it is not the current OpenWrt build handoff.
