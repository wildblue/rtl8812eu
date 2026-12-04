# GL-AR300M NAND U-Boot environment snapshot

_Captured from the owner's running GL-AR300M NAND router on 2026-12-04._

## Provenance and scope

The owner supplied the output of `fw_printenv` from the device identified by its OpenWrt banner as:

- Device: GL.iNet GL-AR300M NAND
- Hostname/banner: `GL-AR300M` / `wildblue-AP1`
- OpenWrt: `22.03.4`, revision `r20123-38ccc47687`
- BusyBox: `v1.35.0`
- Shell: BusyBox `ash`

This is a verbatim snapshot of the exported U-Boot environment values, not a validated recovery procedure. It supplements (and does not replace) the running kernel configuration and package inventory.

## Selected boot and network settings

| Variable | Captured value |
|---|---|
| `bootcmd` | `nboot 0x81000000 0 0` |
| `bootdelay` | `2` |
| `baudrate` | `115200` |
| `bootargs` | `board=ar300m console=ttyS0,115200 ubi.mtd=5,2048 root=/dev/mtdblock8 mtdparts=spi0.0:256k(u-boot)ro,64k(u-boot-env),128k(reserved),64k(art);spi0.1:2m(kernel),20m(rootfs),106m(data),22m@0x0(firmware) rootfstype=squashfs,jffs2 noinitrd` |
| `ipaddr` | `192.168.1.1` |
| `serverip` | `192.168.1.2` |
| `loadaddr` | `0x80800000` |
| `ethact` | `eth1` |
| `ethaddr` | `0x00:0xaa:0xbb:0xcc:0xdd:0xee` |
| `stdin` / `stdout` / `stderr` | `serial` |

## Flash and image variables

| Variable | Captured value |
|---|---|
| `uboot_addr` | `0x9f000000` |
| `uboot_size` | `0x00050000` |
| `uboot_name` | `uboot-gl-ar300m.bin` |
| `firmware_addr` | `0x9f050000` |
| `firmware_name` | `openwrt-gl-ar300m.bin` |
| `bootlimit` | `3` |
| `bootcount` | `0` |

These are U-Boot environment values. They are not independently verified flash geometry or permission to write to those addresses. In particular, do not infer that a downloaded image is safe to write merely because its filename matches.

## Captured command variables

The following values are retained as evidence only. They are **not instructions to execute**.

```text
lf=if ping $serverip; then tftp 0x80060000 $firmware_name && erase $firmware_addr +$filesize && cp.b $fileaddr $firmware_addr $filesize; if nand bad; then run dlf; fi; else echo ping $serverip failed; fi
rlf=if ping $serverip; then tftp $loadaddr $firmware_name && erase $firmware_addr +$filesize && cp.b $fileaddr $firmware_addr $filesize && echo OK!; else echo ERROR! Server not reachable!; fi
dlf=if ping 192.168.1.2; then echo ok; elif ping 192.168.1.2; then echo ok; elif ping 192.168.1.2; then echo ok; elif echo ping 192.168.1.2; then echo ok; elif echo ping 192.168.1.2; then echo ok; else echo ping finally failed; fi; tftp 0x81000000 openwrt-gl-ar300m.img && nand erase && nand write $fileaddr 0 $filesize
lu=if ping $serverip; then tftp $loadaddr $uboot_name && erase $uboot_addr +$uboot_size && cp.b $fileaddr $uboot_addr $filesize && echo OK!; else echo ERROR! Server not reachable!; fi
lc=tftp 0x80100000 config.bin && cp.b 0x9fff0000 0x81000000 0xffff && cp.b 0x80100000 0x81000000 0x40 && cp.b 0x80100000 0x81001002 0x06 && erase 0x9fff0000 +0xffff && cp.b 0x81000000 0x9fff0000 0xffff
```

**Destructive-operation warning:** `lf`, `rlf`, `dlf`, `lu`, and `lc` contain erase/copy/NAND write operations. `dlf` includes a full `nand erase`. Do not run these commands as a diagnostic, and do not adapt them for recovery without independently verifying the exact board revision, flash layout, image format, offsets, image checksum, and vendor recovery procedure. A wrong write can make the router unbootable or destroy its configuration.

The repeated ping tests and `elif echo` clauses in `dlf` are preserved exactly as printed; they have not been corrected or interpreted.

## Relevance to RTL8812EU build work

This snapshot records bootloader environment, serial console, network/TFTP defaults, and firmware-related variables. It does **not** establish:

- the kernel ABI hash or OpenWrt `.config.set`;
- the exact build toolchain or package feed revisions;
- module compatibility or whether an RTL8812EU package can be installed;
- a verified recovery image or safe flash-writing procedure.

The authoritative kernel/package target remains documented in [the development handoff](../development.md). Do not use this environment snapshot to change firmware or bypass the strict kernel ABI gate.

## Source integrity

The values above were transcribed from the owner's pasted `fw_printenv` output. No passwords were present in that output. The original serial output was supplied in the project conversation; this file is a structured transcription, not a binary backup of the U-Boot environment partition.
