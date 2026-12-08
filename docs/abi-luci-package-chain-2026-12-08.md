# LuCI package-selection and kernel ABI investigation — 2026-12-08

## Question

Could the distinction between the minimal LuCI installation shipped in the GL.iNet firmware and the fuller LuCI interface/apps installed later through the GL.iNet Admin Panel explain the target kernel ABI?

Target remains GL-AR300M NAND, OpenWrt 22.03.4 / GL.iNet 4.3.31 lineage, Linux 5.10.176, required kernel package version `5.10.176-1-bcd3946ab03a646ea54610bdb622252d` (ABI `bcd3946ab03a646ea54610bdb622252d`).

## Confirmed OpenWrt build mechanism (tag v22.03.4)

The v22.03.4 `include/kernel-defaults.mk` implements `Kernel/Configure/Default` as follows:

1. Generate `.config.target` from the target kernel config.
2. Run `scripts/package-metadata.pl kconfig ... TOPDIR/.config ...` to generate `.config.override`.
3. Merge `.config.target` and `.config.override` into `.config.set` using `scripts/kconfig.pl 'm+' '+' ...`.
4. Compute `.vermagic` from sorted active `=[ym]` entries in `.config.set`.

The relevant command is:

```make
$(SCRIPT_DIR)/package-metadata.pl kconfig $(TMP_DIR)/.packageinfo $(TOPDIR)/.config $(KERNEL_PATCHVER) > $(LINUX_DIR)/.config.override
$(SCRIPT_DIR)/kconfig.pl 'm+' '+' $(LINUX_DIR)/.config.target /dev/null $(LINUX_DIR)/.config.override > $(LINUX_DIR)/.config.set
grep '=[ym]' $(LINUX_DIR)/.config.set | LC_ALL=C sort | $(MKHASH) md5 > $(LINUX_DIR)/.vermagic
```

This confirms an important nuance: the selected package set in the firmware build's top-level `.config` can affect the kernel ABI when selected packages contribute kernel Kconfig requirements through package metadata. A normal userspace-only package selection does not inherently change the hash.

## WireGuard is a concrete example

The exact OpenWrt v22.03.4 package metadata establishes this dependency chain:

- `luci-proto-wireguard` declares `LUCI_DEPENDS:=+wireguard-tools +libuci-lua`.
- `wireguard-tools` declares `DEPENDS:=... +kmod-wireguard`.
- `package/kernel/linux/modules/netsupport.mk` defines `KernelPackage/wireguard` with `KCONFIG:=CONFIG_WIREGUARD` and packages `drivers/net/wireguard/wireguard.ko`.

Therefore, when `luci-proto-wireguard` is selected as part of the firmware build, the dependency chain can cause the kernel's `CONFIG_WIREGUARD` setting to enter the merged kernel config and hence the ABI hash. This is a valid, specific mechanism behind the user's hypothesis.

## What post-installing LuCI does — and does not do

Installing a LuCI app later through the running router's GL.iNet Admin Panel does not rebuild the running kernel and cannot retroactively change its `.config.set` or `.vermagic`.

If the post-installed app pulls in `wireguard-tools` and `kmod-wireguard`, the kernel module package must already match the running kernel package dependency exactly. The install operation may add the module/userspace tools to the root filesystem, but the firmware kernel's ABI remains fixed.

Consequently:
- **Build-time package selection:** can affect ABI where package metadata adds kernel Kconfig symbols (WireGuard is confirmed).
- **Runtime opkg installation:** cannot change the ABI of the already-running kernel.
- **A matching kmod package available from the vendor feed:** is useful evidence of the vendor's exact kernel ABI, but does not prove which package selection caused that ABI.

## Firmware UI distinction

GL.iNet's official GL-AR300M download centre describes its Clean firmware as having LuCI only and no GL.iNet web Admin Panel. GL.iNet's older documentation also distinguishes the clean LuCI-only image from the normal vendor firmware. This supports the user's distinction between the vendor Admin Panel and LuCI, but it does not by itself establish the exact package list used to build the user's 4.3.31 NAND image.

## Consequence for the ABI reconstruction

The current captured router kernel `.config` is a post-build runtime configuration. It cannot tell us exactly which package metadata entries were present in the original build's `.config.override`, nor recover the original pre-Kconfig `.config.set`.

Run #73's CI `.config.set` hashes to `9d1155fa43593e4e80624b5d3e9933b3`, not the required `bcd3946ab03a646ea54610bdb622252d`. We must not infer the missing difference from the final runtime config alone.

## Next low-cost tests

1. Inspect the pinned GL.iNet SDK's `.config.override`, `.config.set`, `.vermagic`, package metadata and package selection fragments, if retained.
2. Extract the exact package manifest / installed package list from the 4.3.31 NAND firmware and compare the kernel-related package set with the SDK's default profile.
3. Specifically check whether `luci-proto-wireguard`, `wireguard-tools`, `kmod-wireguard`, and the Kconfig symbols of their transitive kernel dependencies are selected in the firmware build profile.
4. Compare all candidate active Kconfig entries against the CI `.config.set` and compute candidate hashes before starting another expensive kernel compile.
5. Obtain router-side evidence with `opkg list-installed`, `opkg status kernel`, `opkg status kmod-wireguard`, and `opkg status wireguard-tools` where available. Installed package state is corroborating evidence, not a substitute for the original build's `.config.set`.

