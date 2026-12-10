# Unified wireless video radio platform

_Status: architecture baseline, 2026-12-10. Development branch: `wb8812xx`._

## Mission

Build and maintain a reusable wireless-radio platform for low-latency video links on OpenIPC cameras and other embedded Linux SBCs. The platform should make a broad range of USB Wi-Fi adapters usable without requiring each camera/SBC/kernel combination to maintain a separate, chipset-specific driver build.

The first use cases are OpenIPC and WFB-NG. The engineering goal is a consistent radio interface with verified raw 802.11 monitor reception and packet injection, chipset-specific hardware backends, reproducible cross-compilation, and explicit support matrices for older and newer Linux systems.

This is **not** a promise that one kernel module can support every Realtek chipset. Different silicon generations have different MAC/PHY/RF, firmware, USB and calibration implementations. The project should present one coherent platform and API while retaining separate hardware backends where necessary.

## Design principles

1. **Video-link functionality first.** Managed Wi-Fi networking is useful but is not the primary acceptance target. Raw RX, raw TX/injection, channel control, rate control and sustained bidirectional operation matter most.
2. **One user-facing radio contract; multiple hardware backends.** Applications should not need chipset-specific code. Backends may be userspace USB implementations, mac80211 kernel drivers, or legacy kernel modules.
3. **Older kernels are a first-class target.** Do not assume a current kernel, modern libc, C++ runtime, or a full desktop distribution is present on a camera.
4. **Do not force a universal implementation.** Prefer the lowest-maintenance implementation that works on a target. A userspace USB path may avoid kernel wireless API backports; a kernel/mac80211 path may be preferable when standard Linux interfaces are required.
5. **Upstream sources remain pristine.** Upstream reference branches are read-only snapshots/update points. Project patches, integration and packaging belong on `wb8812xx` or clearly named development branches.
6. **Measured support only.** Distinguish source-level support, successful cross-compilation, successful initialization, monitor RX, packet TX, and sustained video-link validation. Never promote an untested chipset to "supported".
7. **Regulatory and operational safety.** Test only on authorized frequencies, channels and power levels, with controlled peers and suitable RF isolation where needed.

## Candidate implementation paths

### A. OpenIPC Devourer — first userspace candidate to audit

Upstream: https://github.com/OpenIPC/devourer

The upstream project describes a userspace radio library that talks to supported USB adapters through libusb and provides raw monitor RX and packet injection through a common `IRadio` API. Its current README lists Realtek backends covering RTL8812AU, RTL8812EU, RTL8812BU/RTL8822BU, RTL8812CU/RTL8822CU, additional Realtek generations including RTL8852BU and RTL8832CU, and optional MediaTek MT7612U/MT7610U paths. Some listed variants are explicitly unbenchmarked or have limitations. Treat its table as upstream claims to reproduce, not as our own validation.

Advantages to investigate:
- Avoids depending on cfg80211/mac80211 APIs for the raw-radio path.
- Could be usable on old kernels if the target has a working USB host stack, usbfs and a compatible libusb build.
- One library/API already spans several hardware backends.
- Has examples and hardware regression tooling.

Risks and questions:
- Current upstream build requires CMake 3.15+, a C++20 compiler and libusb-1.0. These may be unavailable in older OpenIPC Buildroot toolchains; cross-build and runtime compatibility must be proven.
- A userspace process must own/detach/claim the USB interface. This can conflict with existing kernel drivers or other userspace services.
- The API is not automatically a Linux monitor-mode network interface. WFB-NG integration likely needs a native radio backend or a carefully designed adapter/daemon; do not assume a `wlan0` interface appears.
- Per-chip support varies from measured to compile-only/unbenchmarked. Preserve those distinctions.
- The current repository uses multiple vendor-source git submodules under `reference/`; each submodule commit, license and firmware/table provenance must be audited separately before redistribution.

Initial decision: audit Devourer first; do not copy, fork, or modify its implementation until its current architecture, license/provenance, target build requirements and WFB-NG integration path are documented.

### B. rtw88 — Wi-Fi 5 kernel/mac80211 path

Upstream backport: https://github.com/lwfinger/rtw88

The current upstream README describes a downstream backport tracking wireless-next and lists USB support for RTL8812AU, RTL8812BU and RTL8812CU (among other parts). It states Linux 5.4+ compatibility only where distribution/vendor kernels have not changed relevant APIs.

