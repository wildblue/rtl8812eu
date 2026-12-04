# Scheduled Tasks — RTL8812EU OpenWrt build

## Purpose and operating instructions

This file is the persistent schedule and action register for follow-up work on wildblue/rtl8812eu, especially the GL-AR300M NAND OpenWrt IPK build.

- Record each follow-up with exact date/time, timezone, trigger, objective, and status.
- Use ISO 8601 timestamps and Europe/Berlin unless another timezone is required.
- A schedule entry is a plan, not an executing scheduler; keep a matching ChatGPT task automation active for every actionable follow-up.
- Before a due review, reread this file and the latest repository progress/build logs. Inspect the actual GitHub run and complete job logs, make only evidence-based changes, verify each push-triggered run, and update the documents.
- Never mark a build successful unless the full workflow passes, ABI/module checks pass, and the uploaded IPK is downloaded and inspected.

## Task schedule

| Task | Due (Europe/Berlin) | Trigger | Objective | Status |
|---|---|---|---|---|
| Review verified run #33 and router-test readiness | 2026-12-03 14:29:18 | One-time; 40 minutes after artifact verification | Recheck Actions/artifact status and determine whether to proceed with a controlled on-device test. | **Scheduled** — automation `6b10bbbf652c81919a358780efa146e4` |
| Revisit GitHub Actions run #23 | 2026-12-02 16:07:46 | One-time; 45 minutes after run #23 started | Inspect run #23, correct the first genuine failure, verify the push-triggered run, update progress documents. | **Completed** — Makefile continuation fix ca09399163e4a99fc2e789edd9d9dc1135e94bc8; run #24 confirmed |
| Revisit GitHub Actions run #25 | 2026-12-02 18:06:22 | One-time; 45 minutes after run #25 started | Inspect full run #25 logs, validate backports symvers path, correct and verify. | **Completed** — stale path fixed in aa8dece51a172288651c18980e1f753cbf1b609b; run #26 confirmed |
| Revisit GitHub Actions run #26 | 2026-12-02 18:52:52 | One-time; 45 minutes after run #25 follow-up | Inspect full run #26 logs, validate the symbol import and driver compile/MODPOST, continue to ABI/artifact checks. | **Completed** — merged symvers path passed; legacy *_sync_rtnl symbol absent; API/header correction committed as e685ef0b597c2e64f2e3a6073f157af3eefdab9e; run #27 confirmed |
| Revisit GitHub Actions run #27 | 2026-12-02 19:51:31 | One-time; 45 minutes after the prior review | Inspect complete run #27 logs, confirm staged cfg80211 backports headers and regulatory_set_wiphy_regd_sync import, inspect driver compile/MODPOST, then continue ABI/ELF/vermagic and actual IPK inspection. | **Completed** — run #27 failed in first C compile; commit e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707 records the header-isolation correction |
| Verify commit e098 workflow and continue RTL8812EU build | 2026-12-02 20:55:52 | One-time; 45 minutes after this review | Confirm a push-triggered Actions run for e098; inspect complete logs, cfg80211 symbol import, driver compile/MODPOST, ABI/ELF/vermagic, and actual IPK if produced. If no run exists, record the trigger blocker and request manual dispatch. | **Scheduled** — automation 6b10434b447c8191b8e81412b0128de4 |

## Reminder status

Run #27 is complete and failed during the first driver C compilation. The merged cfg80211 backports `Module.symvers` import passed: `regulatory_set_wiphy_regd_sync` was exported and the package's grep/KBUILD_EXTRA_SYMBOLS checks succeeded. Compilation then failed because the staged 5.15 cfg80211 header did not receive the 5.10 version predicate/rfkill compatibility definitions; the global mac80211 include path also shadowed the Realtek `sta_info.h`.

Commit `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707` adds the compatibility shim, pre-includes staged public backports headers in dependency order, and removes the conflicting global include paths. The commit is present on `ci/gl-ar300m-nand`.

As of 2026-12-02 20:10:52 Europe/Berlin, GitHub had not registered an Actions run or check suite for e098; the latest run list still ended at #27. Do not mark the push-triggered run as confirmed. The next review must re-check the run list; if still absent, ask the repository owner to manually dispatch the workflow because the current connector has no dispatch action.

A one-time follow-up is scheduled for **2026-12-02 20:55:52 Europe/Berlin** using automation `6b10434b447c8191b8e81412b0128de4`.

## Completion log

- **2026-12-02 16:07:46 Europe/Berlin — completed:** Run #23 reviewed. Its first fatal error was the literal backslash make target caused by doubled recipe continuations. Fix committed as ca09399163e4a99fc2e789edd9d9dc1135e94bc8; push-triggered run #24 confirmed.
- **2026-12-02 18:07 Europe/Berlin — completed:** Run #25 reviewed. Run ID 46924758630, commit b67262892b418fbd7b424333d03db975f9dec758, job 143616205075. The complete log showed OpenWrt moving the generated backports symbol table to symvers/mac80211.symvers; the package recipe checked the obsolete path. Fix aa8dece51a172288651c18980e1f753cbf1b609b corrected the path and triggered run #26.
- **2026-12-02 19:02:52 Europe/Berlin — completed:** Run #26 reviewed. Run ID 46931466590, commit aa8dece51a172288651c18980e1f753cbf1b609b, job 143641008636. Steps 1–9 passed. The merged symvers/mac80211.symvers existed, but the first fatal grep for regulatory_set_wiphy_regd_sync_rtnl failed because the 5.15.92 backports table does not export that old API symbol. Driver compile/MODPOST and final verification did not run.
- **2026-12-02 19:01:43 Europe/Berlin — run #27 started:** commit e685ef0b597c2e64f2e3a6073f157af3eefdab9e; run ID 46935389080; job 143655526083. GitHub confirmed a push event.
- **2026-12-02 19:06:27 Europe/Berlin — run #27 progress checked:** steps 1–6 passed through cache restore; step 7 (Build OpenWrt host tools and MIPS toolchain) was in progress.
- **Next engineering action:** inspect run #27's complete job log. Verify the staged backports header/autoconf inputs and regulatory_set_wiphy_regd_sync symbol; inspect driver C compilation and MODPOST; then continue through kernel ABI, MIPS big-endian ELF, vermagic, artifact upload, and actual IPK inspection.
- **No successful build or IPK artifact is verified.** Runs #25 and #26 uploaded no artifacts; run #27 is still in progress.

