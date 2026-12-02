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
| Revisit GitHub Actions run #23 | 2026-12-02 16:07:46 | One-time at 2026-12-02 16:07:46 (cron-style minute precision: `7 16 2 12 *`; disable/remove after completion because standard cron repeats yearly) — 45 minutes after workflow run #23 started at 15:22:46 | Revisit the latest workflow and full logs; evaluate run #23; identify the first genuine failure or verify its success; apply the smallest justified bugfix; push and confirm a new workflow run when needed; continue until driver compilation, ABI/ELF/endianness/vermagic validation, and IPK artifact inspection all pass. Update `docs/development.md`, `docs/build-log.md`, and this schedule. | **In progress** — workflow #23 is currently in the configure step; revisit remains scheduled |

## Active reminder

A matching ChatGPT task has been created for the run #23 revisit at **2026-12-02 16:07:46 Europe/Berlin**. When it fires, read this file first and carry out the task above. Do not assume GitHub Actions has completed before checking the live run state.

## Completion log

No scheduled task has been completed yet.
