# Upstream source baseline

_Last checked: 2026-12-10. These are audit pins, not vendored source copies._

The repository's upstream references are immutable from this project's point of view. Re-check the upstream branch and record a new pin when updating an audit; do not silently move a reference branch.

| Project | Branch | Audited commit | Role |
|---|---|---|---|
| [OpenIPC/devourer](https://github.com/OpenIPC/devourer) | `master` | `ae18ffe12653ba88b12427f1c162c457606a4bef` | Primary userspace USB radio candidate |
| [lwfinger/rtw88](https://github.com/lwfinger/rtw88) | `master` | `f1dd7c3a5b87478ab23c3dbb1f8f0d6b82f3f71c` | Wi-Fi 5 mac80211 backport candidate |
| [morrownr/rtw89](https://github.com/morrownr/rtw89) | `main` | `f2ce66eda6277e5505d5914a8a08454440518702` | Wi-Fi 6/7 mac80211 backport candidate |
| [svpcom/wfb-ng](https://github.com/svpcom/wfb-ng) | `master` | `da907f3e3234d25050ac9e2ea97d5ba305488016` | Video/telemetry transport integration target |
| [OpenIPC/firmware](https://github.com/OpenIPC/firmware) | `master` | `461779fdb537c2e29b4046f4a540b0639d38f8f0` | OpenIPC Buildroot integration and target definitions |

## Audit observations at these pins

### OpenIPC Devourer

- Repository README identifies GPL-2.0.
- README describes a userspace library using libusb for raw monitor RX and packet injection.
- Build uses CMake 3.15+, C++20 and libusb-1.0.
- Its README's hardware table includes RTL8812AU, RTL8812EU, RTL8812BU/RTL8822BU, RTL8812CU/RTL8822CU, newer Realtek Wi-Fi 6 parts and optional MediaTek backends.
- The table distinguishes measured results from unbenchmarked variants and documents hardware-specific limitations. Preserve those distinctions.
- The README instructs the caller to own libusb initialization, device opening, kernel-driver detach and interface claim. The radio object must be destroyed before tearing down the libusb handle/context.
- `src/IRadio.h` defines a common radio interface. RX uses a callback with a parsed `Packet`; `Packet::Data` carries the 802.11 MPDU and `RxAtrib` carries parsed radio metadata. `send_packet` accepts radiotap + MPDU.
- The library API is not itself a Linux `wlanX` monitor interface. WFB-NG integration must be designed and measured.

#### Devourer vendor-reference submodules at the pinned commit

The Devourer tree contains gitlinks under `reference/`. These are exact submodule commit pins in the Devourer tree, not branches we have imported into wb8812xx.

| Devourer path | Upstream configured in `.gitmodules` | Pinned gitlink |
|---|---|---|
| `reference/8821cu` | [morrownr/8821cu-20210916](https://github.com/morrownr/8821cu-20210916) | `7f63a9da2e8ed83403f6f9209e9b1628a37b38ef4` |
| `reference/mt76` | [openwrt/mt76](https://github.com/openwrt/mt76) | `be5ce7910521492d4a2e4ce7ee3843680a46c047` |
| `reference/rtl8733bu-20230626` | [libc0607/rtl8733bu-20230626](https://github.com/libc0607/rtl8733bu-20230626) | `9e5f6845b4e3393207720fc1886668bc80b6af1c` |
| `reference/rtl8812au` | [josephnef/rtl8812au](https://github.com/josephnef/rtl8812au) | `b6c5c6ce1853ba7dfe549fc6d9b69418aebb249f` |
| `reference/rtl8852bu` | [josephnef/rtl8852bu](https://github.com/josephnef/rtl8852bu) | `38fc5a310f775d40074f4f02dfab988d5a8530e4` |
| `reference/rtl8852cu` | [josephnef/rtl8852cu](https://github.com/josephnef/rtl8852cu) | `d0ec38db18832051329643f394d9220300f39a51` |
| `reference/rtl88x2bu` | [josephnef/rtl88x2bu](https://github.com/josephnef/rtl88x2bu) | `ff48db0f86b7e70d4091dd5da36e29435828667f` |
| `reference/rtl88x2cu` | [josephnef/rtl88x2cu](https://github.com/josephnef/rtl88x2cu) | `f6a13ca04da9f4178483d0ecce1797447bb145f8` |
| `reference/rtl88x2eu` | [josephnef/rtl88x2eu](https://github.com/josephnef/rtl88x2eu) | `4e2ac5b5f70a44ecd50a123ad68f3b118d9a9b27` |
| `reference/rtl88x2eu-5mhz` | [libc0607/rtl88x2eu-20230815](https://github.com/libc0607/rtl88x2eu-20230815), branch `5mhz_bw` | `5a5b654aade3dab6ffe503b24d07fa3121dba2f8` |

Before importing or redistributing any of these submodules, audit the individual repository license, source provenance, firmware blobs, generated PHY tables and any local patches. The Devourer top-level GPL-2.0 label alone is not sufficient evidence that every referenced payload has identical licensing or redistribution terms.

### rtw88

- README describes a downstream backport tracking wireless-next.
- Claimed kernel compatibility: Linux 5.4+ if relevant distro/vendor APIs have not been modified.
- USB list includes RTL8812AU, RTL8812BU and RTL8812CU, among other devices.
- Treat monitor RX, injection, and vendor-kernel compatibility as separate tests.

### rtw89

- README describes a standards-oriented mac80211 USB driver project.
- Claimed kernel compatibility: Linux 6.6+ if relevant distro/vendor APIs have not been modified.
- Includes newer USB Wi-Fi 6/7 devices.
- It is a later-kernel backend candidate, not an assumed solution for Linux 3.x/4.9.

### WFB-NG

- README describes a raw-Wi-Fi packet radio transport.
- Current README officially identifies RTL8812AU, RTL8812EU and Atheros AR9350 hardware; the Realtek paths require external patched drivers.
- Its README describes supported CPU architectures including arm32v7, arm64v8, amd64, mips64le, s390x, ppc64le and i386, with Linux kernel >=4.x. This is the transport's stated support, not proof that every OpenIPC camera target can run it.
- Source inspection: `src/rx.cpp` uses libpcap to capture the monitor interface and parses radiotap; `src/tx.cpp` uses `PF_PACKET/SOCK_RAW` and sends radiotap + MPDU.
- A native Devourer backend is plausible: RX callback data can be converted to the radiotap form WFB-NG expects, and TX already has a radiotap + MPDU contract. The exact radiotap fields WFB-NG consumes and the metadata Devourer supplies still need a field-by-field map.


### OpenIPC firmware target profiles

At the pinned firmware commit `461779fdb537c2e29b4046f4a540b0639d38f8f0`, the following defconfigs were inspected:

| Defconfig path | Blob SHA | Key facts |
|---|---|---|
| `br-ext-chip-hisilicon/configs/hi3516cv100_lite_defconfig` | `5ad8547373dc1a967c3ca5befa8cb86d736ca30c` | ARM; external `arm-openipc-linux-musleabi`; musl; C++ enabled; toolchain kernel headers 3.0 |
| `br-ext-chip-hisilicon/configs/hi3516cv200_lite_defconfig` | `ebeca713d17ed9461f60b79ac13ef46b6c7db47f` | ARM; same external musl toolchain prefix; C++ enabled; toolchain kernel headers 4.9 |
| `br-ext-chip-hisilicon/configs/hi3516cv200_neo_defconfig` | `63be80c235e53d0eb9e4542e0fbfff7af70ab15e` | ARM926EJ-S / ARMv5TE; reuses CV200 musl toolchain; toolchain headers remain 4.9 while using neo kernel sources |
| `br-ext-chip-hisilicon/configs/hi3516ev300_neo_defconfig` | `51ce6e9480dece6c5caf14f4dda05c33aa043266` | Cortex-A7; external musl toolchain; C++ enabled; toolchain headers 4.9; neo kernel sources |

These are configuration-level observations, not proof that the Devourer C++20 build works with the released toolchain or on the hardware. Exact compiler version, standard-library support, libusb package state, USB host-controller support, memory and runtime performance remain to be tested.

## Next pinning rules

For each source update, record:
- upstream URL, branch/tag and exact commit SHA;
- license and relevant submodule commits;
- firmware and generated-table provenance;
- compiler, libc, CMake and libusb minimums;
- supported USB VID:PID values and tested physical adapter models;
- source-level, build-level and on-air validation status.

Do not use a moving branch name alone as a reproducible build input.


## Follow-up OpenIPC target audit — 2026-12-10

The separate [OpenIPC legacy target profile](openipc-targets.md) document now records two actual camera Buildroot configurations from `OpenIPC/firmware@461779fdb537c2e29b4046f4a540b0639d38f8f0`:

- Fullhan FH8852V200: ARMv6 / musl / `arm-openipc-linux-musleabi`, Linux 4.9.129, DWC2 host enabled as a module.
- SigmaStar SSC338Q / Infinity6E: Cortex-A7 / glibc / `arm-openipc-linux-gnueabihf`, Linux 4.9.84, EHCI host enabled.

Both defconfigs enable C++, but neither proves C++20 support. Both omit the Buildroot libusb package selection. The Devourer `src/RxPacket.h` public packet contract uses `std::span`, so a target compile/link probe is mandatory; the exact compiler and libstdc++ versions must be extracted from the downloaded OpenIPC toolchain archives.

These are static configuration findings only. No cross-build, USB enumeration, radio initialization, monitor RX or packet injection is claimed.