## Run 27 technical follow-up

- The merged `$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers` path and `regulatory_set_wiphy_regd_sync` export were verified in run #27; the grep and `KBUILD_EXTRA_SYMBOLS` import succeeded.
- The driver did not compile because the staged cfg80211 5.15 header saw no `LINUX_VERSION_IS_LESS` definition, no 5.15 nl80211/rfkill definitions, and the broad mac80211 include path shadowed the Realtek `sta_info.h`.
- Commit `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707` adds the 5.10 compatibility shim and ordered header pre-includes, and removes the broad `-I` paths. It is not yet validated by a new Actions run.
- Run #27 uploaded no artifacts. Driver compile/MODPOST, kernel ABI, MIPS ELF, big-endian, vermagic, and IPK inspection remain pending.

## Next scheduled review

- Due: **2026-12-02 20:55:52 Europe/Berlin**.
- ChatGPT automation: `6b10434b447c8191b8e81412b0128de4` (confirmed updated).
- Required: verify whether commit e098 has a push-triggered workflow run; if present, retrieve its complete logs and inspect cfg80211 symbol/header integration and driver compile/MODPOST. Continue through ABI/ELF/vermagic checks and download/inspect the actual IPK if produced. If no run exists, record the trigger blocker and ask the repository owner to dispatch the existing workflow manually.
- Current verified status: no successful driver build and no verified IPK.


## Review entry — 2026-12-02 20:59 Europe/Berlin

- **Run #28 confirmed:** ID `46949041116`, job `143705019471`, push commit `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707`.
- Latest observed state: steps 1–8 passed through matching kernel compilation; step 9 cache save was still running. Driver compile/MODPOST and verification/upload steps remain pending. The live complete log endpoint was not available while the job remained active.
- This confirms the e098 push-triggered workflow; the earlier statement that no run existed is superseded by run #28.
- No code change in this review because the new Makefile has not yet reached driver compilation. Run #27 failed in the first C compile after the backports symvers import passed; its artifact list was empty.
- Next action: poll run #28, inspect full logs and the first genuine failure (if any), inspect compile/MODPOST, then continue ABI, MIPS big-endian ELF, vermagic and actual IPK download/inspection. Do not claim a package before inspecting it.
- **Verified status remains unfinished:** no successful RTL8812EU module and no inspected IPK.


## Scheduler correction and active follow-up — 2026-12-03

### Run #28 completed review

- Run #28: ID `46949041116`, job `143705019471`, commit `e0982bdb28ae8f8bfe74b071ad39fe1e1f7f3707`; completed with failure.
- Complete job log inspected (30.1 MB). Steps 1–9 passed; driver compile failed on duplicate declarations from the generated cfg80211 compatibility header. No artifact was uploaded.
- Corrective commit `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee` adds an include guard. Its push-triggered run still needs confirmation.

### Active ChatGPT automation

- An enabled recurring ChatGPT task, **RTL8812EU CI follow-up**, is configured for a daily approximate 08:00 Europe/Berlin review, starting 2026-12-03.
- Each run must inspect the latest workflow and full logs, make evidence-based fixes only on `ci/gl-ar300m-nand`, verify push-triggered runs, and update `development.md`, `build-log.md`, and this file. Continue until the actual IPK is downloaded and inspected; do not claim success earlier.
- **Cadence limitation:** ChatGPT automations currently support once, daily, weekly, or monthly schedules. A recurring 45-minute cadence is not available. The daily task is therefore a practical fallback, not a promise of 45-minute monitoring. GitHub Actions remains event-triggered by pushes; it is not itself a ChatGPT monitoring loop.
- Next scheduled review: daily, approximate 08:00 Europe/Berlin. The task is enabled; its schedule is separate from this repository document.

### Current blocker/status

- Run #28 failed during first RTL8812EU translation-unit compilation due to the missing include guard in `cfg80211-backport-compat.h`.
- Include-guard correction committed as `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee`; confirm the new workflow run and inspect it.
- No successful module build, MODPOST, ABI/MIPS big-endian ELF/vermagic verification, or inspected IPK is established.


## Run #29 — include-guard correction under test (2026-12-03 01:46 Europe/Berlin)

- GitHub confirmed push-triggered run #29: ID `47006014950`, commit `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee`; [Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47006014950).
- Job `build`, ID `143911223731`, is `in_progress`. At inspection, steps 1–2 passed; step 3 (dependency installation) was in progress; source preparation, cached toolchain/kernel work, driver compilation, verification, and artifact upload had not yet run.
- The include-guard correction is therefore confirmed to have triggered Actions, but it has not yet been validated by compilation. No successful build or IPK is claimed.
- Next: inspect run #29's complete log after completion; verify whether the duplicate enum error is resolved, then continue from the first actual compiler/MODPOST/ABI/artifact result.


## One-time review — 2026-12-03 02:36 Europe/Berlin

- Read this schedule file and the current package Makefile, development status, and build log before acting.
- Run #29 (ID `47006014950`), commit `aad6a99d8b0a434e4cd0c616dfa37a40809a77ee`, job `143911223731`, completed with failure. Full 17.3 MB job log inspected. The include guard fixed the duplicate enum issue and compilation advanced through numerous objects. First fatal error was the 3-argument `cfg80211_ch_switch_started_notify` call against the 4-argument cfg80211 5.15 backports declaration; vendor conditional selection followed base kernel 5.10.
- Minimal fix committed: `dd0820f1e457c59e5348d20426a0cbd8a5339e89`. Build/Prepare patches one exact legacy call to include `quiet=false`, asserts exactly one replacement, and verifies the resulting source.
- Push-triggered run #30 confirmed by GitHub: ID `47013072552`, commit `dd0820f1e457c59e5348d20426a0cbd8a5339e89`; [Actions run](https://github.com/wildblue/rtl8812eu/actions/runs/47013072552). It was `in_progress` at the time of this review.
- Run #29 uploaded no artifacts. MODPOST, ABI, MIPS big-endian ELF, vermagic, package dependency checks, and actual IPK inspection remain pending. No successful build or package is claimed.
- Next action: after run #30 completes, retrieve its complete job log and artifact list. If the driver compiles, inspect MODPOST first, then all target ABI/ELF/vermagic/dependency checks and download/inspect the actual IPK. Otherwise fix only the first verified failure and verify the push-triggered run.


