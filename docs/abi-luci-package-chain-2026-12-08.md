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


## Public GL.iNet source investigation — 2026-12-08

### Exact source release corroborated in GL.iNet's public Buildroot tree

GitHub code search found GL.iNet repository `gl-inet/buildroot-2024` containing:

- `package/wireguard-linux-compat/wireguard-linux-compat.mk`
- `package/wireguard-linux-compat/Config.in`
- `package/wireguard-linux-compat/wireguard-linux-compat.hash`

The Makefile declares:

```make
WIREGUARD_LINUX_COMPAT_VERSION = 1.0.20220627
WIREGUARD_LINUX_COMPAT_SITE = https://git.zx2c4.com/wireguard-linux-compat/snapshot
WIREGUARD_LINUX_COMPAT_SOURCE = wireguard-linux-compat-$(WIREGUARD_LINUX_COMPAT_VERSION).tar.xz
WIREGUARD_LINUX_COMPAT_MODULE_SUBDIRS = src
```

Its hash file records the upstream tarball SHA-256:
`362d412693c8fe82de00283435818d5c5def7f15e2433a07a9fe99d0518f63c0`.

This is an exact match for the source version and package name embedded in the user's live `wireguard.ko`. It independently corroborates the source lineage, but this Buildroot recipe is **not yet proven to be the recipe used for the user's OpenWrt 22.03.4 firmware**.

Important limitation: the Buildroot `Config.in` says this compatibility package is only selectable when toolchain kernel headers are older than 5.6, because native WireGuard is available upstream since Linux 5.6. The user's router runs Linux 5.10.176. Therefore this Buildroot recipe cannot simply be assumed to be the exact 5.10 OpenWrt package integration. It is a useful vendor source lead, not proof of the router's Kbuild path.

### Historical GL.iNet NAND ImageBuilder evidence — not the target firmware

The public repository `gl-inet/openwrt-imagebuilder-ar71xx-nand` contains an older ImageBuilder configuration:

- Target is `ar71xx_nand`, architecture `mips_24kc`.
- Its `.config` selects `CONFIG_LINUX_4_9=y`, so it is not the user's 5.10.176 build.
- The configuration has `CONFIG_PACKAGE_kmod-wireguard=m`.
- `images.json` includes `wireguard` in the optional `vpn` package group, while the shown LuCI WireGuard app is not selected in that ImageBuilder config.
- The ImageBuilder README says `images.json` controls packages embedded into the image.

This is useful historical evidence that GL.iNet treated the kernel module and LuCI integration as separable package choices. It is not evidence of the exact 4.3.31 package selection or kernel ABI.

### OpenWrt feed search status

The public GL.iNet organization exposes an OpenWrt source repository with branches only through 21.02 in the branch listing inspected, while `gl-feeds` has a `22.03.2` branch. The first-pass recursive tree inspection of that feed branch did not locate a WireGuard path. Further targeted repository/branch searches are required; do not conclude the feed lacks the package from that single tree result.

### Current conclusion

1. The module's embedded strings and GL.iNet's public Buildroot recipe independently agree on `wireguard-linux-compat 1.0.20220627`.
2. The Buildroot recipe is not the 5.10 OpenWrt package recipe; its toolchain-header constraint is incompatible with directly treating it as such.
3. The old NAND ImageBuilder config confirms that GL.iNet historically offered WireGuard as a package group and kept its LuCI app separate, but it targets Linux 4.9.
4. We still need the exact 22.03-era OpenWrt package/feed or retained build output to explain `intree: Y` and whether this module's build integration contributed any ABI-affecting Kconfig symbols.
5. No change to the candidate kernel config is justified by these leads alone.

Source links:
- GL.iNet Buildroot recipe: https://github.com/gl-inet/buildroot-2024/blob/1aebc1adc15ebadbc616c597d3f7ee7d05f60160/package/wireguard-linux-compat/wireguard-linux-compat.mk
- GL.iNet Buildroot Config.in: https://github.com/gl-inet/buildroot-2024/blob/1aebc1adc15ebadbc616c597d3f7ee7d05f60160/package/wireguard-linux-compat/Config.in
- GL.iNet Buildroot source hash: https://github.com/gl-inet/buildroot-2024/blob/1aebc1adc15ebadbc616c597d3f7ee7d05f60160/package/wireguard-linux-compat/wireguard-linux-compat.hash
- Historical NAND ImageBuilder config: https://github.com/gl-inet/openwrt-imagebuilder-ar71xx-nand/blob/892db6ae8ffd6c4c5f49598a18fc1656b1609b59/.config
- Historical NAND ImageBuilder package groups: https://github.com/gl-inet/openwrt-imagebuilder-ar71xx-nand/blob/master/images.json


## Feed update ordering audit — pinned GL infrastructure builder revision

The current public CI workflow was traced against the exact GL infrastructure builder commit it checks out:

- Workflow: `.github/workflows/build-gl-ar300m-nand.yml`
- Builder: `FUjr/gl-infra-builder@54419b12e8cc08116ab8c3138e93de00ccd2afe9`
- Builder setup config: `configs/config-22.03.4.yml`
- Device profile: `profiles/target_ath79_gl-ar300m-nand.yml`
- Vendor profile: `profiles/glinet_ar300m.yml`
- Profile generator: `scripts/gen_config.py`

### Actual sequence in this workflow

