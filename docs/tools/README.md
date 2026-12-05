# OpenWrt helper tools

These scripts are intended for Termux and ordinary Linux shells. They do not modify firmware, router settings, or input configuration files.

## Install in Termux

From the repository root:

```sh
install -m 755 docs/tools/owrt-abi "$PREFIX/bin/owrt-abi"
install -m 755 docs/tools/owrt-config-find "$PREFIX/bin/owrt-config-find"
```

If `install` is unavailable, copy each file into `$PREFIX/bin/` and run `chmod 755` on it.

## 1. Calculate the kernel ABI

```sh
owrt-abi /path/to/.config.set
```

The default comparison value is the GL-AR300M's installed kernel ABI:

`bcd3946ab03a646ea54610bdb622252d`

An alternate reference can be supplied:

```sh
owrt-abi /path/to/.config.set 0123456789abcdef0123456789abcdef
```

The script implements the OpenWrt active-entry hash procedure:

```sh
grep '=[ym]' CONFIG_FILE | LC_ALL=C sort | mkhash md5
```

It falls back to `md5sum` or `md5` when `mkhash` is unavailable. A mismatch does not prove a candidate is wrong: the input must be the original pre-Kconfig `.config.set`, not merely the running kernel's final `.config`.

Exit status: 0 = match, 1 = mismatch, 2 = usage/input/tool error.

## 2. Find configuration candidates

```sh
owrt-config-find ~/glinet
```

Optional arguments are maximum file size in MiB and number of results:

```sh
owrt-config-find ~/glinet 100 100
```

The finder checks likely config filenames, counts active and total Kconfig symbols, and ranks MIPS/ath79 matches. The score is a search aid, not proof that a file belongs to the exact GL.iNet firmware build.

## Target file to locate

For this project, the strongest candidate is the original file from the exact GL.iNet 4.3.31 build:

`build_dir/target-mips_24kc_musl/linux-ath79_nand/linux-5.10.176/.config.set`

Useful companion files include `.config.target`, `.config.override`, final `.config`, and `.vermagic`.


## Important target compatibility warning

The supplied PDF describes the **upstream OpenWrt 22.03.4** ath79/nand build, not the customized GL.iNet 4.3.31 kernel build. Upstream's published kmod repository is keyed by ABI `5.10.176-1-5c9be91b90bda5403fe3a7c4e8ddb26f`; this router requires `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. Same kernel version and target do not make those ABI hashes interchangeable.

Use the PDF's procedure only for an upstream OpenWrt control build or a driver-source compilation test. Do not install its resulting IPK on the GL.iNet router. For a target-compatible package, the build environment must reproduce the router's exact vendor ABI first.