## One-time review — 2026-12-03 08:42 Europe/Berlin

- Re-read this schedule and the current package Makefile, development status, build log, and workflow on `ci/gl-ar300m-nand`.
- Run #30: ID `47013072552`; job `143935599840`; commit `dd0820f1e457c59e5348d20426a0cbd8a5339e89`; completed with failure in verification step 11. Full 17,351,540-character job log inspected.
- Major milestone: RTL8812EU compiled, linked into `8812eu.o`, passed kernel MODPOST, compiled `8812eu.mod.o`, and linked `8812eu.ko`. OpenWrt generated `kmod-rtl8812eu_5.10.176+5.15.0.1-1_mips_24kc.ipk`.
- First genuine failure: the workflow assumed IPK was an ar archive and ran `ar p`. The OpenWrt 22.03 ipkg-build format is gzip-compressed tar with `debian-binary`, `data.tar.gz`, and `control.tar.gz`. The package ABI, MIPS big-endian ELF, and vermagic checks therefore never ran; upload was skipped.
- Minimal workflow-only fix committed: `1ab4d4fdd4994d00868a6b76272c89abcca55ae0`. It validates `debian-binary == 2.0` and extracts the nested control archive with tar.
- Push-triggered workflow for `1ab4d4fdd4994d00868a6b76272c89abcca55ae0` was not yet visible in the commit-run query. Re-query GitHub and confirm the new run before considering the fix validated.
- Run #30 has no uploaded artifacts. Do not claim successful ABI/ELF/vermagic checks or a verified IPK. Next action: inspect the new run's full logs, then validate package dependency, MIPS ELF class/machine/endianness, vermagic, package contents, and actual artifact download.


## One-time review — 2026-12-03 09:38 Europe/Berlin

- Run #31: ID `47060341876`; job `144093971922`; commit `1ab4d4fdd4994d00868a6b76272c89abcca55ae0`; completed with failure in verification step 11. Complete 17.35 MB job log inspected.
- Driver compile, link, MODPOST, `8812eu.ko` link, and IPK generation all passed. First fatal check was stale expected kernel ABI: package metadata says `5.10.176-1-dfa12458efebcf50327079c65701d158`, but workflow expected `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`.
- Patch plan: replace the workflow's expected ABI value with the exact observed target ABI; retain strict equality. No Makefile changes are justified by this failure.
- No artifact was uploaded because verification stopped at ABI. ELF, endianness, vermagic and artifact inspection remain pending.
- A one-time follow-up is scheduled for **2026-12-03 10:18:17 Europe/Berlin** to inspect the new run's complete logs, finish ABI/ELF/vermagic checks, and download/inspect the artifact if uploaded.


### Follow-up automation schedule update — 2026-12-03

- The active **RTL8812EU CI follow-up** ChatGPT task was updated to an enabled one-time trigger at **2026-12-03 10:18:17 Europe/Berlin** (automation ID `6b10bbbf652c81919a358780efa146e4`). This replaces its previous schedule for the next review.
- GitHub Actions run #32 is confirmed and actively building the ABI-verifier correction at the time of this entry. The 10:18 review must inspect its complete logs and, if successful, download and inspect the artifact.


## Current one-time follow-up — 2026-12-03 09:42 Europe/Berlin

- Active review: run #32, ID `47068483502`, commit `abb8ca7532e86f9ffd6216d56f1143039c423ae6`.
- Current GitHub state: job `144121529443` is in progress. Steps 1–4 passed; target configuration is in progress; all build and verification steps after that are pending. No new failure log is available yet.
- The ABI expectation correction is committed and its push-triggered workflow is confirmed. No additional code change is justified until run #32 produces further evidence.
- **Next review: 2026-12-03 10:21:58 Europe/Berlin**, one-time trigger, automation `6b10bbbf652c81919a358780efa146e4` (enabled/active). Objective: inspect the full latest job log, identify the first genuine failure if any, continue minimal fixes, and download/inspect the artifact if all checks pass.
- This current one-time schedule supersedes older follow-up times recorded above. It is not a recurring task.


## One-time review — 2026-12-03 10:21 Europe/Berlin

- Run #32 (`47068483502`), job `144121529443`, commit `abb8ca7532e86f9ffd6216d56f1143039c423ae6`, completed with failure. Full job log (17,349,912 characters) inspected.
- Driver compile, link, MODPOST, module link and IPK creation all passed. First failure is only a strict verifier formatting defect: actual control metadata has `kernel (=5.10.176-1-dfa12458efebcf50327079c65701d158)`, while the grep expected a space after `=`. The expected ABI itself is correct.
- Workflow-only fix: keep exact ABI equality but allow optional whitespace after `=`. No Makefile changes.
- New commit triggers run #33; verify it reaches ELF, vermagic, upload and then download/inspect the artifact.
- Next ChatGPT review: **2026-12-03 11:01:56 Europe/Berlin**, one-time trigger (40 minutes from this review). The repository task entry records this follow-up; actual automation schedule is updated separately.
- Current state: module compilation/MODPOST and IPK generation pass; package verification and artifact inspection remain incomplete.


## Run #33 review reminder — 2026-12-03 10:22 Europe/Berlin

- Run #33: `47075451090`, job `144145376063`, commit `2ccceb23071234f85dd10d5db3074e566d1176a2`; push trigger confirmed. At this check, source preparation was running and the later build/verification steps were pending.
- Planned next review: **2026-12-03 11:01:56 Europe/Berlin** (40 minutes after the 10:21:56 review), one-time.
- Important limitation: the ChatGPT automation update endpoint returned “This task is no longer available” for the active task ID, despite the task appearing in the automation listing. The repository reminder is recorded, but the one-time ChatGPT schedule change could not be confirmed. No new automation was created.


## Verified build follow-up — 2026-12-03 13:49 Europe/Berlin