Advantages:
- Standard Linux/mac80211 integration and network-device semantics.
- Potentially useful where applications expect a monitor-mode interface managed by the kernel.
- Relevant AU/BU/CU coverage.

Limitations:
- Its stated 5.4 minimum does not solve Linux 3.0/3.18/4.9 camera kernels.
- Vendor kernel API modifications can break the backport even when the version number appears supported.
- Monitor RX and packet injection must be validated per chipset and kernel; do not infer them from successful module compilation.

### C. rtw89 — newer Wi-Fi 6/7 kernel/mac80211 path

Upstream backport: https://github.com/morrownr/rtw89

The current upstream README states Linux 6.6+ compatibility and lists newer USB Wi-Fi 6/7 parts, including RTL8851BU, RTL8852AU/BU, RTL8832AU/BU/CU, RTL8852CU, RTL8912AU and RTL8922AU.

Advantages:
- A maintained mac80211 path for newer generations.
- Useful for newer SBCs and OpenIPC's newer-kernel targets.

Limitations:
- Not an older-kernel solution as currently documented.
- Treat it as a separate newer-kernel backend, not a dependency for the first 5.10/4.9 milestones.
- Raw monitor RX/TX and WFB-NG compatibility still need chipset-specific testing.

### D. Legacy vendor drivers

Existing AU and EU reference branches:
- `rtl8812au-svpcom`
- `rtl8812eu-svpcom`

These remain reference-only and must not be modified. The current EU driver and its OpenWrt package work are the project's known legacy baseline. Vendor implementations may remain necessary for chipsets or kernels not covered by the modern paths.

Future BU/CU vendor references may be added when needed, but first compare their functionality against Devourer and rtw88. Avoid importing duplicate driver trees without a clear test or fallback purpose.

## Target kernel and platform strategy

OpenIPC includes cameras with very old vendor kernels as well as newer-kernel builds. Its November 2026 project update describes legacy HiSilicon camera generations originally left on Linux 3.0.8 through 4.9, and a newer Linux 7.0 "neo" path for several of those SoCs. Other OpenIPC families and board configurations use different kernel baselines.

We therefore need a real target matrix rather than one generic label called "old kernel":

| Target class | Representative kernel baseline | Project purpose | Status |
|---|---:|---|---|
| Legacy camera kernels | 3.0.x / 3.18.x / 4.9.x | Test userspace USB path and minimal dependencies | Research |
| Existing embedded Linux | 5.10.x | First kernel-driver/backport and OpenWrt integration target | Known GL-AR300M baseline; broader targets TBD |
| Intermediate/newer SBCs | 5.15 / 6.1 / 6.6 | Compare rtw88, rtw89 and userspace paths | Research |
| OpenIPC neo / current kernels | 7.0 as reported by OpenIPC in Nov 2026 | Newer SoC and Wi-Fi 6/7 expansion | Research |

The GL-AR300M remains a valuable reproducible Linux 5.10.176 build/ABI test target, but it is not representative of all OpenIPC camera architectures.

### OpenIPC HiSilicon profiles inspected

At OpenIPC firmware commit `461779fdb537c2e29b4046f4a540b0639d38f8f0`, these real Buildroot profiles are available:

| Defconfig | CPU/toolchain facts | Kernel/toolchain headers | Why it matters |
|---|---|---|---|
| `hi3516cv100_lite_defconfig` | ARM; external `arm-openipc-linux-musleabi`; musl; C++ enabled | Linux kernel headers 3.0 | Strong legacy userspace compatibility candidate |
| `hi3516cv200_lite_defconfig` | ARM; external `arm-openipc-linux-musleabi`; musl; C++ enabled | Linux kernel headers 4.9 | Representative older camera target |
| `hi3516cv200_neo_defconfig` | ARM926EJ-S / ARMv5TE; reuses the CV200 musl toolchain | Toolchain headers remain 4.9 while the camera runs the newer neo kernel | Useful test of the same old CPU/toolchain across old and new kernels |
| `hi3516ev300_neo_defconfig` | Cortex-A7 ARM; external musl toolchain; C++ enabled | Toolchain headers 4.9; neo kernel source | A more capable ARMv7 camera target |

