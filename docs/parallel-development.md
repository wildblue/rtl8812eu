# Parallel development operating model

## Objective

Keep independent engineering work moving while long-running builds execute. A running compile is a background validation task, not a global development lock.

## Active workstreams

| Path | GitHub task | Branch | Purpose | Build profile |
|---|---:|---|---|---|
| A — ABI reconstruction | [#3](https://github.com/wildblue/rtl8812eu/issues/3) | `ci/gl-ar300m-nand` | Reproduce the exact GL-AR300M NAND kernel ABI (5.10.176 and the router-reported ABI) | Full OpenWrt kernel build; expensive |
| B — Vendor SDK | [#4](https://github.com/wildblue/rtl8812eu/issues/4) | `work/vendor-sdk` | Resolve cfg80211/mac80211 MODPOST dependencies in the pinned GL SDK | SDK compile; independent from A |
| C — Driver/package audit | [#5](https://github.com/wildblue/rtl8812eu/issues/5) | Read-only until a justified patch is identified | Source provenance, Linux 5.10 APIs, USB IDs, package metadata and runtime assumptions | Static review and focused tests |
| D — Artifact verification | [#7](https://github.com/wildblue/rtl8812eu/issues/7) | `work/package-verification` | Independent package, ELF, ABI, vermagic and checksum verification | Fast unit/CI checks; no kernel build |

Issue [#1](https://github.com/wildblue/rtl8812eu/issues/1) remains the durable build-event feed. It is not the task tracker.

## New task intake and parallel split

For each new feature or blocker:

1. Define the deliverable and a testable acceptance condition before editing code.
2. Split the work by independent evidence or interfaces, not merely by file count. Typical lanes are source/API research, build-system integration, focused tests, and target validation.
3. Create one issue per lane with scope, owner branch, dependencies, acceptance criteria, and the next action that can proceed without another lane finishing.
4. Use `work/<short-task-name>` for isolated experiments. Keep shared build inputs owned by one lane; communicate through issue notes and CI artifacts rather than copying unreviewed changes between branches.
5. Start cheap checks first. Launch expensive target builds only when the inputs are coherent, then continue independent lanes while they run.
6. When a lane produces a reviewable result, open a focused PR against the active integration branch. Keep it separate until its tests and review gates pass.

## Scheduling rules

1. Keep one authoritative ABI experiment on path A. Do not start redundant full kernel builds for speculative configuration edits.
2. While A compiles, advance B, C and D. B uses the checksum-pinned vendor SDK and its own branch; D uses small fixtures/unit tests; C is primarily source analysis.
3. Each workstream has one issue containing goal, scope, acceptance criteria, findings and next action. Update the issue as evidence changes.
4. Work on isolated branches. A change to a shared build input must not land on A until its owning path has evidence and the impact on the active build is understood.
5. Give each expensive workflow a concurrency group scoped to workflow plus branch: separate workstreams can run concurrently, while superseded runs in the same lane should be cancelled or queued rather than duplicated. Batch coherent changes before triggering a build.
6. Prefer cached/incremental builds and reuse immutable SDK/toolchain inputs. Spend expensive runner time only where it can distinguish a hypothesis or validate an integration.
7. A failure is useful only after identifying the first terminal failing step and preserving its relevant log/artifact. Warnings after which the build continues are not root causes.
8. Keep independent work moving, but integrate serially: review diff, run focused tests, merge or cherry-pick one workstream at a time, then run the authoritative target validation.
9. Never weaken the exact kernel dependency, architecture, endianness, vermagic, MODPOST, or artifact checks to turn a red build green.
10. No router installation, firmware change, release publication, or merge to the default branch without explicit owner approval.

## Integration gates

- **G0 — Evidence:** the issue contains a reproducible diagnosis and the relevant source/log references.
- **G1 — Focused validation:** tests for the changed component pass independently.
- **G2 — Review:** diff is checked for scope, side effects, licensing and target assumptions.
- **G3 — Integration:** change is applied to the active development branch without overlapping unrelated experiments.
- **G4 — Target build:** full OpenWrt/vendor SDK build passes as applicable.
- **G5 — Package acceptance:** exact IPK kernel dependency, `mips_24kc`, ELF32 MIPS big-endian, Linux 5.10.176 vermagic, embedded module identity and checksums are verified.

A workstream may continue at G0–G2 while another is at G4. Only G3/G4 integration is serialized when paths touch shared build inputs.

## Session startup and handoff

At the beginning of a session:
- inspect all active workstream issues;
- inspect the newest Actions run on every active build branch;
- record each path's current task, blocker, next independent action and runner state;
- work on a path that does not depend on the active compile;
- return to completed runs when they produce evidence, rather than polling them continuously.

At handoff, update the relevant issue and the concise [development handoff](development.md). Keep chronological build evidence in [build-log.md](build-log.md); do not duplicate large logs in the handoff.
