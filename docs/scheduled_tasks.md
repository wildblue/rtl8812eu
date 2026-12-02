# Scheduled Tasks — RTL8812EU OpenWrt build

## Purpose and operating instructions

This file is the persistent schedule and action register for follow-up work on the `wildblue/rtl8812eu` repository, especially the GL-AR300M NAND OpenWrt IPK build.

Treat this as a lightweight, cron-inspired task ledger:
- Record each planned follow-up with its exact date/time, timezone, trigger, objective, and current status.
- Use ISO 8601 timestamps and the user's timezone (`Europe/Berlin`) unless a task explicitly targets another timezone.
- For one-time tasks, record the exact due time and mark the task complete only after its work and outcome have been verified.
- For recurring tasks, record a cron-style expression and explain the intended recurrence. Do not invent recurring work when a one-time follow-up is sufficient.
- A row in this file is a plan, not an executing scheduler. Create or update a matching ChatGPT reminder/task automation for every actionable scheduled entry.
- Before working a due task, reread this file and the latest repository progress/build logs. Execute the task, update this file with the outcome, and schedule the next justified action if needed.
- Never mark a build successful unless the full workflow passes, the ABI/module checks pass, and the uploaded IPK artifact has been inspected.

## Task schedule

| Task | Due (Europe/Berlin) | Cron-style / trigger | Objective | Status |
|---|---|---|---|---|
| Revisit GitHub Actions run #23 | 2026-12-02 16:07:46 | One-time at 2026-12-02 16:07:46 (cron-style minute precision: `7 16 2 12 *`; standard cron would repeat yearly) — 45 minutes after workflow run #23 started | Revisit the latest workflow and full logs; evaluate run #23; apply the smallest justified fix; verify the push-triggered follow-up run; update all progress documents. | **Completed** — run #23 inspected; recipe bug fixed and run #24 confirmed
| Revisit GitHub Actions run #25 | 2026-12-02 18:06:22 | One-time at 2026-12-02 18:06:22 Europe/Berlin — 45 minutes after run #25 started | Inspect run #25's complete job log and validate the cfg80211 backports Module.symvers import; continue from real compiler/MODPOST/ABI/artifact evidence; update all progress documents. | **Completed** — run #25 inspected; stale Module.symvers path identified and corrected in `aa8dece51a172288651c18980e1f753cbf1b609b`; run #26 confirmed |
| Revisit GitHub Actions run #26 | 2026-12-02 18:52:52 | One-time at 2026-12-02 18:52:52 Europe/Berlin — 45 minutes after this review | Inspect run #26's complete log, validate symvers import and driver MODPOST, then continue ABI/ELF/vermagic checks and inspect the uploaded IPK if produced. | **Scheduled** — automation `6b10434b447c8191b8e81412b0128de4` |

## Reminder status

The one-time follow-up for run #23 was completed. The run #25 follow-up has now also been completed: its full log was inspected, the stale backports symbol-table path was identified, the smallest path correction was committed, and push-triggered run #26 was confirmed.

A one-time follow-up is scheduled for **2026-12-02 18:52:52 Europe/Berlin** using the existing ChatGPT automation `6b10434b447c8191b8e81412b0128de4`, rescheduled after this review. Creating a second automation was unavailable in the current automation execution, so the existing task was retained and rescheduled. It must inspect run #26 through completion and update this ledger again.

## Completion log

- **2026-12-02 16:07:46 Europe/Berlin — completed:** Run #23 reviewed. Its first fatal error was the literal backslash make target caused by doubled recipe continuations. Fix committed as `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`; push-triggered run #24 confirmed.
- **2026-12-02 18:07 Europe/Berlin — completed:** Run #25 reviewed. Run ID `46924758630`, commit `b67262892b418fbd7b424333d03db975f9dec758`, job `143616205075`. The complete job log showed the OpenWrt mac80211 build moving the generated backports symbol table from `backports-5.15.92-1/Module.symvers` to `symvers/mac80211.symvers`; the package recipe then checked the obsolete path and failed before driver compilation.
- **2026-12-02 18:06:14 Europe/Berlin — run #26 started:** commit `aa8dece51a172288651c18980e1f753cbf1b609b`; run ID `46931466590`; job `143641008636`. GitHub confirmed a push event. At latest inspection, steps 1–6 passed, including target configuration and cache restore; step 7 (host tools/MIPS toolchain) was in progress.
- **Next engineering action:** inspect run #26's complete job log after completion. Verify that `symvers/mac80211.symvers` exists and exports `regulatory_set_wiphy_regd_sync_rtnl`; inspect driver compile/MODPOST; then continue through ABI, MIPS big-endian ELF, vermagic, artifact upload, and actual IPK inspection.
- **No successful build or IPK artifact is verified.** Run #25 uploaded no artifacts; run #26 is still in progress.

### Run 25 follow-up — backports symbol-table path correction

- The Makefile at commit `b67262892b418fbd7b424333d03db975f9dec758` looked for `$(KERNEL_BUILD_DIR)/backports-5.15.92-1/Module.symvers`.
- The complete run #25 log proves that OpenWrt's mac80211 package moved the merged symbol file to `$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers` after MODPOST.
- Corrective commit `aa8dece51a172288651c18980e1f753cbf1b609b` updates the file existence check, required-symbol grep, and `KBUILD_EXTRA_SYMBOLS` to that actual merged location.
- Push-triggered run #26 (`46931466590`) is the validation run. No downstream success is yet established.

### Next scheduled review

- Due: **2026-12-02 18:52:52 Europe/Berlin**.
- ChatGPT automation: `6b10434b447c8191b8e81412b0128de4` (existing one-time task rescheduled; creation of a duplicate task was unavailable in this automation execution).
- Required: inspect run #26 and complete logs; continue from the first genuine error; update this file and the development/build logs; never claim an IPK without downloading and inspecting it.