The defconfig files and their blob SHAs are recorded in [upstream-baseline.md](upstream-baseline.md). These are Buildroot configuration facts; the exact compiler version, C++20 library availability, USB controller and RAM budget still need to be checked from the downloaded toolchain and a real board.

The first cross-build target is now **Fullhan FH8852V200**: the project has this camera family available, and its real OpenIPC profile is ARMv6/musl with Linux 4.9.129 and DWC2 host support. **SigmaStar SSC338Q / Infinity6E** is the second target, using a distinct Cortex-A7/glibc hard-float toolchain and Linux 4.9.84. See [the audited OpenIPC target profiles](openipc-targets.md). The HiSilicon `hi3516cv100_lite_defconfig` remains a later software-only stress target for Linux 3.0 headers; it is not the first hardware target.

For every board we add, record:
- SoC, CPU architecture and endianness.
- Kernel release, vendor patches and kernel configuration.
- libc (uClibc, musl or glibc), compiler and C/C++ runtime.
- USB host-controller driver, USB speed and available power.
- Available RAM, flash/storage and CPU budget.
- Wi-Fi adapter exact USB VID:PID, board/module revision, RF front-end and firmware.
- Whether the adapter is single-function or a Wi-Fi/Bluetooth combo device.

## WFB-NG and video application integration

WFB-NG's current hardware documentation officially identifies RTL8812AU and RTL8812EU as supported Realtek adapters and says other Realtek variants such as 8812BU and 8812CU are not officially supported by its author. Its model is raw Wi-Fi in monitor mode, with packet injection for TX.

**The first source inspection has now established the actual integration seam:**
- WFB-NG RX currently opens the selected interface through libpcap (`pcap_create`, `pcap_activate`) and parses the received radiotap header.
- WFB-NG TX currently opens Linux `PF_PACKET/SOCK_RAW` sockets and sends a radiotap header followed by the 802.11 MPDU.
- Devourer's `IRadio::StartRxLoop` delivers a parsed `Packet`: `Packet::Data` is the raw 802.11 MPDU and `Packet::RxAtrib` carries rate, bandwidth, signal, FCS and related metadata.
- Devourer's `IRadio::send_packet` accepts a radiotap header plus 802.11 MPDU, so the TX data contract is conceptually close to WFB-NG's existing packet format.

This makes a **native WFB-NG radio backend** a credible first integration experiment. It is not a drop-in link operation: WFB-NG's RX path would need to consume Devourer's callback and synthesize the radiotap metadata WFB expects, while its TX path would call `IRadio::send_packet` instead of writing to `PF_PACKET`. The conversion must preserve rate/bandwidth, channel, signal, FCS/corrupt-frame semantics and timing as applicable. We must inspect the exact fields WFB consumes before designing that adapter.

The integration audit must compare:
1. Native WFB-NG radio backend using a small stable radio API (preferred hypothesis).
2. A userspace bridge/daemon, only if latency, copy overhead and scheduling are acceptable.
3. A kernel/mac80211 backend where WFB-NG's existing pcap/PF_PACKET path is the better fit.

Do not modify upstream WFB-NG yet. Prototype the radio boundary in a separate integration branch or local patch series and measure end-to-end latency, CPU, packet loss and operational complexity.

## Capability and validation model

Every adapter/backend combination receives an explicit status for each stage:

| Stage | Meaning |
|---|---|
| Source identified | Exact upstream source and commit recorded |
| Buildable | Cross-compiles for the named toolchain/target |
| Initializes | Firmware, USB interface and hardware bring-up succeed |
| Monitor RX | Raw 802.11 frames received and decoded correctly |
| Injection TX | Raw frames transmitted and independently observed over the air |
| Radio controls | Channel, bandwidth, rate and TX power behave as specified |
| Sustained link | Bidirectional traffic survives a defined soak test |
| Video integration | WFB-NG/OpenIPC video path works with measured latency/loss |
| Release verified | Reproducible artifact, dependencies, checksums and installation tested |

Monitor mode and injection are separate gates. A monitor interface appearing, a successful `iw` command, or a successful module build is not proof of injection.

Initial test requirements:
- RX and TX tested independently with a second adapter or a known-good sniffer.
- Radiotap parsing and requested TX parameters verified on-air.
- Channel/bandwidth changes verified on-air.
- USB unplug/replug and repeated initialization tested.
- CPU, memory, USB bus utilization, packet loss and latency recorded.
- Long-duration video-like traffic test with temperature/power observations.
- Regulatory domain, permitted channels and TX power checked for the target region.

