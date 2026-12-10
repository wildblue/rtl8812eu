# Debian/Ubuntu DKMS packaging

The Debian workflow packages the upstream driver branches as architecture-independent DKMS source packages. It does **not** distribute precompiled `.ko` files. The module is compiled on the target system against that system's installed kernel headers.

## Source and version provenance

- RTL8812AU: `rtl8812au-svpcom`
- RTL8812EU: `rtl8812eu-svpcom`
- Package version is read from the source branch's `dkms.conf`.
- Every build records the full source commit and creates a complete upstream source archive.
- Packaging patches are applied only to the staged package tree. The upstream source branches remain untouched; the source archive remains an unmodified snapshot of the selected source commit.

## RTL8812EU kernel-header compatibility

The svpcom RTL8812EU source used a kernel-version test to choose between `usb_driver.drvwrap.driver.shutdown` and `usb_driver.driver.shutdown`. That test is incorrect for Debian 12's Linux 6.1 headers: the stable 6.1 series removed `drvwrap` in later point releases, so checking only the major/minor kernel version is not sufficient.

`patches/rtl8812eu-kernel-usbdrvwrap.patch` backports the feature-detection approach used by the AU source branch:

- During the kernel build, inspect the target kernel's `include/linux/usb.h`.
- Define `RTW_USB_DRVWRAP` only if `struct usbdrv_wrap drvwrap;` is actually present.
- Select the matching USB shutdown member in `os_dep/linux/usb_intf.c`.

The patch is applied only to the staged RTL8812EU package source. It is not committed to or pushed into `rtl8812eu-svpcom`.

## Validation gates

A package is publishable only after:

1. Debian package metadata and payload inspection.
2. DKMS compilation and module installation against Ubuntu 22.04 kernel headers.
3. DKMS compilation and module installation against Debian 12 kernel headers.
4. Module metadata and installed module-path checks.
5. Both driver jobs succeed; only then may the publish job create GitHub Releases and update `releases/RTL8812xx`.

A DKMS package with `Architecture: all` is architecture-independent source, not a binary kernel module. It still requires headers matching the kernel on which it is installed. Passing one Debian 12 or Ubuntu kernel build does not prove compatibility with every kernel release.