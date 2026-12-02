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
| Revisit GitHub Actions run #25 | 2026-12-02 18:06:22 | One-time at 2026-12-02 18:06:22 Europe/Berlin — 45 minutes after run #25 started | Inspect run #25's complete job log and validate the cfg80211 backports Module.symvers import; continue from real compiler/MODPOST/ABI/artifact evidence; update all progress documents. | **Scheduled** — automation `6b10434b447c8191b8e81412b0128de4` |

## Reminder status

The one-time follow-up for run #23 was executed. It inspected the completed run and full log, committed the justified Makefile correction, confirmed the new run #24, and updated the progress documents. The later run #25 review is scheduled separately.

## Completion log

- **2026-12-02 16:07:46 Europe/Berlin — completed:** Run #23 reviewed. Its first fatal error was the literal backslash make target caused by doubled recipe continuations. Fix committed as `ca09399163e4a99fc2e789edd9d9dc1135e94bc8`; push-triggered run #24 (`46911384169`) confirmed.
- **Next engineering action:** inspect run #25 through completion at the scheduled follow-up; do not mark the project complete until its IPK artifact is downloaded and inspected.


### Run 24 follow-up — cfg80211 backports investigation

- Reviewed: 2026-12-02 17:10 Europe/Berlin.
- Run #24 (ID `46911384169`) completed with failure. Full job log retrieved and inspected.
- The Makefile continuation fix is confirmed: driver C compilation now starts and compiles many objects.
- First compiler failure is in `wifi_regd.c`: `wiphy_lock`, `regulatory_set_wiphy_regd_sync`, and `wiphy_unlock` are undeclared in the actual OpenWrt 22.03 cfg80211 backports headers.
- Historical run 17 confirms that the vendor `regulatory_set_wiphy_regd_sync_rtnl` call compiles but fails MODPOST as an undefined symbol.
- Not yet done: no source fix committed, no new workflow triggered, no ABI checks, no IPK artifact inspection. Do not mark these complete.
- Required next actions: inspect exact pinned backports headers/source and symbol export map/`Module.symvers`; inspect when the driver's wiphy is registered and whether its regulatory domain can be applied at that point; select a declared and exported API or a lifecycle-correct refactor; make the smallest evidence-backed change; push and verify the new run; continue through MODPOST, ABI/ELF/endianness/vermagic checks, upload, and IPK inspection.
- User feedback: use `docs/feedback_request.md` for genuine authorization/decision questions. No user decision is currently required merely to investigate the target kernel API.
- Next review task: one-time ChatGPT task due 2026-12-02 18:06:22 Europe/Berlin (45 minutes after run #25 started). The existing automation was updated and confirmed active; ID `6b10434b447c8191b8e81412b0128de4`.


### Run 25 follow-up — backports symbol-table validation

- Corrective commit `b67262892b418fbd7b424333d03db975f9dec758` triggered run #25 (`46924758630`) at 2026-12-02 17:21:22 Europe/Berlin.
- The package Makefile now uses the vendor's Linux 5.10 `regulatory_set_wiphy_regd_sync_rtnl` path and explicitly imports the OpenWrt cfg80211 backports `Module.symvers` with `KBUILD_EXTRA_SYMBOLS`. It preflights that the file exists and exports the required symbol.
- Latest checked state: job `143616205075` was running target configuration at 2026-12-02 17:22:25 Europe/Berlin; checkout, dependency installation and source preparation had passed; driver compile and all downstream checks remain pending.
- Follow-up automation `6b10434b447c8191b8e81412b0128de4` is active for 2026-12-02 18:06:22 Europe/Berlin. It will inspect complete logs, continue justified fixes, and update this task ledger.
- No successful compile, ABI/ELF/vermagic verification, uploaded IPK, or inspected artifact is established.