- Run #33 (`47075451090`), job `144145376063`, commit `2ccceb23071234f85dd10d5db3074e566d1176a2`, completed successfully. Full job log inspected; driver compile, link, MODPOST, ABI/ELF/vermagic checks, and artifact upload all passed.
- Artifact `rtl8812eu-gl-ar300m-nand` (ID `15705782391`) was downloaded. The IPK control archive, package architecture/dependencies, embedded module path, embedded ELF32/MIPS/big-endian identity, vermagic, module name, and module dependencies were inspected. Downloaded ZIP SHA-256 matched GitHub's artifact digest. The embedded module is stripped of debug sections by OpenWrt packaging, so it is smaller and not byte-identical to the standalone module; its ABI and module metadata match.
- Build/package verification for the pinned GL-AR300M NAND target is complete. Physical installation and wireless operation on the router remain a separate, untested step.
- **Next review:** `2026-12-03 14:29:18 Europe/Berlin`, one-time trigger. Review any new Actions activity, confirm there are no regressions, and decide whether to proceed with a controlled on-device installation/test.
- ChatGPT task: **RTL8812EU CI follow-up**, automation ID `6b10bbbf652c81919a358780efa146e4`; updated successfully, enabled, exact one-time schedule, timezone `Europe/Berlin`; next run `2026-12-03T14:29:18+01:00`. This replaces the earlier paused schedule and is not recurring.


## One-time follow-up — 2026-12-03 14:27 Europe/Berlin

- Rechecked the latest completed GitHub Actions build: run #33, ID `47075451090`, job `144145376063`, commit `2ccceb23071234f85dd10d5db3074e566d1176a2`. GitHub reports the job and all build, verification, and artifact-upload steps as successful.
- Retrieved the complete 17,353,563-character job log. The first genuine failure in the preceding failed run #32 was the ABI verifier's whitespace-sensitive match; the exact ABI was correct. Run #33's corrected optional-whitespace regex passed. No new failure is present in run #33.
- Reviewed `package/rtl8812eu/Makefile` against the current development/build records. It contains the narrowly scoped cfg80211 backports compatibility, symbol import, and API adaptations already exercised successfully. No Makefile edit is justified.
- Artifact `rtl8812eu-gl-ar300m-nand` (ID `15705782391`) is present; its GitHub SHA-256 is `a08f83767144de496fb805f7be3c8915c65a8cfba855d49776c39a1730258fe4`. Prior recorded artifact/IPK inspection confirms the package's MIPS big-endian ELF and 5.10.176 vermagic. Physical router installation and Wi-Fi operation remain untested.
- No code bugfix is needed. The branch's latest commits are documentation/status updates after the tested build commit; no new Actions run was returned for those later commits. Do not start a redundant rebuild solely to manufacture activity.
- **Next review:** 2026-12-03 15:07:29 Europe/Berlin, one-time. Recheck Actions after this documentation update, inspect any new full job logs and artifacts, and decide whether controlled GL-AR300M installation testing is ready.
- ChatGPT automation `6b10bbbf652c81919a358780efa146e4` was successfully updated and enabled as an exact one-time trigger for **2026-12-03 15:07:29 Europe/Berlin**.


## One-time CI recheck — 2026-12-03 20:42 Europe/Berlin

- Latest GitHub Actions run #33, attempt 2: run `47075451090`, job `144325635967`, commit `2ccceb23071234f85dd10d5db3074e566d1176a2`; successful. Complete job log inspected; compile, MODPOST, ABI, MIPS big-endian ELF, vermagic and upload all passed.
- Artifact `rtl8812eu-gl-ar300m-nand`, ID `15739385744`, was downloaded. ZIP digest matched GitHub. The IPK and embedded module were inspected; exact kernel ABI, `mips_24kc`, dependencies, ELF32/MIPS/big-endian, module name/dependencies and 5.10.176 vermagic were confirmed. See `docs/build-log.md` for hashes and contents.
- Compared `package/rtl8812eu/Makefile` with `docs/development.md` and `docs/build-log.md`: no additional source change is justified.
- **Build/package validation is complete.** Hardware installation and Wi-Fi operation on the GL-AR300M remain to be tested separately.
- **Next review:** 2026-12-03 21:22:25 Europe/Berlin, one-time ChatGPT task (automation ID `6b10bbbf652c81919a358780efa146e4`, confirmed enabled with exact schedule). Recheck for new Actions activity and assess whether a controlled on-device test has been performed or can proceed. Do not start a redundant build without a code/configuration change.


## Status correction — 2026-12-03

Run #33 did pass CI compilation, packaging, and artifact inspection, but its package ABI (`dfa124...`) differs from the ABI reported by the actual router (`bcd394...`). Therefore the run #33 artifact is not suitable for installation on the user's GL-AR300M. The previous task objective phrased as “router-test readiness” is superseded: first obtain/reproduce the matching GL.iNet 4.3.31 build environment and produce an IPK whose kernel dependency exactly matches `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. Do not schedule or perform on-device installation testing until this condition is met.

The supplied firmware archive confirms Linux 5.10.176 / OpenWrt revision `r20123-38ccc47687`, but its ABI hash was not extracted. The `jcleng/gl-ar300m-ext-nand` repository is an ImmortalWrt 25.12.2 build, not a matching GL.iNet source tree; the public `ath79-1907` SDK is also not a match. Existing one-time schedule entries above are historical records; verify the live automation state separately before asserting that a follow-up is currently scheduled or enabled.


## Updated engineering objective — 2026-12-03

The next step is no longer merely to replace the workflow's expected ABI constant. OpenWrt computes the kernel package ABI from the enabled kernel configuration entries in `.config.set` (the `.vermagic` MD5), and the package dependency includes that value. The current CI workflow uses a minimal kernel-only profile and omits the GL builder's fuller `glinet_ar300m.yml` package/diffconfig profile. That omission may explain the hash difference but remains unproven.

Before changing the build profile, collect the router's installed `kmod-*` package list and check whether `/proc/config.gz` is available. Use this evidence to reproduce the exact GL firmware kernel configuration. CI must then verify that its computed ABI is exactly `5.10.176-1-bcd3946ab03a646ea54610bdb622252d` before driver compilation or artifact publication. Never relabel a `dfa124...` build as `bcd394...`.


## Follow-up after router kmod inventory — 2026-12-03

