Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the plan reviewer of audit round 12 of tvofi/heatpump_optimizer, model opus. Contracts: dev/governance/roles/plan-review.md and architect-planner.md at origin/main; read both in full. You wrote none of this plan.
DELTA review only. The plan is refs/heads/handoff/audit-r12-plan-late b0e6e1987100533447e9c9aac4c3de978310b2f0. The last approved head is e2440c620628293e5b27d51fbc115c8d3ee29e0d; your range is e2440c6206..b0e6e198, which covers 608deecd.
Check: all 8 standing findings of handoff/audit-r12-judge-d11-d13-late 058b1034 are PLAN ROWS, tooling and governance ones included (owner: "Findings from the late seats goes in the plan as planned, even during the freeze."), with
register rows and owning seams; notes 2, 3, 5, 6 of probe/plan-r12-e2440c62 are applied; every deviation has a reason; no private item's content is in any ref. Do not reopen what earlier reviews accepted.
Return: first line `Plan review: approve b0e6e1987100533447e9c9aac4c3de978310b2f0` or `Plan review: revise <sha> <class>: <points>`, in verdict.md as an orphan commit on refs/heads/probe/plan-r12-b0e6e198. Post DONE and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `plan-review-late-b0e6e198`