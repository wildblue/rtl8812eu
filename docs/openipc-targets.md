# OpenIPC legacy target profiles

_Status: static configuration audit, 2026-12-10. Firmware source pin: `OpenIPC/firmware@461779fdb537c2e29b4046f4a540b0639d38f8f0`._

This document records two real OpenIPC Buildroot targets relevant to the project hardware and the older-kernel requirement. These are configuration-level findings; neither target has yet been cross-built with Devourer or tested with a USB radio.

## Build system baseline

At the audited firmware commit, the top-level OpenIPC Makefile pins Buildroot `2024.02.10`. The external toolchain archive is selected by SoC family and host architecture:

- Fullhan: `toolchain/toolchain.fullhan-fh8852v200`
- SigmaStar Infinity6E: `toolchain/toolchain.sigmastar-infinity6e`
- The toolchain host suffix is empty for x86_64-hosted compilers and `-aarch64` for the published AArch64-hosted toolchains.

The actual compiler version and C++ standard-library feature set are **not stated in the defconfigs**. They must be read from the downloaded toolchain archive (for example, with the prefixed `g++ --version` and a compile/link probe for `std::span`).

## Fullhan FH8852V200

Sources:
- [Buildroot defconfig](https://github.com/OpenIPC/firmware/blob/461779fdb537c2e29b4046f4a540b0639d38f8f0/br-ext-chip-fullhan/configs/fh8852v200_lite_defconfig) — blob `07d1a3a92153180499d1187d6984565147bddbf8`
- [Kernel config](https://github.com/OpenIPC/firmware/blob/461779fdb537c2e29b4046f4a540b0639d38f8f0/br-ext-chip-fullhan/board/fh8852v200/fh8852v200.generic.config) — blob `89c92dc1a5d97dc48e4c6ce09dc9abea98eead97`

| Property | Audited configuration |
|---|---|
| SoC | Fullhan FH8852V200 |
| CPU | ARM1176JZF-S, ARMv6 |
| ABI | ARM EABI; external prefix `arm-openipc-linux-musleabi` |
| libc | musl |
| Toolchain kernel headers | 4.9 |
| Camera kernel config | Linux 4.9.129 |
| C++ toolchain | Enabled; C++20 support not yet proven |
| USB host | DWC2 host support enabled; `CONFIG_USB_DWC2=m` |
| USB EHCI/OHCI | EHCI and OHCI host-controller drivers are not enabled in this config |
| Buildroot package libusb | Not selected by this defconfig or the common OpenIPC fragment |

This is the project's **first legacy cross-build target**: it is a real older ARMv6 camera profile, and it directly represents the FH8852V200 hardware family. Its DWC2 host controller is configured as a module, so runtime validation must also confirm that the module is present, loaded, and operating in host mode on the actual board.

## SigmaStar SSC338Q / Infinity6E

Sources:
- [Buildroot defconfig](https://github.com/OpenIPC/firmware/blob/461779fdb537c2e29b4046f4a540b0639d38f8f0/br-ext-chip-sigmastar/configs/ssc338q_lite_defconfig) — blob `b45c1666935387c66b7b8a57cb4fbd4a1a8ff24a`
- [Kernel config](https://github.com/OpenIPC/firmware/blob/461779fdb537c2e29b4046f4a540b0639d38f8f0/br-ext-chip-sigmastar/board/infinity6e/infinity6e-ssc012b.config) — blob `cae9bd1de2aa7f4b8e4b3665ee213d4884e77d74`

| Property | Audited configuration |
|---|---|
| SoC | SigmaStar SSC338Q, Infinity6E |
| CPU | ARM Cortex-A7 |
| ABI | ARM hard-float / NEON VFPv4; external prefix `arm-openipc-linux-gnueabihf` |
| libc | glibc |
| Toolchain kernel headers | 4.9 |
| Camera kernel config | Linux 4.9.84 |
| C++ toolchain | Enabled; C++20 support not yet proven |
| USB host | EHCI host controller enabled (`CONFIG_USB_EHCI_HCD=y`) |
| USB DWC2 | Not enabled in this config |
| Buildroot package libusb | Not selected by this defconfig or the common OpenIPC fragment |

This is a second, distinct ABI target. A binary built for the Fullhan musl/ARMv6 toolchain is not interchangeable with the SSC338Q glibc/hard-float toolchain output.

## Consequences for Devourer

The audited Devourer source requires C++20 and libusb-1.0. Its public packet type uses `std::span`, confirming that C++20 is not merely an optional compiler flag. Both camera profiles enable C++, but that is not proof of C++20 compiler **and** runtime-library support.

The two defconfigs do not select Buildroot's libusb package, and the common OpenIPC fragment does not add it. The eventual wb8812xx OpenIPC package must therefore declare and build the libusb dependency explicitly rather than assuming it exists in the stock image.

The kernel configuration contains USB host support on both targets, but that is only a static prerequisite. It does not prove that the camera's physical connector is wired for host mode, has adequate power, or exposes a working usbfs/libusb path at runtime.

## Next verification gates

1. Download the exact x86_64-hosted toolchain archives for both SoC families and record compiler, libstdc++, libc and linker versions.
2. Compile and link a minimal C++20 `std::span` probe for each target.
3. Build libusb for each target and inspect its dynamic dependencies.
4. Cross-compile a minimal Devourer subset, first for FH8852V200 ARMv6/musl, then SSC338Q ARMv7/glibc.
5. Check the actual board's USB host controller, host role, usbfs mount, permissions and power before attempting adapter enumeration.
6. Only then attempt device open/claim and monitor RX. Raw TX remains a separate later acceptance gate.

No camera kernel upgrade is required for these tests. The intended first experiment is userspace radio operation against the existing vendor kernels.