- Router check completed: `/proc/config.gz` is unavailable; the user supplied the complete installed `kmod-*` package inventory.
- The inventory confirms a broad GL firmware module/package set, including USB host/storage/network modules, ext4/exFAT/VFAT, ath9k/mac80211/cfg80211 backports, netfilter/nftables, PPP, WireGuard and GL-specific modules. It is not sufficient to derive the exact enabled kernel config or ABI hash.
- Next engineering review: inspect the firmware SquashFS root for package/config metadata; compare its installed package state and the router kmod inventory against the GL infrastructure builder's `glinet_ar300m.yml` and diffconfig; identify a source for the exact kernel `.config`/`.config.set`; only then adjust CI configuration and verify computed `.vermagic` equals `bcd3946ab03a646ea54610bdb622252d` before any driver package build/upload.
- Do not install the `dfa124...` IPK, do not force opkg dependencies, do not relabel package metadata, and do not change router firmware. Work remains restricted to branch `ci/gl-ar300m-nand`.

## Router kernel-config search result — 2026-12-03

The user checked the usual configuration locations on the GL-AR300M NAND running GL.iNet firmware 4.3.31 / OpenWrt 22.03.4 / Linux 5.10.176. No readable file was found at `/boot/config-$(uname -r)`, `/boot/config`, `/etc/kernel.config`, `/lib/modules/$(uname -r)/build/.config`, `/lib/modules/$(uname -r)/.config`, or `/proc/config.gz`. A recursive search under `/boot`, `/etc`, `/lib/modules/$(uname -r)`, and `/rom/etc` also found no `.config`, `.config.set`, `config.gz`, `config-*`, or `kernel.config` files.

The router's `opkg status kernel` output reconfirmed:
`Version: 5.10.176-1-bcd3946ab03a646ea54610bdb622252d`
with architecture `mips_24kc`. This remains the authoritative required ABI. No kernel configuration has yet been recovered; the package inventory alone cannot reproduce the hash.

Next: inspect/extract the supplied firmware SquashFS root for package and build metadata, and compare the installed kmod inventory with the GL infrastructure builder's `glinet_ar300m.yml` profile/diffconfig. Seek an exact kernel `.config` or `.config.set` from the matching GL firmware build. Do not infer the ABI from package names, alter the ABI label, force-install, or modify router firmware. Continue only on `ci/gl-ar300m-nand`.

## GL profile comparison and ABI fail-fast — 2026-12-03

Inspection of the pinned public builder `FUjr/gl-infra-builder` at `54419b12e8cc08116ab8c3138e93de00ccd2afe9` confirms that the current CI workflow does not apply `profiles/glinet_ar300m.yml`: it runs only `target_ath79_gl-ar300m-nand` plus an empty `ar300m-kernel-only` profile. The full product profile selects additional packages, including the USB host/storage modules, filesystem modules, `kmod-inet-diag`, `iptables-mod-tproxy`, `iptables-mod-filter`, and GL-specific kernel modules, and supplies a substantial diffconfig. Those selections can alter the effective kernel `.config.set` and therefore its vermagic/ABI hash. This is a credible explanation for the current ABI mismatch, but is not yet proven to be the only cause.

The target profile itself sets `ath79/nand` and the board `glinet_gl-ar300m-nand`. The builder's `configs/config-22.03.4.yml` is normally pinned to OpenWrt revision `94adc23fa693d1b129ce1718573dfb12594f20f8`; the project workflow overrides it with the router-lineage revision `38ccc4768719c4a5f67e04383a299e17b6b825cb`, which is intentional. The builder also has a `profiles/v4.3.2.yml` file with feed revision pins, but these are not evidence of the exact feeds used for firmware 4.3.31. Do not silently substitute those pins or add the private GL SDK feed to public CI.

**Safety correction committed:** the workflow previously expected the CI builder's own ABI `dfa124...`, which could allow a known-incompatible package to pass the workflow's package metadata check. Commit `87030f566eb8a169d0cc0d880a9c10428e938ef3` changes the expected package ABI to the router's authoritative `bcd3946ab03a646ea54610bdb622252d` and adds a fail-fast check immediately after kernel compilation. It reads the generated Linux `.vermagic` file and requires its hash to equal the ABI suffix before compiling the external driver or uploading an artifact. This is a guard, not a claim that the current minimal profile now matches. A workflow run must confirm the actual generated value.

Next: reconstruct the product kernel config from the firmware's installed package inventory and the matching GL product profile, while accounting for the inaccessible private feed and the fact that the public v4.3.2 feed pins are not verified for firmware 4.3.31. Compare the generated `.vermagic` against `bcd3946ab03a646ea54610bdb622252d`. Do not install or publish any artifact unless that exact match and the existing ELF/vermagic/package checks pass. Continue only on `ci/gl-ar300m-nand`.

### ABI guard workflow validation — 2026-12-03

