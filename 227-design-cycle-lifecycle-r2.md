Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Design revision 2: R12-SEAM-cycle-lifecycle (opus, critical path)

You are the designer for round 2. Contract: `dev/governance/roles/designer.md`. Start from `design/r12-seam-cycle-lifecycle` at 7673328bd216ed786e56f41aca54fef47a6314e9 and answer every point of the review on `design-verdict/R12-SEAM-cycle-lifecycle` (437c2d0b8ea8, `VERDICT.md`). Finding texts: `design-input/r12-seam-cycle-lifecycle`. Never production code. Push the revised note to the same design ref, and the prototype to `handoff-wip/r12-design-cycle-lifecycle-r2-proto` so the reviewer can run it.

## Orchestrator decisions on the routed points

**A. Ownership.** This group owns "unload waits for every armed write" (#4478) and the arbiter wiring leak (#4462), because it carries the critical finding and comes first in the plan. Build on the ready branches `prework/r12/4478` (ee6ccc8fb83a856b8157a47d8a43a163f1d455c7) and `prework/r12/4462` (59b679393cc04dec4641da76403abc2311c031d9) as the first part of the cut. Re-verify both at main before you rely on them. ADR-R12-008 stands as approved: the restore waits until each armed write has landed or failed; an armed write is never cancelled and gets no fixed bound. The registry, the refusal of new work and the unload order are this group's too. R12-SEAM-actuation-lifecycle keeps #4464 and #4485, loses the other two, and merges after this group.

**B. Shifted ids.** Confirmed as the review states it, by the content of the texts: register D14-s1-02 is the text under origin's D14-s1-01, register D14-s3-03 the text under origin's D14-s3-02. Design both, citing their harnesses. D14-s1-01 (registry leak) rests on #4462. D14-s1-03 has no readable text: the change to `async_diagnose_interval` stays an unbuilt carry; do not design it.

**C.** Falls away with A. If you find that waiting for the slowest armed write cannot be made safe, stop and say so in the note instead of adding a bound.

`settled(entry)` for the next setup is not a write wait: give it a bound, say what setup does when it expires, and keep the armed key handed back.

## Finish

Append `DONE <sha>` to the comms log, then end the session.


End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `design-cycle-lifecycle-r2`