# Review of package-verifier PR #8 — 2026-12-08

Reviewed draft [PR #8](https://github.com/wildblue/rtl8812eu/pull/8), head `cde6831534deb67db85f46b319f41f0a3e549c63`. A comment-only review was posted (review ID 6242409567); the PR remains open and unmerged.

## Confirmed strengths

- Uses Python's tarfile support for the OpenWrt 22.03 IPK outer tar.gz format. This is correct for the target generation; do not switch to Debian `ar` parsing for this target.
- Checks package name, architecture, exact kernel dependency, one embedded module, byte identity with the standalone module, ELF32/MIPS/big-endian, and SHA-256 reporting.
- Includes negative tests and an isolated test workflow; the prior run reported 11 passing tests.

## Required changes before integration

1. **Exact vermagic:** current implementation accepts any vermagic beginning with `5.10.176 `. Require equality to a caller-supplied expected full vermagic captured from the matching kernel build.
2. **Package version:** require exact package version/release, not just report the value.
3. **Checksums:** output digests and compare them with trusted workflow-side expected values or a provenance manifest; do not treat self-reported digests alone as verification.
4. **Provenance:** include repository, workflow path, run ID and attempt, branch, full commit SHA, driver source SHA, OpenWrt and GL builder SHAs, SDK SHA-256, expected kernel package/ABI, architecture, toolchain identity, package digest, module digest, and verifier version. Validate required field formats and compare values to the workflow context.
5. **Module metadata:** record and validate `modinfo -F depends` and `modinfo -F alias` in addition to vermagic. Preserve the exact outputs in the report.
6. **Control robustness:** reject malformed or duplicate required control fields instead of silently accepting the last occurrence.
7. **Coverage:** add tests for exact vermagic mismatch despite correct kernel release, wrong package version, malformed/duplicate control fields, missing/duplicate embedded module, invalid provenance, and expected checksum mismatch.

## Gate

Do not merge or wire into the authoritative workflow until the changes above are reviewed and tests pass. Do not mark the verifier production-qualified until it accepts a real candidate IPK produced after the strict ABI and MODPOST gates pass.
