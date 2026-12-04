# GL-AR300M NAND kernel configuration

## Authoritative captured configuration

- File: [gl-ar300m-nand-kernel.config](gl-ar300m-nand-kernel.config)
- Type: complete Linux kernel Kconfig `.config`, not an OpenWrt top-level `.config` fragment.
- Kernel: Linux/MIPS `5.10.176`
- Target platform: `CONFIG_ATH79=y`
- CPU mode: 32-bit, big-endian MIPS
- Toolchain recorded in the file: OpenWrt GCC 11.2.0, revision `r20123-38ccc47687`
- Git blob SHA: `8fea76380d25a31fbe971e1450a75f23d4d77f02`
- Size: 6,661 lines (172,294 characters)

This is the kernel configuration supplied by the project owner and committed as the target-firmware reference. Preserve it as the original captured evidence; do not silently regenerate, trim, or replace it with a fragment.

## How to use it

The file belongs to the **Linux kernel build configuration**, not the OpenWrt firmware/package configuration. Do not append it to the OpenWrt top-level `.config`; that file controls target and package selections. The CI workflow previously did exactly that, which was incorrect, and now explicitly avoids doing so.

The current workflow has **not yet applied this captured configuration to the kernel build**. A separate, deliberate integration step is required in the Linux kernel build directory, followed by Kconfig normalization against the pinned OpenWrt 22.03.4 kernel source. Until that is implemented and verified, treat this file as the authoritative captured reference, not proof that CI is building with an identical effective kernel configuration.

## Compatibility and ABI cautions

- The configuration header and key architecture symbols are consistent with the target's Linux 5.10.176 MIPS/ath79 environment.
- Its presence alone does not prove that the pinned source tree accepts every symbol unchanged or that the resulting kernel package ABI matches the router.
- The router's required ABI remains `bcd3946ab03a646ea54610bdb622252d`. The CI equality check must remain strict.
- In particular, do not infer ABI compatibility from kernel release, compiler version, architecture, or vermagic alone. Verify the generated `.vermagic` against the exact required ABI.
- Changes to this file must trigger review of the kernel-config integration and ABI diagnostics. Never weaken the ABI gate to make a build pass.