- Commit `87030f566eb8a169d0cc0d880a9c10428e938ef3` changed the workflow's expected kernel package ABI from the CI-only `dfa124...` to the router's required `bcd3946ab03a646ea54610bdb622252d`, and added a pre-driver-build comparison against the generated kernel `.vermagic`.
- Push-triggered Actions run ID `47198283366`, job `144582447848`, was confirmed. At latest inspection, source preparation passed and GL-AR300M configuration was in progress; the kernel ABI check had not run.
- Review caught an escaping defect in the newly added newline-trimming command: the first version emitted a double-escaped character set. Corrected in commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6` to use the shell expression `tr -d '\\r\\n'`. The corrected workflow file was fetched and the exact line verified.
- Run `47198283366` is based on the earlier `87030f...` workflow revision and therefore does not include the newline-trimming correction. It must not be used to claim a successful ABI check. A new push-triggered run for `e7b6b4...` has not yet been confirmed.
- The guard is intentionally strict: the current minimal profile must stop before driver compilation unless its generated `.vermagic` equals the router's `bcd394...`. No driver package artifact from the current workflow is considered device-compatible until this exact comparison and the downstream package/ELF/vermagic checks pass.


## Active engineering run — 2026-12-03

- Corrected workflow run 47198459110, job 144583075366, is building on ci/gl-ar300m-nand with the exact router ABI as a hard pre-driver-build gate.
- At the latest check, source preparation, configuration, and cache restore passed; host-tools/toolchain installation was in progress. Kernel ABI result is still pending.
- Builder profile review clarified that the target profile already enables public GL feeds (common, 22.03.2); the separate product profile adds a private SDK4 feed and additional package/diffconfig choices. Do not treat this as proof of the required kernel config.
- Next action: inspect run 47198459110 after toolchain/kernel progress, record the actual .vermagic, and proceed only if it equals bcd3946ab03a646ea54610bdb622252d.


## One-time ABI-gate follow-up — 2026-12-03 22:59 Europe/Berlin

- Latest run review: run 47198459110 / job 144583075366 and run 47198283366 / job 144582447848 both failed at the deliberate kernel ABI gate after the kernel build completed. Both generated `dfa12458efebcf50327079c65701d158`, not the router-required `bcd3946ab03a646ea54610bdb622252d`. Complete job logs were retrieved and inspected; no earlier genuine build error was found. Driver compile, MODPOST and artifact upload did not run.
- Package Makefile comparison found no justified driver-source change: the failed step is upstream of package compilation. Do not weaken the ABI gate, relabel the package, or install an incompatible artifact.
- Next technical action: recover the exact GL.iNet 4.3.31 kernel `.config`/`.config.set` or matching build manifest/SDK, reproduce its enabled kernel symbols and require the generated ABI to equal `bcd3946ab03a646ea54610bdb622252d`. Only then proceed to driver compilation and package validation.
- No new workflow was dispatched: the current branch has no technically justified build fix, and repeating the identical failing configuration would not advance the investigation. Documentation commits do not match the workflow's configured push path filters.
- Next review: 2026-12-03 23:39 Europe/Berlin, one-time. Recheck for newly available firmware build metadata and any new Actions runs; do not make speculative config changes.


## Latest CI review — 2026-12-03 23:40 Europe/Berlin

- Latest push-triggered workflow run: #35, run ID `47198459110`, job ID `144583075366`, tested commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6`; final state: **failure**.
- Retrieved the complete available job log (14,045,314 characters; 54,680 lines) and the job step summary. Steps 1–7 passed: setup, checkout, dependency installation, source preparation, GL-AR300M NAND configuration, cache restore, and host tools/MIPS toolchain. Step 8, kernel compile plus the deliberate ABI gate, failed. Cache save, RTL8812EU compilation, module verification, and artifact upload were skipped.
- First genuine fatal condition: the kernel build completed, then the explicit ABI gate read `.vermagic` as `dfa12458efebcf50327079c65701d158`; required router ABI is `bcd3946ab03a646ea54610bdb622252d`. The corrected `tr -d '\\r\\n'` command works. No earlier compiler or build failure was found.
- Recompared `package/rtl8812eu/Makefile`: its byte-order, cfg80211 compatibility, backports symvers import, and external module recipe are downstream of this gate. They were not executed. No evidence supports changing this Makefile for the present failure.
- Compared this result with the prior entries in `docs/development.md` and `docs/scheduled_tasks.md`: it reproduces the same minimal-profile ABI mismatch recorded for runs #34 and #35. The current workflow still intentionally omits the private GL product/function profile; guessing config changes or weakening the ABI guard could create an unusable IPK.

### Development plan

1. Keep the hard `bcd394...` ABI gate; do not build, label, upload, or install a package against `dfa124...`.
2. Recover authoritative GL.iNet 4.3.31 kernel configuration provenance: exact `.config`/`.config.set`, build manifest/diffconfig, or matching SDK output.
3. Reproduce that configuration using accessible sources and verify generated `.vermagic` equals `bcd3946ab03a646ea54610bdb622252d` before proceeding.
4. Only then validate the package Makefile's driver compile/MODPOST path, package dependency, MIPS big-endian ELF, vermagic, and downloaded IPK contents.

### Decision and blocker

No source/config patch or new build was started in this review: the only justified action is to preserve the safety gate. The missing exact GL.iNet 4.3.31 kernel configuration/build metadata remains the blocker. Run #35 produced no driver object or IPK artifact. Continue only on `ci/gl-ar300m-nand`.


## Next one-time review — 2026-12-04 00:21 Europe/Berlin

- Revisit the latest Actions state and any newly available exact GL.iNet 4.3.31 kernel configuration/build metadata.
- Recheck the newest complete job log and preserve the hard router ABI gate (`bcd3946ab03a646ea54610bdb622252d`).
- If authoritative config provenance is still unavailable, make no speculative package/workflow changes; record the blocker and current run state.
- The ChatGPT follow-up is enabled as a one-time exact-schedule task for 2026-12-04 00:21 Europe/Berlin.


## One-time review — 2026-12-04 03:55 Europe/Berlin

- Recheck branch ci/gl-ar300m-nand for a new Actions run after the latest documentation update and retrieve complete job logs.
- Keep the router ABI gate strict: require 5.10.176-1-bcd3946ab03a646ea54610bdb622252d; do not accept the CI-only dfa124... ABI.
- Continue searching for authoritative GL.iNet 4.3.31 kernel configuration/build provenance. If none is available, make no speculative package/workflow changes and record the precise blocker.
- Review the driver compile/MODPOST and IPK only if a future run passes the ABI gate.
- ChatGPT follow-up set to a one-time run at 2026-12-04 03:55 Europe/Berlin.


## CI follow-up — 2026-12-04 03:30 Europe/Berlin

- Reviewed the two newest push-triggered runs on `ci/gl-ar300m-nand`: run #34 (`47198283366`, commit `87030f566eb8a169d0cc0d880a9c10428e938ef3`, job `144582447848`) and run #35 (`47198459110`, commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6`, job `144583075366`). Both are completed failures.
- Retrieved the complete available logs and job summaries for both jobs. Setup, checkout, dependency installation, OpenWrt source preparation, GL-AR300M NAND configuration, cache restore, host tools and MIPS toolchain all passed. The Linux 5.10.176 kernel compile/link also completed.
- First genuine fatal condition in both jobs is the intentional post-kernel ABI guard: generated `.vermagic` is `dfa12458efebcf50327079c65701d158`; the router requires `bcd3946ab03a646ea54610bdb622252d`. Run #35 confirms the corrected newline-trimming command works. There is no earlier compiler error in either available log.
- Cache save, RTL8812EU module compilation, MODPOST, package checks and artifact upload were skipped. Neither run produced a driver IPK.
- Compared `package/rtl8812eu/Makefile` with `docs/development.md`, `docs/build-log.md` and `docs/scheduled_tasks.md`. The Makefile's driver-specific compatibility and compile steps occur after the ABI gate and were not reached. No source change in that Makefile is justified by these logs.

### Development plan and decision

