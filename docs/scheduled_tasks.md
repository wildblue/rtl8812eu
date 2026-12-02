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
| Revisit GitHub Actions run #23 | 2026-12-02 16:07:46 | One-time; 45 minutes after run #23 started | Inspect run #23, correct the first genuine failure, verify the push-triggered run, update progress documents. | **Completed** — Makefile continuation fix ca09399163e4a99fc2e789edd9d9dc1135e94bc8; run #24 confirmed |
| Revisit GitHub Actions run #25 | 2026-12-02 18:06:22 | One-time; 45 minutes after run #25 started | Inspect full run #25 logs, validate backports symvers path, correct and verify. | **Completed** — stale path fixed in aa8dece51a172288651c18980e1f753cbf1b609b; run #26 confirmed |
| Revisit GitHub Actions run #26 | 2026-12-02 18:52:52 | One-time; 45 minutes after run #25 follow-up | Inspect full run #26 logs, validate the symbol import and driver compile/MODPOST, continue to ABI/artifact checks. | **Completed** — merged symvers path passed; legacy *_sync_rtnl symbol absent; API/header correction committed as e685ef0b597c2e64f2e3a6073f157af3eefdab9e; run #27 confirmed |
| Revisit GitHub Actions run #27 | 2026-12-02 19:51:31 | One-time; 45 minutes after this review at 19:06:31 | Inspect complete run #27 logs, confirm staged cfg80211 backports headers and regulatory_set_wiphy_regd_sync import, inspect driver compile/MODPOST, then continue ABI/ELF/vermagic and actual IPK inspection. | **Scheduled** — automation 6b10434b447c8191b8e81412b0128de4 |

## Reminder status

The run #26 review is complete. Its complete log showed that the merged symbol-table path correction worked, but the required legacy regulatory_set_wiphy_regd_sync_rtnl export was absent. The driver compile did not start. The next technical correction is committed as e685ef0b597c2e64f2e3a6073f157af3eefdab9e; push-triggered run #27 is confirmed.

A one-time follow-up for run #27 is scheduled for **2026-12-02 19:51:31 Europe/Berlin** using the existing ChatGPT automation 6b10434b447c8191b8e81412b0128de4. It must inspect run #27 through completion and update this ledger again.

## Completion log

- **2026-12-02 16:07:46 Europe/Berlin — completed:** Run #23 reviewed. Its first fatal error was the literal backslash make target caused by doubled recipe continuations. Fix committed as ca09399163e4a99fc2e789edd9d9dc1135e94bc8; push-triggered run #24 confirmed.
- **2026-12-02 18:07 Europe/Berlin — completed:** Run #25 reviewed. Run ID 46924758630, commit b67262892b418fbd7b424333d03db975f9dec758, job 143616205075. The complete log showed OpenWrt moving the generated backports symbol table to symvers/mac80211.symvers; the package recipe checked the obsolete path. Fix aa8dece51a172288651c18980e1f753cbf1b609b corrected the path and triggered run #26.
- **2026-12-02 19:02:52 Europe/Berlin — completed:** Run #26 reviewed. Run ID 46931466590, commit aa8dece51a172288651c18980e1f753cbf1b609b, job 143641008636. Steps 1–9 passed. The merged symvers/mac80211.symvers existed, but the first fatal grep for regulatory_set_wiphy_regd_sync_rtnl failed because the 5.15.92 backports table does not export that old API symbol. Driver compile/MODPOST and final verification did not run.
- **2026-12-02 19:01:43 Europe/Berlin — run #27 started:** commit e685ef0b597c2e64f2e3a6073f157af3eefdab9e; run ID 46935389080; job 143655526083. GitHub confirmed a push event.
- **2026-12-02 19:06:27 Europe/Berlin — run #27 progress checked:** steps 1–6 passed through cache restore; step 7 (Build OpenWrt host tools and MIPS toolchain) was in progress.
- **Next engineering action:** inspect run #27's complete job log. Verify the staged backports header/autoconf inputs and regulatory_set_wiphy_regd_sync symbol; inspect driver C compilation and MODPOST; then continue through kernel ABI, MIPS big-endian ELF, vermagic, artifact upload, and actual IPK inspection.
- **No successful build or IPK artifact is verified.** Runs #25 and #26 uploaded no artifacts; run #27 is still in progress.

## Run 26 technical follow-up

- The Makefile at commit aa8dece51a172288651c18980e1f753cbf1b609b correctly found $(KERNEL_BUILD_DIR)/symvers/mac80211.symvers.
- The required legacy regulatory_set_wiphy_regd_sync_rtnl symbol was absent. This is an API mismatch between the 5.10 base-kernel header and the 5.15.92 cfg80211 backports, not another path error.
- Commit e685ef0b597c2e64f2e3a6073f157af3eefdab9e now pre-includes the staged backports cfg80211/autoconf headers and uses the exported 5.15 regulatory_set_wiphy_regd_sync API with wiphy locking. Run #27 validates this change.

## Next scheduled review

- Due: **2026-12-02 19:51:31 Europe/Berlin**.
- ChatGPT automation: 6b10434b447c8191b8e81412b0128de4.
- Required: inspect run #27's complete logs, validate the cfg80211 backports symbol/header integration and driver compile/MODPOST, continue ABI/ELF/vermagic checks, and download/inspect the actual IPK if the workflow produces one.
