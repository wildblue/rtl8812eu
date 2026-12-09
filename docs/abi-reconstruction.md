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

## Initial forensic result — run #74 artifact

The existing run #74 diagnostic ZIP (artifact 16187943747) was downloaded and
inspected directly. Its `.vermagic` is
`9d1155fa43593e4e80624b5d3e9933b3`, not the required router ABI. The recorded
cross-level comparison reports 1,894 active router runtime entries and 2,019
active CI `.config.set` entries. Comparing CI `.config.set` with the final
normalized CI kernel `.config` shows 132 active entries that do not survive
normalization. A source attribution check against the same artifact found 110
of those entries active in `.config.target` and 24 active in
`.config.override` (the two groups overlap).

This is not evidence that all 132 entries are wrong: OpenWrt calculates
`.vermagic` from `.config.set` before the final Kconfig normalization.
It does show exactly where to investigate next. The analyzer now accepts
`--target-config` and `--override-config` and emits
`config-source-provenance.csv`, mapping each runtime-vs-CI difference to
those two immediate source files. The automatic workflow includes these files
in the report.

The corrected provenance report attributes 108 of the 134 differing active
values to `.config.target` and 22 to `.config.override`, with no overlap in
the direct value comparison. The target-config group includes options named
for ARM, ARM64, PPC and x86 as well as MIPS options. Spot checks against the
pinned OpenWrt source revision `38ccc4768719c4a5f67e04383a299e17b6b825cb`
confirm entries such as `CONFIG_AEABI`, `CONFIG_ARM64_SW_TTBR0_PAN`,
`CONFIG_PPC_4K_PAGES`, `CONFIG_VMSPLIT_3G` and `CONFIG_X86_SYSFB` in
`target/linux/generic/config-5.10`. These are generic kernel config defaults,
not evidence that the ath79 image was built for those architectures. The
remaining question is whether the vendor SDK uses the same generic config
revision and whether its target/override inputs reproduce the expected hash.
Do not remove entries merely because they disappear from final `.config`.


## Tooling validation note

Python compilation and synthetic hash/difference smoke tests passed in an
earlier validation attempt. A clean final actionlint/validation workflow run
has not yet been confirmed; treat workflow validation as outstanding.


## Trigger failure diagnosis and successful rerun — 2026-12-09

The first push-triggered analysis failed at `actions/download-artifact@v4`
with `Unable to download artifact(s): Not Found`. Root cause: the push event
does not populate `github.event.workflow_run.id` or `inputs.run_id`, while
the download step omitted the fallback run ID. The concurrency group and
summary had a fallback, but the actual download did not. The workflow was
corrected so all run-ID references fall back to existing run
`48097721695`, and the manual-dispatch input now defaults to that ID.

