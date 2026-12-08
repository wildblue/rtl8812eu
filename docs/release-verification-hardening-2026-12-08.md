# Release verifier hardening — 2026-12-08

## Implementation

The isolated verifier branch `work/package-verification` now enforces:

- OpenWrt 22.03 tar.gz IPK structure, unique archive members, one control file, and no duplicate required control fields.
- Exact package name, package version, architecture and exact kernel package dependency.
- Exactly one embedded `8812eu.ko`, byte-identical to the separately inspected module.
- ELF32, MIPS machine, big-endian.
- Exact full vermagic equality; a matching `5.10.176` prefix alone is rejected.
- Captured `modinfo` dependencies and USB aliases, with caller-supplied required dependency/alias checks.
- SHA-256 checksums for both IPK and module, checked against a workflow-generated provenance JSON sidecar.
- Provenance validation for repository, workflow path, run ID/attempt and URL, branch, full commit SHAs, driver/OpenWrt/GL builder revisions, SDK digest, expected kernel package/ABI, architecture, toolchain, package/module digests and verifier version.

The verifier fails closed and never installs a package or suppresses MODPOST errors.

## Test result

The isolated test workflow passed in [run 48082854644](https://github.com/wildblue/rtl8812eu/actions/runs/48082854644), commit `d4c69254c7734a3ac45c8a5e8a75a7c2ebdb7446`:
- 19 unit tests passed.
- Negative cases cover wrong package version/architecture/ABI, duplicate control metadata, ELF64/little-endian/non-MIPS, missing/duplicate module payload, vermagic mismatch despite the correct kernel release, missing required dependencies/USB aliases, and invalid provenance commit/URL/checksum.

## Remaining release qualification

- No real RTL8812EU IPK exists yet; the verifier has only synthetic test fixtures.
- The authoritative full OpenWrt workflow must generate a provenance sidecar from trusted GitHub context and build inputs, then invoke the verifier after the strict ABI and MODPOST gates pass.
- The expected full vermagic and required `modinfo` dependencies/USB alias patterns must be taken from the first genuine candidate module and reviewed before the release gate is wired.
- For stronger authenticity, add a GitHub artifact attestation or equivalent signature binding the artifact digest to the workflow identity; the JSON sidecar alone is structured provenance, not a cryptographic signature.

PR [#8](https://github.com/wildblue/rtl8812eu/pull/8) remains draft and unmerged.