## Repository layout direction

This is the intended logical layout, not a request to move existing source trees immediately:

```text
wb8812xx/
├── upstream/                 # immutable source references / manifests
├── backends/
│   ├── userspace/             # Devourer integration or adapter
│   ├── rtw88/                 # kernel/mac80211 path
│   ├── rtw89/                 # newer kernel/mac80211 path
│   └── legacy/                # vendor-driver fallbacks
├── radio-api/                 # common application-facing contract
├── integrations/
│   ├── wfb-ng/
│   └── openipc/
├── targets/
│   ├── openipc/
│   ├── openwrt/
│   └── sbc/
├── tests/
├── packaging/
├── tools/
└── docs/
```

Do not relocate the current RTL8812EU source/package tree until a buildable replacement and migration plan exist. The diagram describes future organization only.

## Initial milestones

### Milestone 0 — baseline and source audit
- Record repository branches and protect pristine AU/EU references.
- Pin exact upstream commits for Devourer, rtw88, rtw89 and WFB-NG.
- Audit licenses, submodules, firmware/blob provenance and build prerequisites.
- Extract the actual Devourer backend matrix and mark measured/unbenchmarked/limited entries.
- Map WFB-NG's current radio I/O boundary.

### Milestone 1 — reproducible userspace cross-build
- Select one representative ARM OpenIPC target and one legacy toolchain.
- Build a minimal Devourer library/demo for that target without changing upstream source.
- Record binary size, dynamic dependencies, libc requirements, RAM and CPU use.
- Prove USB open/claim and monitor RX before attempting video integration.

### Milestone 2 — raw TX and link proof
- Verify packet injection over the air with a controlled peer.
- Test radiotap rate/bandwidth/channel controls.
- Measure sustained TX/RX and latency on AU/EU first, then BU/CU hardware.

### Milestone 3 — WFB-NG integration
- Prototype the smallest viable integration boundary.
- Compare native backend versus bridge for latency, CPU, packet loss and operational complexity.
- Keep upstream WFB-NG unchanged until the integration contract is proven.

### Milestone 4 — kernel backend matrix
- Evaluate rtw88 on supported 5.4+ targets.
- Evaluate rtw89 on 6.6+ targets.
- Retain vendor drivers where required.
- Do not promise rtw88/rtw89 support on 3.x/4.9 kernels without an independently demonstrated backport.

### Milestone 5 — packaging and release
- OpenIPC Buildroot packages and target-specific firmware integration.
- OpenWrt packages where appropriate.
- Reproducible builds, exact dependency checks and hardware test reports.
- Publish only combinations that pass the stated acceptance stages.

## Immediate next actions

1. Pin and inspect the current upstream Devourer commit, CMake/toolchain requirements, submodules and license.
2. Inspect Devourer's `IRadio` contract and WFB-NG's existing RX/TX interface to design an integration spike.
3. Select a real OpenIPC legacy board/toolchain for the first cross-build.
4. Build a capability matrix from exact USB IDs and physical adapters, not chipset names alone.

## Upstream references

- OpenIPC Devourer: https://github.com/OpenIPC/devourer
- Devourer README and support matrix: https://github.com/OpenIPC/devourer/blob/master/README.md
- rtw88 backport: https://github.com/lwfinger/rtw88
- rtw89 backport: https://github.com/morrownr/rtw89
- WFB-NG: https://github.com/svpcom/wfb-ng
- WFB-NG Wi-Fi hardware notes: https://github.com/svpcom/wfb-ng/wiki/WiFi-hardware
- WFB-NG RX implementation: https://github.com/svpcom/wfb-ng/blob/master/src/rx.cpp
- WFB-NG TX implementation: https://github.com/svpcom/wfb-ng/blob/master/src/tx.cpp
- Devourer radio interface: https://github.com/OpenIPC/devourer/blob/master/src/IRadio.h
- Devourer RX packet contract: https://github.com/OpenIPC/devourer/blob/master/src/RxPacket.h
- OpenIPC source layout: https://github.com/OpenIPC/wiki/blob/master/en/source-code.md
- OpenIPC legacy-camera/new-kernel update (2026-11-06): https://openipc.org/news/linux-7-0-on-abandoned-camera-chips
