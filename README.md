# wb8812xx — Realtek USB WLAN driver packaging

This repository keeps the RTL8812AU and RTL8812EU driver sources on separate upstream-reference branches and maintains packaging, CI, verification, and release distribution on `main`.

## Driver source branches

These branches are source references. Packaging workflows check them out read-only; do not put packaging changes into the upstream source branches.

- [RTL8812AU source](https://github.com/wildblue/wb8812xx/tree/rtl8812au-svpcom) — upstream reference: [svpcom/rtl8812au](https://github.com/svpcom/rtl8812au)
- [RTL8812EU source](https://github.com/wildblue/wb8812xx/tree/rtl8812eu-svpcom) — upstream reference: [svpcom/rtl8812eu](https://github.com/svpcom/rtl8812eu)
- [RTL8812EU future development branch](https://github.com/wildblue/wb8812xx/tree/rtl8812eu) — reserved placeholder; no upstream source attached.
- [RTL8812CU future development branch](https://github.com/wildblue/wb8812xx/tree/rtl8812cu) — reserved placeholder; no upstream source attached.

## Debian 12 and Ubuntu packages

The Debian workflow builds DKMS source packages for both drivers:

- Workflow: [Build and publish Debian DKMS packages](.github/workflows/build-debian-dkms.yml)
- Package format: `.deb`
- Debian package architecture: `all` (source package; not a precompiled x86-64 kernel module)
- CI compile targets: Ubuntu 22.04 kernel headers and Debian 12 kernel headers
- Distribution folder: [releases/RTL8812xx/x86-amd64/DEB](releases/RTL8812xx/x86-amd64/DEB)
- Versioned complete source archives and SHA-256 manifests: [releases/RTL8812xx/sources](releases/RTL8812xx/sources)

Each package installs the driver source under `/usr/src` and registers it with DKMS. DKMS compiles a kernel module for the local kernel. A matching `linux-headers-<kernel-version>` package is required for every kernel that should build the driver. A successful package build alone is not evidence that every kernel version is supported; CI compilation results are the compatibility evidence.

GitHub Releases use namespaced tags containing the driver, upstream DKMS version, and source commit. The source branch itself is never modified by packaging or release automation.

Packaging policy and the Debian 12 RTL8812EU compatibility patch are documented in [packaging/README.md](packaging/README.md). The EU patch is applied only to the staged `.deb` source tree; the upstream source branch and published pristine source archive are unchanged.

## OpenWrt / GL.iNet GL-AR300M NAND

The OpenWrt package work remains separate on [`ci/gl-ar300m-nand`](https://github.com/wildblue/wb8812xx/tree/ci/gl-ar300m-nand).

- Firmware: GL.iNet 4.3.31 / OpenWrt 22.03.4
- Target: `ath79/nand`
- Kernel: `5.10.176`
- Package architecture: `mips_24kc`
- Required kernel package ABI: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`
- Intended distribution folder for verified IPKs: [releases/RTL8812xx/mips_24kc](releases/RTL8812xx/mips_24kc)

**Current MIPS status:** run [#116](https://github.com/wildblue/wb8812xx/actions/runs/48580584718) is still in progress at the time of this update. The earlier vendor-SDK run [#72](https://github.com/wildblue/wb8812xx/actions/runs/48576676893) failed final package verification because the declared `kmod-cfg80211` dependency did not match the provider version expected by the workflow. No IPK is approved for installation or publication until run #116 completes and its artifact passes independent checks.

The router package is not considered installable until its kernel dependency, module ELF architecture/endian, vermagic, module ownership, and package contents all pass strict checks against the router ABI. Never use forced dependency or architecture overrides.

## Repository layout and workflow ownership

- `main`: packaging workflows, release automation, documentation, and published distribution files.
- `rtl8812au-svpcom`, `rtl8812eu-svpcom`: upstream source references.
- `ci/gl-ar300m-nand`: OpenWrt GL-AR300M NAND build and verification work.
- `releases/RTL8812xx`: validated packages and versioned source archives only.

## Development documentation

The GL-AR300M technical handoff and supporting documentation are retained on the OpenWrt development branch:

- [Documentation index](https://github.com/wildblue/wb8812xx/blob/ci/gl-ar300m-nand/docs/INDEX.md)
- [Development handoff](https://github.com/wildblue/wb8812xx/blob/ci/gl-ar300m-nand/docs/development.md)
- [Build log](https://github.com/wildblue/wb8812xx/blob/ci/gl-ar300m-nand/docs/build-log.md)
- [Captured GL-AR300M kernel configuration](https://github.com/wildblue/wb8812xx/blob/ci/gl-ar300m-nand/configs/gl-ar300m-nand-kernel.config)
