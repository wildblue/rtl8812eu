# Release verification design — 2026-12-08

## Status

No release candidate exists. Full OpenWrt run #73 failed the ABI gate before driver compilation. Vendor SDK run #18 compiled the driver objects but failed MODPOST. There is no verified `.ko` or installable IPK to release.

## Required verification pipeline

The verifier must fail closed and produce a machine-readable report. Inputs must include the IPK, the separately staged module, the expected kernel package version, expected OpenWrt architecture, expected ELF class/endianness/machine, exact vermagic, and a provenance manifest.

### 1. IPK structure and control metadata

- Require a valid Debian `ar` archive with `debian-binary`, `control.tar.gz`, and `data.tar.gz`.
- Extract the control file without trusting filenames or shell glob order.
- Require `Package: kmod-rtl8812eu`.
- Require the expected package version/release and `Architecture: mips_24kc`.
- Parse `Depends` as comma-separated package constraints and require the exact kernel dependency:
  `kernel (= 5.10.176-1-bcd3946ab03a646ea54610bdb622252d)`.
- Reject missing, duplicate, malformed, or conflicting package metadata. Do not rewrite control metadata to make it pass.

### 2. Embedded module identity

- Locate exactly one `8812eu.ko` in `data.tar.gz`.
- Extract it to a temporary directory.
- Compare its SHA-256 byte-for-byte with the separately inspected `.ko`.
- Reject multiple module copies or a mismatch.

### 3. ELF and kernel compatibility

- Require ELF32, big-endian, MIPS machine type.
- Require exact `modinfo -F vermagic` equality to the expected target string, not merely a prefix match.
- Record `modinfo -F depends` and `modinfo -F alias`; check required USB aliases and dependencies are present.
- Verify that the module's undefined symbols resolve against the exact target kernel plus cfg80211/mac80211 backports symvers set. MODPOST must already have succeeded; the verifier must not suppress or repair unresolved symbols.

### 4. Checksums and provenance

The workflow must generate a provenance sidecar from trusted workflow context and build inputs:
- repository and workflow path;
- workflow run ID and attempt;
- branch and full commit SHA;
- source commit SHA for the driver;
- OpenWrt source revision and GL builder revision (full SHAs);
- vendor SDK URL and verified SHA-256, if that path is used;
- expected kernel package version and ABI;
- OpenWrt architecture and toolchain identity;
- package and module SHA-256 values;
- verifier version and verification timestamp.

The verifier must validate field formats, compare all expected values supplied by the workflow, and recompute package/module digests. A GitHub Actions artifact URL is a locator, not proof by itself; the run ID, commit and workflow identity must be bound into the sidecar.

### 5. Publication gate

- Run the verifier after package creation and before artifact publication.
- Upload unverified diagnostic artifacts separately from release candidates.
- Only publish a package artifact when all checks pass and the ABI gate passed earlier in the same run.
- Never use `--force-depends`, `--force-architecture`, ignored MODPOST errors, or metadata substitutions.
- Retain the report, provenance sidecar, control file, ELF report, vermagic, dependencies, checksums and source commit information with the package.

## Test matrix

Positive fixtures:
- valid MIPS big-endian ELF32 module;
- valid IPK control/dependency fields;
- exact embedded/staged module digest match;
- provenance fields matching the expected workflow/run/source revisions.

Negative fixtures:
- wrong package architecture;
- wrong/missing kernel ABI dependency;
- ELF64, little-endian, or non-MIPS module;
- wrong vermagic;
- embedded module differs from staged module;
- missing/duplicate module in data archive;
- bad package checksum or provenance digest;
- missing or malformed run ID, commit SHA, SDK digest, or workflow path.

## Current implementation decision

Keep the verifier as a separate workstream and add unit fixtures before wiring it into the build workflow. Existing PR #8 is historical prior work; inspect its current head and tests before duplicating or replacing it. The verifier must consume real package outputs and must never manufacture a successful result when the build or MODPOST failed.
