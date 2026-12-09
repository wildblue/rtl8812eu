# GL.iNet AR300M SDK 4.3.6 inspection

This note records direct inspection of the checksum-pinned GL.iNet SDK archive from the Termux checkout. It complements [ABI reconstruction](abi-reconstruction.md).


## GL.iNet SDK 4.3.6 archive inspection — 2026-12-09

The locally inspected archive is the checksum-pinned vendor SDK:

- Archive: `sdk-ar300m-4.3.6.tar.xz`
- SHA-256: `bfc4e931ee33695ea9b5ee0c0d18d397f5e164d3a863c7619058d27a7530fbf9`
- HTTP-reported size: 114,838,756 bytes
- Archive root: `openwrt-sdk-ath79-nand_gcc-11.2.0_musl.Linux-x86_64/`
- Kernel tree: `build_dir/target-mips_24kc_musl/linux-ath79_nand/linux-5.10.176/`
- `include/config/kernel.release` contains `5.10.176`; generated headers identify Linux/mips 5.10.176.

The archive contains four relevant kernel config inputs:

1. `target/linux/generic/config-5.10`
2. `target/linux/ath79/config-5.10`
3. `target/linux/ath79/generic/config-default`
4. `target/linux/ath79/nand/config-default`

The generic ath79 fragment contains PHY, GPIO watchdog, I2C, switch PHY and related options. The NAND fragment is present and relevant; it enables NAND/UBI/UBIFS and supporting compression/reset options, including `CONFIG_MTD_NAND=y`, `CONFIG_MTD_SPI_NAND=y`, `CONFIG_MTD_UBI=y`, and `CONFIG_UBIFS_FS=y`. Do not omit `nand/config-default` when tracing the AR300M profile.

The archive also contains the final kernel `.config`, `Module.symvers`, `include/config/auto.conf`, `include/config/auto.conf.cmd`, and generated autoconfiguration headers. The searched archive inventory did not contain the original pre-normalization `.config.set`, `.config.target`, `.config.override`, or `.vermagic`. Therefore the archive has not yet supplied the exact source bytes used for the router package ABI calculation.

The sorted-active hash calculated from the SDK final kernel `.config` is `72655cf9d3962c317a81d9758682ef9c`. This is a hash of the normalized final config, **not** an SDK `.config.set` hash and must not be treated as the package ABI. The required router ABI remains `bcd3946ab03a646ea54610bdb622252d`.

The glbuilder checkout currently selects `CONFIG_GL_MODEL_ar750=y` and `CONFIG_VERSION_ar750_4.3.6=y`; this package-builder model selection is not evidence of an AR300M kernel configuration. The AR300M manifest `board/ar300m/4.3.6/ar300m.manifest` declares kernel package `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`, and `version_info.mk` records the SDK archive SHA above. The manifest confirms the expected package ABI but does not prove that the SDK archive retains the original `.config.set`.

The glbuilder repository is a wrapper/package builder, not the complete OpenWrt source tree: its checkout has no top-level `target/` tree or Linux source tree. Its `sdk/compile` path prepares a package SDK; it does not regenerate the router kernel. The downloaded archive is the ath79-nand SDK containing a prebuilt kernel build tree and its normalized `.config`.

### Next forensic steps

- Compare the four archived config fragments with the final SDK kernel `.config` efficiently, extracting the final config once rather than once per symbol.
- Inspect `scripts/kconfig.pl`, `include/target.mk`, and the SDK kernel configuration make rules to establish the exact fragment merge and normalization sequence.
- Search the archive inventory for alternate retained config snapshots or build metadata before attempting to regenerate `.config.set`.
- Do not modify the ABI gate or assume that a fragment entry missing from final `.config` was absent from pre-normalization `.config.set`.
