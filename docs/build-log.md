# Build log — current run ledger

_Last reviewed: 2026-12-04 (Europe/Berlin)_

This file is a compact ledger of recent, decision-relevant build results. It is not a transcript. The complete historical log is preserved at [archive/build-log-through-2026-12-04.md](archive/build-log-through-2026-12-04.md).

## Current target gate

- Required kernel package: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`
- Required ABI: `bcd3946ab03a646ea54610bdb622252d`
- Current result: **no verified compatible IPK**.
- Never relax the exact ABI check.

## Recent runs

| Run | Commit | Result | First blocking issue | Follow-up |
|---|---|---|---|---|
| #52 — [47309387165](https://github.com/wildblue/rtl8812eu/actions/runs/47309387165) | `e5541b5dd6e89dc5c36f2cc515dca854463cdcfd` | Failed, step 5 | `unsquashfs` exit 2 while extracting firmware rootfs; runner cannot create `/dev/console` device node | Use and validate unprivileged/no-device extraction; confirm opkg status import |
| #51 — [47308635317](https://github.com/wildblue/rtl8812eu/actions/runs/47308635317) | `3a43837882217795afd9eb000d191090954d4491` | Failed, step 5 | TAR extraction assumed `CONTROL` and `root` at archive root | Fixed by extracting full tree and locating files by name |
| #47 — [47259388811](https://github.com/wildblue/rtl8812eu/actions/runs/47259388811) | `b28d987ab2357691c0d6a8db55a54c09233400f6` | Failed, kernel ABI gate | Generated ABI `5b1d1437929b15ed5199c7cbc04b442b` differed from router ABI | Keep gate; further config provenance required |
| #33 — [47075451090](https://github.com/wildblue/rtl8812eu/actions/runs/47075451090) | `2ccceb23071234f85dd10d5db3074e566d1176a2` | CI build succeeded; target compatibility failed | Package ABI `dfa12458efebcf50327079c65701d158` differs from required `bcd3946ab03a646ea54610bdb622252d` | Artifact is invalid for this router; do not install |

## Run #52 evidence

- Job: `144960537107`
- Checkout, dependencies, and GL/OpenWrt source preparation passed.
- Firmware archive SHA-256 check passed:
  `7ef42aa65758a595b490b8c8e05df21d5d1b4b26736f67364ee5bdb6635e1e7b`.
- The archive's nested `CONTROL` and `root` were located; `BOARD=glinet_gl-ar300m-nand` check passed.
- `unsquashfs -f -d ... root` printed that it could not create `dev/console` because the runner is not superuser, extracted ordinary files, then returned exit code 2. Because the shell uses `set -e`, package inventory import and all build stages after extraction were skipped.
- Kconfig recursive dependency and feed warnings were emitted, but `make defconfig` had completed; they were not the terminal error in this run.
- The always-run ABI diagnostics upload found no files because the kernel build had not started.

## Next action

Correct the SquashFS extraction step for an unprivileged runner, preferably by disabling device-node extraction if supported by the installed `unsquashfs`. Validate that the extracted `usr/lib/opkg/status` exists and can be parsed. Then inspect the next workflow run from the first blocking error onward.

## Evidence standard

Every entry must identify the run ID, tested commit, terminal outcome, first genuine blocking error, and next action. Warnings that the build continues past must not be described as the failure. A successful package entry must also link to the artifact and record the results of the downloaded artifact inspection.
