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

### cfg80211 backports Module.symvers location — validation in progress

**Status:** Corrected in the package Makefile; push-triggered run #26 is validating the correction.

**Evidence:**
- Run #25, ID `46924758630`, commit `b67262892b418fbd7b424333d03db975f9dec758`, built the OpenWrt 5.15.92 backports modules and ran MODPOST.
- The complete job log shows OpenWrt moving the generated backports `Module.symvers` from `backports-5.15.92-1/Module.symvers` to `$(KERNEL_BUILD_DIR)/symvers/mac80211.symvers`.
- The package Makefile checked the old path after the move, so its `test -s` preflight failed before RTL8812EU compilation.
- Commit `aa8dece51a172288651c18980e1f753cbf1b609b` changes the preflight, symbol check, and `KBUILD_EXTRA_SYMBOLS` to the actual merged path.
- Run #26, ID `46931466590`, job `143641008636`, was confirmed as a push-triggered run for that commit. It had passed steps 1–6 (through cache restore) and was in step 7, Build OpenWrt host tools and MIPS toolchain, at the latest inspection.

**Required next step:** inspect run #26's complete log. Confirm that the merged file contains `regulatory_set_wiphy_regd_sync_rtnl`, that external-module MODPOST resolves it, and that subsequent ABI/ELF/vermagic checks and artifact inspection pass.

**User feedback:** none required for this path correction or ordinary CI validation. If a later decision would change driver behavior, supported hardware scope, or release policy, create a separate open request with evidence and explicit options. Do not ask the user to select a kernel API; that remains an engineering compatibility task.

## Template for future requests

### [Short decision title]

- **Status:** Open
- **Date raised:** YYYY-MM-DD
- **Observed facts:**
- **Why a decision is needed:**
- **Options:**
  1. Option A — consequences
  2. Option B — consequences
- **Recommended option and reason:**
- **What will be paused pending the answer:**
- **User decision:**
- **Date answered:**