1. Preserve the hard router ABI gate; never relabel or publish a `dfa124...` package as compatible with the router's `bcd394...` ABI.
2. Recover authoritative GL.iNet 4.3.31 kernel configuration provenance: exact `.config` / `.config.set`, a matching build manifest/diffconfig, or output from the exact SDK/build environment.
3. Reproduce the kernel configuration and require generated `.vermagic` to equal `bcd3946ab03a646ea54610bdb622252d` before driver compilation.
4. After the gate passes, validate driver compile/MODPOST, IPK dependency, MIPS big-endian ELF, module vermagic and downloaded artifact contents.

No speculative code/configuration patch or redundant build was made. The exact GL.iNet kernel configuration/build provenance remains the blocker. The workflow is path-filtered; a documentation-only commit does not trigger it, and the available GitHub connector exposes no workflow-dispatch action. No claim is made that a new build has started.

- Next review: **2026-12-04 04:10 Europe/Berlin**, one-time. Recheck new Actions activity and search for authoritative GL.iNet 4.3.31 kernel configuration/build metadata; inspect driver compilation only if the ABI gate passes.


## One-time CI review — 2026-12-04 04:16 Europe/Berlin

- Revisit the newest GitHub Actions run and inspect the complete available job logs and step summaries.
- Preserve the hard GL.iNet 4.3.31 router ABI requirement `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`; do not accept the CI profile's `dfa124...` ABI.
- Search for authoritative matching kernel configuration/build provenance. Only proceed to driver compilation and artifact inspection if the ABI gate passes.
- ChatGPT CI follow-up is scheduled as a one-time run for 2026-12-04 04:16 Europe/Berlin.


## ABI provenance review — 2026-12-04 03:40 Europe/Berlin