1. The workflow clones the builder and checks out the pinned builder commit.
2. It rewrites the builder's OpenWrt config to the workflow's pinned OpenWrt revision and runs `python3 setup.py -c configs/config-gl-ar300m-match.yml`.
3. In this builder revision, `setup.py` resets the OpenWrt checkout to the configured OpenWrt revision and copies the builder's scripts, patches and profile symlinks. It does **not** update or install package feeds.
4. The workflow then copies the AR300M profile, removes only the vendor profile's private `feeds` key, and calls `scripts/gen_config.py target_ath79_gl-ar300m-nand ar300m-kernel-only`.
5. The target profile still declares two feeds:
   - `gl_feed_common`: GL feed branch `common`
   - `gl_feeds_22_03`: GL feed branch `22.03.2`
6. In this exact `gen_config.py`, the normal path deletes old `feeds/` and `package/feeds`, merges the device profiles, deletes/recreates `feeds.conf`, runs `scripts/feeds setup`, then `scripts/feeds update`, and runs `scripts/feeds install -a -f -p <feed>` for each selected feed. Only after those feed operations does it write the device-derived top-level `.config` and run `make defconfig`.
7. The workflow adds its driver package selection and then runs `make defconfig` again after importing the installed firmware package inventory and seeding the kernel configuration.

**Answer to the original question:** yes, the feed update/install happens after the device profile has been selected and merged, but before the final `make defconfig` and kernel ABI calculation. It is not a later hidden update performed by `make menuconfig` in this workflow; it is an explicit step inside the profile generator.

### Are feed Git hashes pinned in the device-specific configuration?

Not in the current AR300M profile. Its two feed entries specify branch names, not immutable Git commit IDs. The builder's profile generator does support a `revision` field and translates it into a revision-qualified feed source in `feeds.conf`, but the current device profile uses `branch` instead.

The OpenWrt source revision is pinned separately by the builder config/workflow. That does not pin the GL package feeds. The feed checkouts are therefore resolved from the named branch when `scripts/feeds update` runs. Because the generator first removes the old feed checkout directories, a previously cached feed checkout cannot preserve an earlier commit in this path.

The vendor `glinet_ar300m.yml` profile also contains a private GitLab feed, but the workflow removes that profile's `feeds` key before profile generation. This removal occurs before `gen_config.py` builds `feeds.conf`; it does not remove the two public feeds inherited from the target profile. The vendor package selections and diffconfig are retained.

### ABI significance and limits

A feed commit is not itself included in the kernel ABI hash. Its effect is indirect: the selected feed's package Makefiles and metadata are installed into the OpenWrt tree, and package metadata can contribute kernel Kconfig requirements to `.config.override`, then `.config.set`, then `.vermagic`.

This makes unpinned feed revisions a real reproducibility gap and a plausible source of different package metadata. It does **not** yet prove that feed movement caused the current ABI mismatch. The previous historical check found candidate feed revisions around the 4.3.31 firmware build, but not the exact release lock. Do not silently substitute those candidates as authoritative pins.

### Required workflow hardening

Before another expensive kernel build, record the exact contents of `feeds.conf` and the commit SHA, remote URL, and working-tree status for every installed feed after profile generation. Preserve that manifest with the ABI diagnostics. Then compare the observed commits with any recoverable 4.3.31 release manifest.

Once the exact firmware feed revisions are established, pin those revisions in the device profile using the builder's supported `revision` field. Until then, retain the current strict ABI gate and treat feed pinning as a reproducibility fix, not as a presumed ABI fix.

### Source references

- Workflow under audit: https://github.com/wildblue/rtl8812eu/blob/ci/gl-ar300m-nand/.github/workflows/build-gl-ar300m-nand.yml
- Pinned builder setup: https://github.com/FUjr/gl-infra-builder/blob/54419b12e8cc08116ab8c3138e93de00ccd2afe9/setup.py
- Pinned device profile: https://github.com/FUjr/gl-infra-builder/blob/54419b12e8cc08116ab8c3138e93de00ccd2afe9/profiles/target_ath79_gl-ar300m-nand.yml
- Pinned vendor profile: https://github.com/FUjr/gl-infra-builder/blob/54419b12e8cc08116ab8c3138e93de00ccd2afe9/profiles/glinet_ar300m.yml
- Pinned profile/feed generator: https://github.com/FUjr/gl-infra-builder/blob/54419b12e8cc08116ab8c3138e93de00ccd2afe9/scripts/gen_config.py
- OpenWrt feed update/install semantics: https://openwrt.org/docs/guide-developer/toolchain/use-buildsystem


### Feed provenance instrumentation committed to the active CI branch

The active `ci/gl-ar300m-nand` workflow now has a dedicated step immediately after profile generation and `make defconfig` to write `.feed-provenance.txt`. It records the generated `feeds.conf`, each installed feed's remote URL, resolved Git commit, branch name, and working-tree status. The file is included in the kernel ABI diagnostic artifact.

The OpenWrt build-cache key now includes this feed manifest, so a change in resolved feed revisions selects a distinct cache entry instead of silently reusing kernel/build products from a different feed state. The cache save key was also corrected to match the restore key; previously the save key hashed only the driver Makefile while the restore key hashed additional configuration files, preventing exact-key cache hits.

Implementation commit on `ci/gl-ar300m-nand`: `224ddf33b4fb66ccf5b0aca84d00c91a36e75c12`.

This is provenance/cache hardening only. It does not pin the feeds to an unverified historical revision and does not relax or alter the kernel ABI acceptance gate. The change was committed through the GitHub API; an Actions run for this exact commit has not yet been observed.