## Guardrails

Do not change the required ABI, bypass the strict package dependency, force-install a mismatched module, or treat a matching Linux version alone as proof. Do not assume every LuCI app changes the ABI; trace its dependency chain to actual kernel Kconfig metadata first.


## Check against the captured GL-AR300M runtime kernel config

The repository's captured router configuration `configs/gl-ar300m-nand-kernel.config` currently contains:

```text
# CONFIG_WIREGUARD is not set
# CONFIG_CRYPTO_CURVE25519 is not set
# CONFIG_CRYPTO_LIB_CURVE25519 is not set
CONFIG_NET_UDP_TUNNEL=m
CONFIG_CRYPTO_CHACHA20POLY1305=m
CONFIG_CRYPTO_BLAKE2S=y
```

This is material negative evidence for the WireGuard hypothesis on the captured firmware: the final runtime kernel config does not show the in-tree WireGuard module enabled, and its Curve25519 dependency is absent. Some shared crypto / UDP tunnel options are enabled, but those alone do not establish that WireGuard was selected.

This does **not** eliminate other optional LuCI app dependencies as possible build-time ABI contributors. It means WireGuard should be treated as a confirmed example of the mechanism, but not as the explanation for this router's particular ABI mismatch unless the exact firmware package metadata or vendor SDK shows a different kernel config than the captured file.

The next check must therefore be empirical: compare the SDK's original `.config.override` / `.config.set` and package metadata with the router's captured final config. Also check the router's installed package database for `luci-proto-wireguard`, `wireguard-tools`, and `kmod-wireguard`. If those packages are absent, drop WireGuard from the candidate difference list; if present, investigate whether the package is vendor-specific or whether the captured config came from a different firmware build.

## New router evidence supplied by the user — 2026-12-08

The live GL-AR300M reports:

```text
kernel - 5.10.176-1-bcd3946ab03a646ea54610bdb622252d
kmod-wireguard - 5.10.176+1.0.20220627-1
wireguard-tools - 1.0.20210424-3
```

The installed kmod-wireguard package control metadata says:

```text
Depends: kernel (= 5.10.176-1-bcd3946ab03a646ea54610bdb622252d), kmod-udptunnel6, kmod-udptunnel4
```

This establishes that the vendor supplied a WireGuard module package built against the target ABI. It does not establish that the package selection contributed CONFIG_WIREGUARD to the ABI input.

### Critical package provenance clue

The official OpenWrt 22.03.4 ath79 package archive lists the in-tree package as kmod-wireguard_5.10.176-1_mips_24kc.ipk. The router instead has 5.10.176+1.0.20220627-1. The additional WireGuard source version strongly suggests a separately versioned/out-of-tree implementation in the GL.iNet feed, rather than the standard in-tree CONFIG_WIREGUARD kernel module.

This aligns with the captured router kernel config showing CONFIG_WIREGUARD unset, CONFIG_CRYPTO_CURVE25519 unset, CONFIG_CRYPTO_LIB_CURVE25519 unset, and CONFIG_NET_UDP_TUNNEL=m.

Therefore, the earlier statement that the installed WireGuard package proves the in-tree CONFIG_WIREGUARD option was selected is incorrect. The evidence instead supports an out-of-tree module built against the exact kernel ABI, with dependencies on UDP tunnel kernel modules. The standard OpenWrt in-tree package's Kconfig declaration remains a valid example of how a different package implementation can affect the ABI, but it should not be used to explain this router's vendor package without source-level confirmation.

### Revised conclusion

- The vendor's kmod-wireguard is installed and matches the exact kernel ABI.
- Its version format is materially different from the standard OpenWrt 22.03.4 ath79 in-tree package.
- The captured CONFIG_WIREGUARD=n is consistent with a vendor out-of-tree module.
- WireGuard package installation is not, on current evidence, the source of the target ABI difference.
- The kmod-udptunnel4/6 dependencies may still matter if they changed the kernel's active Kconfig set, but the captured config already has CONFIG_NET_UDP_TUNNEL=m.

### Follow-up evidence requested

Inspect on the router:

```sh
opkg status kmod-udptunnel4
opkg status kmod-udptunnel6
lsmod | grep -E 'wireguard|udp_tunnel'
find /lib/modules/$(uname -r) -iname '*wireguard*' -o -iname '*udp_tunnel*'
```

If modinfo is available, also run:

```sh
modinfo wireguard 2>/dev/null
```

The exact feed Makefile/source should then be recovered from the GL.iNet SDK or feed index to establish whether its build invokes the kernel's in-tree Kconfig option or compiles an external module. No ABI configuration changes should be made until this is proven.