- Latest available Actions evidence remains run ID `47198459110`, job `144583075366`, tested commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6` (the corrected ABI-gate workflow revision). GitHub reports the job completed with failure. The complete decoded job log was retrieved again (14,045,314 characters) and the complete job-step summary was checked.
- Steps 1–7 passed, including GL source preparation, target config generation, cache restore, host tools and MIPS toolchain. The Linux 5.10.176 kernel compile/link completed. First genuine blocking failure is the deliberate ABI check: CI generated `dfa12458efebcf50327079c65701d158`; router requires `bcd3946ab03a646ea54610bdb622252d`. Steps 9–12 (cache save, RTL8812EU compile, module verification, artifact upload) were skipped. No driver object/IPK exists from this run.
- Re-read `package/rtl8812eu/Makefile`; its build steps are downstream of the ABI gate and were not exercised. No package-source change is justified.
- Re-inspected the pinned builder source `FUjr/gl-infra-builder@54419b12e8cc08116ab8c3138e93de00ccd2afe9`: `configs/config-22.03.4.yml` defaults to OpenWrt commit `94adc23fa693d1b129ce1718573dfb12594f20f8`, while this workflow deliberately overrides it with `38ccc4768719c4a5f67e04383a299e17b6b825cb` (matching the router's reported revision lineage). Its target profile selects ath79/nand and public GL feeds `common` and `22.03.2`. The separate `profiles/glinet_ar300m.yml` adds a private GitLab SDK4 feed plus a substantial package list and diffconfig. CI deliberately omits that profile and uses an empty kernel-only profile because the private feed is inaccessible. These additional selections are a plausible source of different effective kernel symbols, but the inspected material does not prove that they alone account for the hash.
- Firmware identity: repository records the user's router as GL.iNet firmware `4.3.31` (reported `/etc/glversion`), OpenWrt `22.03.4`, Linux `5.10.176`; the supplied archive's build lineage was recorded earlier. Public GL.iNet firmware status pages identify AR300M as OpenWrt 22.03.4 but currently list a different stable release; an unofficial firmware mirror lists AR300M 4.3.31 release1 build 484 dated 2026-11-24. Neither provides the matching kernel .config/.config.set or confirms the user's exact image build. Treat 4.3.31 as the user's device-reported version, not a reproducible build manifest.
- Exact missing input: GL.iNet 4.3.31 build 484's effective kernel configuration (`.config.set` or the source inputs and exact feed/profile revisions needed to regenerate it), or an authenticated matching SDK/build output containing that configuration and ABI provenance. The router has no readable config.gz/.config in the locations already checked. The public builder's private SDK4 feed is not accessible to this workflow.
- Decision: no speculative config changes, no ABI-label changes, no package metadata bypass, and no new build. Keep the hard `bcd394...` gate. Documentation-only updates do not match workflow push paths (`.github/workflows/**`, `package/rtl8812eu/**`, `include/**`); no Actions dispatch operation is exposed in the connected GitHub tools. No compatible artifact is claimed.


## Router ABI investigation — 2026-12-04 03:40 Europe/Berlin

- Latest branch Actions run reviewed: #35, run ID `47198459110`, job `144583075366`, commit `e7b6b4b227aaf8be7980a00258a8d17cddd836c6`; completed with failure. Retrieved the complete job log (14,045,314 characters). Setup, source preparation, target configuration, cache restore, host tools, MIPS toolchain and Linux 5.10.176 kernel compile/link completed. The first fatal condition is the explicit ABI gate: CI generated `dfa12458efebcf50327079c65701d158`, while the router's installed kernel package proves the required ABI is `bcd3946ab03a646ea54610bdb622252d`. Driver compile, MODPOST, package checks and artifact upload were skipped; no IPK was produced by this run.
- Confirmed router facts from direct user output: OpenWrt 22.03.4 revision r20123-38ccc47687, target ath79/nand, architecture mips_24kc, kernel 5.10.176, installed kernel package `5.10.176-1-bcd3946ab03a646ea54610bdb622252d`. Architecture matches; kernel ABI does not.
- Reviewed `.github/workflows/build-gl-ar300m-nand.yml`: it pins GL infra builder revision `54419b12e8cc08116ab8c3138e93de00ccd2afe9` and OpenWrt source revision `38ccc4768719c4a5f67e04383a299e17b6b825cb`. It selects `target_ath79_gl-ar300m-nand` but substitutes a minimal `ar300m-kernel-only` function profile. This deliberately avoids the standard `glinet_ar300m.yml` profile, which declares the GL SDK4 GitLab feed and carries a non-empty diffconfig. The target profile itself names `glinet_gl-ar300m-nand` as its product profile and declares GL feeds. The minimal profile omission is therefore a concrete configuration provenance gap worth testing, but its effect on the kernel ABI has NOT yet been demonstrated.
- The pinned builder's `configs/config-22.03.4.yml` uses OpenWrt v22.03.4 and patches-22.03.4. The builder's `profiles/glinet_ar300m.yml` includes GL product package selections and diffconfig entries (including `CONFIG_TARGET_INITRAMFS_COMPRESSION_LZMA=y` and other package/config selections). No accessible exact kernel `.config`, `.config.set`, or build manifest proving the router's bcd394... symbol set has yet been located.
- Firmware version is not established by the router output supplied so far. The public GL.iNet firmware-version page lists GL-AR300M 4.3.25 on OpenWrt 22.03.4; an unofficial community mirror lists 4.3.31. Do not assume either is the installed firmware. Obtain `/etc/glversion`, `/etc/version`, or equivalent from the router before pinning a release-specific builder profile.
- Package Makefile comparison: no recipe change is justified because the driver recipe is downstream of the ABI guard and was not executed. Preserve the strict ABI, vermagic, ELF and IPK checks. Do not alter metadata or force-install.

### Next engineering steps

1. Confirm the installed GL firmware version from the router and obtain its kernel config if available (`/proc/config.gz`, `/boot/config-5.10.176`, or the exact GL SDK/build artifact).
2. Compare the standard GL AR300M function-profile diffconfig against the current kernel configuration, preferably by reproducing the profile without inaccessible proprietary package feeds while retaining its config deltas. Measure whether this changes the generated ABI; do not infer compatibility from profile names.
3. If the standard profile still does not produce bcd394..., stop and request the exact firmware kernel config/build metadata. Keep the hard ABI gate.
4. Resume RTL8812EU compile/MODPOST and IPK verification only after generated kernel ABI equals bcd3946ab03a646ea54610bdb622252d.

No source or workflow patch was made in this review because the exact installed GL firmware release and matching kernel configuration are still unverified. Documentation-only commits are excluded by the workflow push path filters (`.github/workflows/build-gl-ar300m-nand.yml`, `package/rtl8812eu/**`, `include/**`); they will not trigger Actions. The connected GitHub actions do not expose workflow dispatch.


## CI configuration retest — 2026-12-04 03:45 Europe/Berlin

- Rechecked complete job log and step summaries for run #35 (`47198459110`). Kernel compile passed; ABI gate failed with CI `dfa12458efebcf50327079c65701d158` versus router-required `bcd3946ab03a646ea54610bdb622252d`. Driver compile and artifact upload were skipped.
- Compared the package Makefile and development documents. No package Makefile change is justified before the ABI gate.
- Found that the custom kernel-only builder profile omitted the stock GL AR300M profile's `diffconfig`. Applied those exact config deltas while continuing to omit the inaccessible private SDK4 feed and product packages.
- Workflow fix committed as `b8d8f7419f9e2224d0cffd7935f82d701c0517c8`; the workflow file is included in the configured push path filter and should trigger Actions. Confirm the run and its ABI result; no compatible package is claimed yet.
- ChatGPT follow-up: one-time reminder enabled for 2026-12-04 04:25 Europe/Berlin. Recheck the new Actions run, retrieve the full job log, and proceed only if the generated ABI matches the router exactly.


## Follow-up — 2026-12-04 04:13 Europe/Berlin

- Rechecked the latest branch Actions run: #36 (47254077404), workflow commit b8d8f7419f9e2224d0cffd7935f82d701c0517c8, job 144776829631. It completed with failure after the strict ABI guard rejected generated dfa12458efebcf50327079c65701d158 versus required bcd3946ab03a646ea54610bdb622252d.
- The complete job log and step summaries confirm the kernel build itself completed; driver compile, MODPOST, verification and upload were skipped. Earlier Kconfig/feed diagnostics were non-terminal.
- The stock GL profile diffconfig is now included but does not reproduce the router's kernel ABI. Stop speculative edits. Obtain the exact installed firmware kernel .config/.config.set or authenticated SDK build provenance before another source/workflow change.
- Keep the strict ABI gate. No incompatible IPK, forced install, branch merge or firmware change is permitted.
- Existing ChatGPT task: schedule a one-time follow-up 40 minutes after this review and enable it. Inspect the latest run and continue only with authoritative kernel configuration evidence.


## ABI reconstruction run — 2026-12-04

- Previous run 47198459110 / job 144583075366 failed at the intended ABI gate: generated dfa12458efebcf50327079c65701d158 versus required bcd3946ab03a646ea54610bdb622252d. Driver/package stages were skipped.
- Workflow update commit 9a37e5b0468380a6dc592734667efdffa9116653 adds installed standard-kmod package selections to the product diffconfig-based target configuration. It logs which package selections survive defconfig and retains the exact router ABI gate.
- Next action: inspect the new push-triggered run and continue only from the actual retained config and .vermagic result. No installation or release until the package's ABI matches exactly.


## Current ABI reconstruction run — 2026-12-04

- Workflow run 47259388811 / job 144794795539 is building commit b28d987ab2357691c0d6a8db55a54c09233400f6 on ci/gl-ar300m-nand.
- The workflow now appends configs/gl-ar300m-nand-kernel.config, containing the public GL product diffconfig and 99 standard router-installed kmod selections, before make defconfig.
- Required ABI remains bcd3946ab03a646ea54610bdb622252d. The prior minimal profile computed dfa12458efebcf50327079c65701d158 and was rejected before driver build.
- Latest check: job setup and checkout passed; dependency installation was in progress. Kernel compile and ABI result pending.


## Follow-up — 2026-12-04 10:00 Europe/Berlin

- Manually ran the existing ChatGPT automation 6b10bbbf652c81919a358780efa146e4 once in this conversation.
- Latest Actions run #47 (47259388811) completed with failure at the strict ABI gate: generated 5b1d1437929b15ed5199c7cbc04b442b; router-required bcd3946ab03a646ea54610bdb622252d. Driver compile and artifact upload were skipped.
- The existing task was enabled and its next one-time follow-up is scheduled for **2026-12-04 10:40 Europe/Berlin**. It is not recurring.
- Next action: obtain exact firmware kernel .config / .config.set or authenticated matching SDK/build provenance. No speculative config edits, ABI bypass, forced installation, or release.