Successful rerun:
[ABI analysis run #2](https://github.com/wildblue/rtl8812eu/actions/runs/48239233831)
completed successfully. It downloaded the original diagnostics, generated
the forensic reports, and uploaded forensic artifacts, including the latest successful-attempt ZIP
[artifact 16255706066](https://github.com/wildblue/rtl8812eu/actions/runs/48239233831/artifacts/16255706066).

The corrected exact comparison reports 134 active-symbol differences
between router runtime config and CI `.config.set` (the earlier 132 figure
was a mistaken comparison against final normalized config and should not be
used as the authoritative difference count). The CI hash remains
`9d1155fa43593e4e80624b5d3e9933b3`, not expected
`bcd3946ab03a646ea54610bdb622252d`. No single-symbol substitution among
the 134 differences produces the expected hash. The current report attributes
108 differing active values to `.config.target` and 22 to
`.config.override`, with no overlap in that direct value comparison.

Next action: compare the vendor SDK 4.3.6 original `.config.set`,
`.config.target` and `.config.override` against this CI artifact. Do not infer
that the 134 differences are all causal or simply remove them. The original
router `.config.set` remains the best missing evidence.


## Vendor SDK 4.3.6 source reconstruction — 2026-12-09

The CI build currently reconstructs OpenWrt 22.03.4 using the pinned
gl-infra-builder revision and a public profile. That is a reproducible build
environment, but it is not yet proven to reproduce the vendor SDK 4.3.6
configuration inputs. The 134-entry delta therefore cannot be attributed
solely to router package selections.

The existing `.github/workflows/probe-glinet-ar300m-sdk.yml` has been
expanded on `ci/gl-ar300m-nand` to retain the SDK's original
`.config.set`, `.config.target`, `.config.override`, full `.config`,
`.vermagic`, `kernel.release`, and `Module.symvers` files when present,
along with their paths and checksums. It remains a manual-dispatch workflow.
In the Actions UI, select **Probe GL.iNet AR300M vendor SDK**, choose branch
`ci/gl-ar300m-nand`, and run it. The default branch remains untouched.

The next comparison is deterministic: verify the SDK archive checksum, locate
the kernel 5.10.176 build tree, recompute the SDK `.config.set` hash using
the exact OpenWrt algorithm, and compare its target/override inputs against
the CI artifact. If the SDK contains the expected hash, use its exact config
inputs and source revisions as the build baseline. If it does not, inspect
the SDK's package metadata and generated config scripts before changing the
current CI profile.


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


## Local SDK reconstruction findings — 2026-12-09

### Correct active fragment sequence

Inspection of the vendor SDK's \`include/target.mk\` identifies the active fragment sequence as:

1. \`target/linux/generic/config-5.10\`
2. \`target/linux/ath79/config-5.10\`
3. \`target/linux/ath79/nand/config-default\`

The archive also contains \`target/linux/ath79/generic/config-default\`, but it is **not** included in the active sequence identified by \`include/target.mk\`. Earlier notes that treated it as an active AR300M fragment are superseded.

The base fragments are merged with:

\`\`\`sh
perl "$KCONFIG" + + "$F1" "$F2" "$F3"
\`\`\`

Package override merge:

\`\`\`sh
perl "$KCONFIG" 'm+' '+' "$FULL" /dev/null "$OVERRIDE"
\`\`\`

\`kconfig.pl\` merges fragment text; it does not run Kconfig symbol validation/normalization. The inspected \`Kernel/Configure/Default\` recipe generates \`.config.target\`, appends top-level kernel selections and KALLSYMS settings, creates \`.config.override\` from package metadata, merges to \`.config.set\`, then applies the no-initramfs filter/settings. No \`oldconfig\`, \`olddefconfig\`, \`syncconfig\`, or \`silentoldconfig\` call was found in the searched SDK configuration paths.

### Package metadata limitation

The separate glbuilder wrapper currently selects the AR750 model, not AR300M. Its \`.config\` has 355 \`CONFIG_PACKAGE_*\` entries and no \`CONFIG_KERNEL_*\` entries. The generated \`tmp/customer.tmp/.packageinfo\` is empty because \`sdk/prepare\` failed with Termux hardlink \`EPERM\`. A reconstructed \`.config.set\` hash of \`c27c1f0f14e493115dc32eb4b83f7ea7\` made with this empty metadata is provisional and **not valid ABI evidence**.

### SDK vermagic fallback

The SDK's \`include/kernel.mk\` reads \`$(LINUX_DIR)/.vermagic\`; if absent, it falls back to \`bcd3946ab03a646ea54610bdb622252d\`. The router manifest declares the same package ABI. No \`.vermagic\` file was found in the inspected SDK, builder, or Analysis trees. Matching the manifest to the fallback therefore does not prove that the SDK generated or retained the original router \`.config.set\`.

### Kernel tree and host execution evidence

The extracted kernel tree and exact hashes, config options, missing files, and Termux host limitation are recorded in [sdk-4.3.6-inspection.md](sdk-4.3.6-inspection.md). Key interpretation: Termux is ARM64 Android, while the SDK compiler wrapper and helper binaries are x86-64 Linux. The wrapper exits with \`Exec format error\`; a \`kernelrelease\` command that prints 5.10.176 while emitting unsupported MIPS flags is not evidence of a successful toolchain invocation.

### Wireless backports source reference

The exact OpenWrt source revision used for the target, \`38ccc4768719c4a5f67e04383a299e17b6b825cb\`, has \`package/kernel/mac80211/Makefile\` specifying backports \`5.15.92-1\`, source archive \`backports-5.15.92-1.tar.xz\`, SHA-256 \`d518e3614a0a8b635e7b7febf2a3ee1645a95d953fd353920ceee22f159f26f1\`, and separate cfg80211/mac80211 kernel packages. This recipe has been inspected but is not yet integrated into the vendor SDK workflow. The vendor workflow currently copies only the RTL8812EU package Makefile and does not stage/build the backports stack.

Next: adapt the matching backports recipe and patches to the vendor Linux 5.10.176 build tree, build the real cfg80211/backports modules, and supply their genuine symbol data to the driver MODPOST step. Do not bypass MODPOST or fabricate exports.
