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

## WireGuard package dependency mechanism — standard in-tree package only

The exact OpenWrt v22.03.4 package metadata establishes this dependency chain for the standard in-tree implementation:

- `luci-proto-wireguard` declares `LUCI_DEPENDS:=+wireguard-tools +libuci-lua`.
- `wireguard-tools` declares a dependency on `kmod-wireguard`.
- `package/kernel/linux/modules/netsupport.mk` defines the in-tree `KernelPackage/wireguard` with `KCONFIG:=CONFIG_WIREGUARD` and packages `drivers/net/wireguard/wireguard.ko`.

Therefore, when this standard in-tree package is selected as part of the firmware build, the dependency chain can cause `CONFIG_WIREGUARD` to enter the merged kernel config and hence the ABI hash. This is a valid example of the mechanism, but it is **not established as the implementation used by this router** (see the runtime evidence below).

## What post-installing LuCI does — and does not do

Installing a LuCI app later through the running router's GL.iNet Admin Panel does not rebuild the running kernel and cannot retroactively change its `.config.set` or `.vermagic`.

If the post-installed app pulls in `wireguard-tools` and `kmod-wireguard`, the kernel module package must already match the running kernel package dependency exactly. The install operation may add the module/userspace tools to the root filesystem, but the firmware kernel's ABI remains fixed.

Consequently:
- **Build-time package selection:** can affect ABI where package metadata adds kernel Kconfig symbols.
- **Runtime opkg installation:** cannot change the ABI of the already-running kernel.
- **A matching kmod package available from the vendor feed:** is useful evidence of the vendor's exact kernel ABI, but does not prove which package selection caused that ABI.

## Firmware UI distinction

GL.iNet's official GL-AR300M download centre describes its Clean firmware as having LuCI only and no GL.iNet web Admin Panel. GL.iNet's older documentation also distinguishes the clean LuCI-only image from the normal vendor firmware. This supports the user's distinction between the vendor Admin Panel and LuCI, but it does not by itself establish the exact package list used to build the user's 4.3.31 NAND image.

## Consequence for the ABI reconstruction

The current captured router kernel `.config` is a post-build runtime configuration. It cannot tell us exactly which package metadata entries were present in the original build's `.config.override`, nor recover the original pre-Kconfig `.config.set`.

Run #73's CI `.config.set` hashes to `9d1155fa43593e4e80624b5d3e9933b3`, not the required `bcd3946ab03a646ea54610bdb622252d`. We must not infer the missing difference from the final runtime config alone.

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

This is material negative evidence against the standard kernel-native WireGuard implementation being enabled in this captured firmware: the final runtime kernel config does not show `CONFIG_WIREGUARD` enabled, and its Curve25519 dependencies are absent. Shared crypto / UDP tunnel options alone do not establish that the native implementation was selected.

## Live router package and module evidence supplied by the user — 2026-12-08

The router reports:

```text
kernel - 5.10.176-1-bcd3946ab03a646ea54610bdb622252d
kmod-wireguard - 5.10.176+1.0.20220627-1
wireguard-tools - 1.0.20210424-3
```

The `kmod-wireguard` package metadata is:

```text
Version: 5.10.176+1.0.20220627-1
Depends: kernel (= 5.10.176-1-bcd3946ab03a646ea54610bdb622252d), kmod-udptunnel6, kmod-udptunnel4
```

The UDP tunnel dependency packages are both installed against the exact target ABI:

```text
kmod-udptunnel4  5.10.176-1
Depends: kernel (= 5.10.176-1-bcd3946ab03a646ea54610bdb622252d)

kmod-udptunnel6  5.10.176-1
Depends: kernel (= 5.10.176-1-bcd3946ab03a646ea54610bdb622252d)
```

All three packages report the same install timestamp, `1681043266` (2023-04-09 UTC). Runtime module inspection shows:

