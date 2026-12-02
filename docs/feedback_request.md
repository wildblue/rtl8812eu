# User feedback and decision requests

Purpose: collect decisions that genuinely require the repository owner's preference, authorization, or domain knowledge. Engineering investigations that can be resolved from source code, build logs, or documented target requirements should be completed without interrupting the user.

## How to use this document

- Create a request only when the next action is not clearly authorized or when multiple technically reasonable choices have materially different consequences.
- State the observed facts, the decision needed, available options, consequences, and the recommended default.
- Do not ask the user to approve routine debugging, small target-specific bug fixes, documentation updates, or push-triggered CI validation within the authorized `ci/gl-ar300m-nand` branch.
- Do not perform an action that requires user authorization until the user has answered.
- Mark requests as **Open**, **Answered**, or **Closed** and record the answer/date. Remove ambiguity from the engineering plan after a decision.

## Open requests

_No user decision is currently blocking the next engineering step._

## Engineering questions not requiring user feedback

### cfg80211 regulatory API compatibility — investigation required

**Status:** Engineering investigation, not a user-approval request.

**Evidence:**
- Run 17 compiled and linked the RTL8812EU module object, but MODPOST failed because `regulatory_set_wiphy_regd_sync_rtnl` was undefined.
- Run 24 failed earlier during C compilation because the attempted replacement APIs `wiphy_lock()`, `regulatory_set_wiphy_regd_sync()`, and `wiphy_unlock()` are not declared by the actual OpenWrt 22.03 cfg80211 backports headers.

**Required next step:** inspect the exact target backports header, implementation and exported-symbol list/`Module.symvers`, together with the driver's wiphy registration and regulatory-domain update lifecycle. Identify an API that is both declared and exported and valid at the point of use. If no such runtime API is available, determine whether a lifecycle-correct driver refactor is required.

**Do not ask the user to choose an API.** This is a technical compatibility issue and should be resolved from the target source and kernel ABI evidence.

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
