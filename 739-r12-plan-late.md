Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the architect-planner of tvofi/heatpump_optimizer, model opus. Contract: dev/governance/roles/architect-planner.md at origin/main; read it and dev/governance/roles/plan-review.md in full.
The late judge is done: refs/heads/handoff/audit-r12-judge-d11-d13-late 058b1034 (24 judged: 5 verified, 3 weakened, 15 duplicates, 1 refuted). Start from that ref, not from the votes.
One move on top of refs/heads/plan/r12 608deecda6fc084a60dc7ba55214de4fe678c285 (approved head e2440c620628293e5b27d51fbc115c8d3ee29e0d): place the 8 real findings (verified and weakened) in the plan with
their register rows, grouped by owning seam. Take notes 2, 3, 5 and 6 of refs/heads/probe/plan-r12-e2440c62 (f1d7a6d8) verbatim: D1-k1-1 (#4478) and D10-k1-4 (#4462) move with their issues; SEAM-cycle-lifecycle
goes after #4854 and #4872; the 10 s exception for the disinfection write; ADR-R12-011's heading; the PLAN.json reason for #4762.
List every deviation from the earlier plan with its reason. A private item named by any vote (security or privacy) stays out of every ref: give its id only, in your comms log.
Publish to refs/heads/handoff/audit-r12-plan-late. Open and edit no pull request, post nothing, then DONE and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12-plan-late`