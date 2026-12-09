# GL.iNet AR300M SDK 4.3.6 inspection

This note records direct inspection of the checksum-pinned vendor SDK archive from the Termux checkout. It complements [ABI reconstruction](abi-reconstruction.md).

## Archive and kernel tree

- Archive: \`sdk-ar300m-4.3.6.tar.xz\`
- SHA-256: \`bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9\`
- HTTP-reported size: 114,838,756 bytes
- Archive root: \`openwrt-sdk-ath79-nand_gcc-11.2.0_musl.Linux-x86_64/\`
- Full extracted SDK: \`~/glinet/ar300m-sdk-full\`
- Separate package builder: \`~/glinet/sdk_glinet_GL-AR300M\`
- Evidence directory: \`~/glinet/Analysis\`
- Kernel tree: \`build_dir/target-mips_24kc_musl/linux-ath79_nand/linux-5.10.176/\` (about 194 MB)
- \`include/config/kernel.release\` and \`include/generated/utsrelease.h\` both identify \`5.10.176\`.

## Kernel tree inventory and hashes

The kernel tree contains \`.config\`, \`Module.symvers\`, generated autoconfiguration headers, \`include/config/auto.conf\`, \`include/config/auto.conf.cmd\`, \`include/config/kernel.release\`, \`include/generated/utsrelease.h\`, \`scripts/Makefile.modpost\`, and prebuilt helper launchers/binaries. No \`.ko\` files were found.

| File | SHA-256 |
|---|---|
| \`.config\` | \`e10291e5a463ccc59e8cd3197146b2ff558f466104c6c36084f7767475cbebb6\` |
| \`Module.symvers\` | \`6af70f19b62c56eea233222d9f8daebd3ce15826c952f1b250c5024b43779e97\` |
| \`include/config/kernel.release\` | \`7fc243f31769d191a8cbdbf0ca28de419ed54d18e3ebca526043edf94ad8b4ee\` |
| \`include/generated/utsrelease.h\` | \`e423fa99fa270ac711f2e879f8860a332fae3d53a57a18f336637eeecae7d2d1\` |

The config has \`CONFIG_MIPS=y\`, \`CONFIG_CPU_MIPS32_R2=y\`, \`CONFIG_MODULES=y\`, and \`CONFIG_MODULE_UNLOAD=y\`; \`CONFIG_MODVERSIONS\` is not set. Consequently the Module.symvers CRC values are all zero, but MODPOST still needs the actual exported symbol set. A zero CRC does not make missing cfg80211 exports irrelevant.

Observed absent paths/files include \`include/asm\`, \`include/linux/compiler-version.h\`, and root \`Kbuild\`. Do not manually create these or treat any one absence as proof the kernel tree is unusable. Establish what the proper x86-64 SDK preparation/build rules generate.

## Active kernel config fragments and merge sequence

The SDK's \`include/target.mk\` identifies the active config fragments as:

1. \`target/linux/generic/config-5.10\`
2. \`target/linux/ath79/config-5.10\`
3. \`target/linux/ath79/nand/config-default\`

The previously suspected \`target/linux/ath79/generic/config-default\` exists in the archive but is **not** included in the active merge sequence identified in this SDK. Do not add it to the reconstructed input merely because it exists.

The NAND fragment is relevant and must be retained. It includes NAND/UBI/UBIFS-related settings such as \`CONFIG_MTD_NAND=y\`, \`CONFIG_MTD_SPI_NAND=y\`, \`CONFIG_MTD_UBI=y\`, and \`CONFIG_UBIFS_FS=y\`.

The inspected merge commands are:

\`\`\`sh
perl "$KCONFIG" + + "$F1" "$F2" "$F3"
perl "$KCONFIG" 'm+' '+' "$FULL" /dev/null "$OVERRIDE"
\`\`\`

The first merges the active base fragments. The second merges the full target config with package-generated override entries. \`kconfig.pl\` performs fragment merging; it does not itself validate/normalize symbols against Kconfig.

The inspected \`Kernel/Configure/Default\` sequence:
1. Removes the kernel \`localversion\`.
2. Generates \`.config.target\` from \`$(LINUX_CONF_CMD)\`.
3. Appends top-level \`CONFIG_KERNEL_*\` selections after renaming them to \`CONFIG_*\`.
4. Appends the KALLSYMS settings.
5. Generates \`.config.override\` using \`package-metadata.pl kconfig\` and \`$(TMP_DIR)/.packageinfo\`.
6. Merges \`.config.target\` and \`.config.override\` into \`.config.set\`.
7. Applies \`Kernel/SetNoInitramfs\`: removes INITRAMFS lines, then appends \`CONFIG_INITRAMFS_SOURCE=""\` and disables \`CONFIG_INITRAMFS_FORCE\`.

No \`oldconfig\`, \`olddefconfig\`, \`syncconfig\`, or \`silentoldconfig\` invocation was found in the searched SDK configuration paths.

## ABI provenance and limits

OpenWrt derives the package kernel vermagic from the sorted active \`.config.set\` entries:

\`\`\`sh
grep '=[ym]' "$LINUX_DIR/.config.set" | LC_ALL=C sort | "$MKHASH" md5
\`\`\`

The archive contains the final normalized kernel \`.config\`, \`Module.symvers\`, \`include/config/auto.conf\`, \`include/config/auto.conf.cmd\`, and generated headers. The searched archive inventory did not contain original \`.config.set\`, \`.config.target\`, \`.config.override\`, or \`.vermagic\`.

The sorted-active hash calculated from the final SDK kernel \`.config\` is \`72655cf9d3962c317a81d9758682ef9c\`. This is a hash of the normalized final config, **not** the original \`.config.set\` and **not** the router package ABI.

The SDK's \`include/kernel.mk\` reads \`$(LINUX_DIR)/.vermagic\` when present and otherwise falls back to \`bcd3946ab03a646ea54610bdb622252d\`. The AR300M manifest declares kernel package \`5.10.176-1-bcd3946ab03a646ea54610bdb622252d\`, matching that fallback. No \`.vermagic\` was found in the inspected SDK/archive/builder trees. Thus the manifest/fallback match is not proof that the SDK independently calculated the router's expected hash.

A provisional reconstructed \`.config.set\` hash \`c27c1f0f14e493115dc32eb4b83f7ea7\` was generated while package metadata was empty; it is unreliable and must not be used as ABI evidence.

## Builder and Termux constraints

- The glbuilder checkout currently selects \`CONFIG_GL_MODEL_ar750=y\` and \`CONFIG_VERSION_ar750_4.3.6=y\`; this does not represent the AR300M model.
- The glbuilder repository is a wrapper/package builder, not the full OpenWrt source tree. It has no top-level \`target/\` tree or Linux source tree; its \`sdk/compile\` path prepares package SDK content rather than rebuilding the router kernel.
- Builder \`.config\` has 355 \`CONFIG_PACKAGE_*\` entries and no \`CONFIG_KERNEL_*\` entries.
- \`tmp/customer.tmp/.packageinfo\` is zero bytes because \`sdk/prepare\` failed on Termux hardlink \`EPERM\`. Do not rerun \`sdk/prepare\` as a workaround. The builder's \`scripts/config/confdata.c\` was changed from \`bcmp()\` to \`memcmp()\` for host compatibility; this is a host-only edit, not a kernel change.
- Termux is Android ARM64 (\`aarch64-unknown-linux-android24\`); the SDK toolchain is built for x86-64 Linux. The MIPS compiler entry point is a 272-byte Bash wrapper that invokes the SDK's \`ld-linux-x86-64.so.2\`. \`runas.so\`, \`.modpost.bin\`, and \`.fixdep.bin\` are also x86-64 binaries.
- Running the SDK compiler wrapper in Termux fails with \`Exec format error\` (exit 126). The target compiler emits MIPS code, but the compiler process itself requires an x86-64 Linux host.
- \`make ARCH=mips kernelrelease\` printed the recorded release but also emitted unsupported MIPS GCC options against Termux's aarch64 compiler. It did not build or validate anything.
- Use GitHub Actions \`ubuntu-22.04\` x86-64 for SDK builds. Keep Termux for inspection, checksums, config/source forensics and control.

## Relevant router manifest

The AR300M manifest \`board/ar300m/4.3.6/ar300m.manifest\` declares:

\`\`\`text
kernel - 5.10.176-1-bcd3946ab03a646ea54610bdb622252d
\`\`\`

This is the required package dependency. The SDK archive SHA is recorded in \`version_info.mk\`. Neither fact proves that the original \`.config.set\` is present in the archive.

## Next steps

1. On the x86-64 Actions runner, inspect/prepare the existing kernel tree without altering the Termux source copy.
2. Integrate the OpenWrt 22.03.4 mac80211/backports 5.15.92-1 source and required patches against this exact 5.10.176 kernel.
3. Build cfg80211/backports and make the genuine exported-symbol information available to RTL8812EU MODPOST.
4. Keep the kernel package ABI check strict; do not use the fallback hash as proof or fabricate a \`.vermagic\`.
5. Only after symbol resolution and ABI provenance are addressed, build and inspect the resulting IPK.
