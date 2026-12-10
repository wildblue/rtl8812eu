# Upstream source baseline

_Last checked: 2026-12-10. These are audit pins, not vendored source copies._

The repository's upstream references are immutable from this project's point of view. Re-check the upstream branch and record a new pin when updating an audit; do not silently move a reference branch.

| Project | Branch | Audited commit | Role |
|---|---|---|---|
| [OpenIPC/devourer](https://github.com/OpenIPC/devourer) | `master` | `ae18ffe12653ba88b12427f1c162c457606a4bef` | Primary userspace USB radio candidate |
| [lwfinger/rtw88](https://github.com/lwfinger/rtw88) | `master` | `f1dd7c3a5b87478ab23c3dbb1f8f0d6b82f3f71c` | Wi-Fi 5 mac80211 backport candidate |
| [morrownr/rtw89](https://github.com/morrownr/rtw89) | `main` | `f2ce66eda6277e5505d5914a8a08454440518702` | Wi-Fi 6/7 mac80211 backport candidate |
| [svpcom/wfb-ng](https://github.com/svpcom/wfb-ng) | `master` | `da907f3e3234d25050ac9e2ea97d5ba305488016` | Video/telemetry transport integration target |
| [OpenIPC/firmware](https://github.com/OpenIPC/firmware) | `master` | To pin during board/toolchain selection | OpenIPC Buildroot integration and target definitions |

## Audit observations at these pins

### OpenIPC Devourer

- Repository README identifies GPL-2.0.
- README describes a userspace library using libusb for raw monitor RX and packet injection.
- Build uses CMake and a C++20 compiler, with libusb-1.0.
- Its README's hardware table includes RTL8812AU, RTL8812EU, RTL8812BU/RTL8822BU, RTL8812CU/RTL8822CU, newer Realtek Wi-Fi 6 parts and optional MediaTek backends.
- The table distinguishes measured results from unbenchmarked variants and documents hardware-specific limitations. Preserve those distinctions.
- The README instructs the caller to own libusb initialization, device opening, kernel-driver detach and interface claim. The radio object must be destroyed before tearing down the libusb handle/context.
- The library API is not itself a Linux `wlanX` monitor interface. WFB-NG integration must be designed and measured.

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
- WFB-NG's existing radio interface must be inspected before choosing between a native userspace backend, bridge, or mac80211 device.

## Next pinning rules

For each source update, record:
- upstream URL, branch/tag and exact commit SHA;
- license and relevant submodule commits;
- firmware and generated-table provenance;
- compiler, libc, CMake and libusb minimums;
- supported USB VID:PID values and tested physical adapter models;
- source-level, build-level and on-air validation status.

Do not use a moving branch name alone as a reproducible build input.
