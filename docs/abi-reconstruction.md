# GL-AR300M kernel ABI reconstruction

Target: GL.iNet GL-AR300M NAND, OpenWrt 22.03.4, Linux 5.10.176,
ath79/nand, MIPS 24Kc. Required kernel package ABI:
`bcd3946ab03a646ea54610bdb622252d`.

## Important distinction

OpenWrt 22.03 derives `LINUX_VERMAGIC` from the MD5 of the sorted active
kernel configuration lines in Linux `.config.set`:

```sh
grep '=[ym]' "$LINUX_DIR/.config.set" | LC_ALL=C sort | mkhash md5
```

The exact byte stream is the matching `CONFIG_*=y` or `CONFIG_*=m` lines,
lexically sorted and terminated with a newline. Ordinary userspace package
choices do not automatically change this hash; kernel config fragments and
kernel-module selections can.

The captured `configs/gl-ar300m-nand-kernel.config` came from the running
router's `/proc/config.gz`. It is a valuable reference, but it is a
post-configuration runtime config, not proof of the original build's
pre-normalization `.config.set`. In particular, OpenWrt can carry
pre-normalization entries into `.config.set` that Kconfig later discards.
Do not claim the runtime config's independently calculated hash is the
router's package ABI.

## Automated workflow

`.github/workflows/analyze-gl-ar300m-abi.yml` listens for completion of the
full GL-AR300M build workflow and downloads its
`gl-ar300m-kernel-abi-diagnostics` artifact. It runs the lightweight analyzer
and uploads a separate `gl-ar300m-abi-forensics-<run-id>` artifact. It can
also be dispatched manually with a completed build run ID.

This analysis job does not compile the kernel, change configurations, relax
the ABI gate, or build/install the driver. It consumes the exact CI
`.config.set` saved by the build and compares it with the router runtime
config. Reports include:
- recomputed CI `.config.set` hash and active-entry counts;
- every active-symbol difference;
- a one-symbol-at-a-time sensitivity list, changing each differing symbol
  toward the router runtime value and recalculating the candidate hash;
- machine-readable JSON and CSV reports.

Single-change candidates are diagnostic only. A matching candidate would
still need validation against the original router build inputs. If no single
change matches, do not brute-force all binary combinations: that search grows
exponentially and the router runtime config is not a faithful source for
reconstructing the original `.config.set`.

## Evidence hierarchy and next actions

1. Best evidence: original router build's `.config.set`, or exact original
   `.config.target`, `.config.override`, profile/diffconfig, Kconfig
   fragments and resolved feed revisions sufficient to regenerate it.
2. Next best: firmware's kernel package metadata, exact firmware package
   inventory, vendor source/build revision, and build logs.
3. Diagnostic evidence: router `/proc/config.gz`, current SDK defaults,
   and CI-generated config comparisons.

After the forensic report, trace differences back to their producing source:
vendor profile, target config, kernel fragments, package metadata and
configuration-generation scripts. Change one source of truth at a time and
run the lightweight analysis before scheduling another full kernel build.

Never alter the expected ABI value or bypass the strict package dependency
check. A driver package is accepted only when its kernel dependency exactly
matches `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`, with the expected
MIPS big-endian module architecture and matching module vermagic.