```text
ip6_udp_tunnel 1882 1 wireguard
udp_tunnel    11145 1 wireguard
wireguard     86708 0
```

The module files are present at:

```text
/lib/modules/5.10.176/ip6_udp_tunnel.ko
/lib/modules/5.10.176/udp_tunnel.ko
/lib/modules/5.10.176/wireguard.ko
```

The user then supplied `modinfo wireguard`:

```text
module:   /lib/modules/5.10.176/wireguard.ko
intree:   Y
depends:  udp_tunnel,ip6_udp_tunnel
name:     wireguard
vermagic: 5.10.176 mod_unload MIPS32_R2 32BIT
```

The module's embedded strings include:

```text
WireGuard 1.0.20220627 loaded.
target-mips_24kc_musl/linux-ath79_nand/wireguard-linux-compat-1.0.20220627/src/peer.c
target-mips_24kc_musl/linux-ath79_nand/wireguard-linux-compat-1.0.20220627/src/queueing.c
target-mips_24kc_musl/linux-ath79_nand/wireguard-linux-compat-1.0.20220627/src/receive.c
target-mips_24kc_musl/linux-ath79_nand/wireguard-linux-compat-1.0.20220627/src/crypto/zinc/chacha20poly1305.c
```

### Revised interpretation — distinguish source lineage from Kbuild classification

- The embedded source paths identify the source package as `wireguard-linux-compat-1.0.20220627`. The upstream release identifies this as the WireGuard kernel compatibility/backport source. This is strong evidence about the code lineage used to build the module.
- **Important correction:** `modinfo` reports `intree: Y`. In Linux 5.10's `scripts/mod/modpost.c`, this metadata is emitted when modpost is not processing the module as an external module (`!external_module`). Thus this particular module was marked by the build as an in-tree Kbuild module, or at least passed through a non-external modpost path. The flag must not be ignored.
- These two observations are not interchangeable: the source lineage is the compat package, while the Kbuild metadata says the module was processed as in-tree. It is therefore too strong to call this simply an ordinary out-of-tree module.
- `intree: Y` does **not** by itself prove that the standard kernel-native `CONFIG_WIREGUARD` Kconfig option was enabled. The captured config says it was not. The exact vendor package Makefile, Kbuild integration and any kernel patches are needed to explain how the compat source was integrated and why modpost marked it in-tree.
- The module's vermagic matches the running kernel's release and architecture, and its dependencies match the loaded UDP tunnel modules. This verifies compatibility metadata, not the ABI hash's origin.
- The UDP tunnel dependency packages use the ordinary `5.10.176-1` package version. Their relevant `CONFIG_NET_UDP_TUNNEL=m` option is already present in the captured router config, so they are not currently an unexplained difference between the captured config and CI config.
- The evidence does **not** show that WireGuard caused the target ABI hash or the CI mismatch. Do not add `CONFIG_WIREGUARD` to the candidate config merely because `wireguard.ko` is installed.

## Next low-cost tests

1. Recover the exact GL.iNet SDK/feed package recipe and source for `kmod-wireguard`; inspect its Makefile, Kbuild invocation, Kconfig fragments and any patches that add the compat source to the kernel build.
2. Inspect the vendor SDK's `.config.override`, `.config.set`, `.vermagic`, package metadata and package selection fragments, if retained.
3. Extract the exact package manifest / installed package list from the 4.3.31 NAND firmware and compare the kernel-related package set with the SDK's default profile.
4. Compare all candidate active Kconfig entries against the CI `.config.set` and compute candidate hashes before starting another expensive kernel compile.
5. The module's embedded source path is already strong source-lineage evidence; use the vendor package recipe to establish precisely how it was built rather than relying on more generic string searches.

## Guardrails

Do not change the required ABI, bypass the strict package dependency, force-install a mismatched module, or treat a matching Linux version alone as proof. Do not assume every LuCI app changes the ABI; trace its dependency chain to actual kernel Kconfig metadata first.
