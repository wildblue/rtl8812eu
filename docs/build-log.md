# Build log — current run ledger

_Last reviewed: 2026-12-04 (Europe/Berlin)_

This file is a compact ledger of recent, decision-relevant build results. It is not a transcript. The complete historical log is preserved at [archive/build-log-through-2026-12-04.md](archive/build-log-through-2026-12-04.md).

## Notification pipeline

- The build workflow `.github/workflows/build-gl-ar300m-nand.yml` posts terminal status reports to [issue #1](https://github.com/wildblue/rtl8812eu/issues/1) using its `if: always()` notifier step.
- A ChatGPT scheduled check is configured daily at approximately 08:00 Europe/Berlin to inspect that feed and the underlying Actions run/logs, then notify this conversation only for new completed runs.
- Direct webhook delivery into this chat is not available in the current integration; the issue feed plus scheduled check is the supported bridge.

## Current target gate

- Required kernel package: `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`
- Required ABI: `bcd3946ab03a646ea54610bdb622252d`
- Current result: **no verified compatible IPK**.
- Never relax the exact ABI check.

## Recent runs

| Run | Commit | Result | First blocking issue | Follow-up |
|---|---|---|---|---|
| #59 — [47324841324](https://github.com/wildblue/rtl8812eu/actions/runs/47324841324) | `5447b04` | Running, source preparation | Removes the invalid append of the complete Linux kernel `.config` into OpenWrt's top-level package `.config` | Verify configuration step, then kernel ABI diagnostics |
| #58 — [47324558699](https://github.com/wildblue/rtl8812eu/actions/runs/47324558699) | `971bd4a` | Running, configuration step | Tests the newly supplied full kernel configuration with the previous workflow behavior | Earlier workflow revision still appends it to the wrong `.config`; compare with #59 |
| #56 — [47314806229](https://github.com/wildblue/rtl8812eu/actions/runs/47314806229) | `243ce37` | Running, dependency install | Tests in-workflow status notifier and extraction fix | Verify notification comment after completion; inspect kernel ABI |
| #55 — [47314475808](https://github.com/wildblue/rtl8812eu/actions/runs/47314475808) | `30cc3c1` | Running, cache restore; step 5 passed | Privileged SquashFS extraction, status-file discovery, package inventory import, and `make defconfig` all succeeded | Inspect kernel build and strict ABI gate |
| #54 — [47311907668](https://github.com/wildblue/rtl8812eu/actions/runs/47311907668) | `20f9315b652a4a0463272e6f94c7d7176038666a` | Failed, step 5 | `grep -q -no-dev` returned 1; installed unsquashfs does not advertise that option; extraction never ran | Fixed in `30cc3c1`; verify sudo extraction and status import |
| #53 — [47309444453](https://github.com/wildblue/rtl8812eu/actions/runs/47309444453) | `6269dc2026de5750096ee41b1f97e75fee9aec50` | Failed, step 5 | `unsquashfs` exit 2 because runner cannot create `/dev/console` | Replaced by privileged extraction in `30cc3c1` |
| #52 — [47309387165](https://github.com/wildblue/rtl8812eu/actions/runs/47309387165) | `e5541b5dd6e89dc5c36f2cc515dca854463cdcfd` | Failed, step 5 | Same unprivileged device-node extraction failure | Use no-device extraction |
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

## Fix committed; awaiting verification

Run #54 / commit `20f9315b652a4a0463272e6f94c7d7176038666a` failed at `unsquashfs -help 2>&1 | grep -q -- '-no-dev'` (exit 1). The Ubuntu 22.04 tool does not advertise this option; the extraction command itself was never reached. Commit `30cc3c126de97ae1228f372d44335a06df71a6f1` now uses `sudo unsquashfs -f` in the disposable runner-temp directory, then returns ownership to the runner. Next run must demonstrate successful extraction and successful package status inventory import before any build progress is claimed.

## Evidence standard

Every entry must identify the run ID, tested commit, terminal outcome, first genuine blocking error, and next action. Warnings that the build continues past must not be described as the failure. A successful package entry must also link to the artifact and record the results of the downloaded artifact inspection.
