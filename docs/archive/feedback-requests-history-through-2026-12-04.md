# User feedback and decision requests

Purpose: collect decisions that genuinely require the repository owner's preference, authorization, or domain knowledge. Engineering investigations that can be resolved from source code, build logs, or documented target requirements should be completed without interrupting the user.

## How to use this document

- Create a request only when the next action is not clearly authorized or when multiple technically reasonable choices have materially different consequences.
- State the observed facts, the decision needed, available options, consequences, and the recommended default.
- Do not ask the user to approve routine debugging, small target-specific bug fixes, documentation updates, or push-triggered CI validation within the authorized `ci/gl-ar300m-nand` branch.
- Do not perform an action that requires user authorization until the user has answered.
- Mark requests as **Open**, **Answered**, or **Closed** and record the answer/date. Remove ambiguity from the engineering plan after a decision.

## Open requests

_No user decision is currently blocking the engineering work. The next action is a routine, authorized CI validation of a small package-path correction._

## Engineering questions not requiring user feedback

### cfg80211 backports symbol and header alignment — run #27 validation

**Status:** Corrective package Makefile change committed; push-triggered run #27 is in progress. No user decision is required.

**Verified evidence:**
- Run #25 (ID 46924758630) proved that OpenWrt moves the generated backports Module.symvers to $(KERNEL_BUILD_DIR)/symvers/mac80211.symvers. Commit aa8dece51a172288651c18980e1f753cbf1b609b corrected that path.
- Run #26 (ID 46931466590, job 143641008636) passed the symbol-table existence check but failed at the first grep for regulatory_set_wiphy_regd_sync_rtnl. The 5.15.92 backports symbol table does not export that 5.10 base-kernel API name. Driver compilation/MODPOST did not start.
- Run #24 (ID 46911384169) showed that switching to the 5.15 API without using the staged backports header causes implicit-declaration errors because the external driver sees the base 5.10 header.
- Commit e685ef0b597c2e64f2e3a6073f157af3eefdab9e now checks and pre-includes the staged backports autoconf/cfg80211 headers, uses regulatory_set_wiphy_regd_sync() with wiphy_lock()/wiphy_unlock(), and checks/imports that symbol from the merged symvers file.
- Run #27 (ID 46935389080, job 143655526083) was confirmed as a push-triggered run for that commit. At 2026-12-02 19:06:27 Europe/Berlin, steps 1–6 had passed through cache restore; host tools and the MIPS toolchain were in progress.

**Required next step:** inspect run #27's complete log after completion. Verify the staged headers are present, the matching symbol appears in mac80211.symvers, and the external driver compiles and passes MODPOST. Then continue ABI/ELF/vermagic checks and inspect the actual uploaded IPK.

**User feedback:** none required for routine API compatibility debugging, small target-specific fixes, documentation, or push-triggered CI validation. If a later decision changes driver behavior, supported hardware scope, or release policy, create a separate open request with evidence and explicit options. Do not ask the user to select a kernel API; this is an engineering compatibility task.
