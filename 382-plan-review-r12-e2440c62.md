Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `plan-review-r12-e2440c62`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

Wait for long runs as CLAIM.md says: `wait_for.sh` in the foreground, never ending your turn while one runs.

---

# Plan review of round 12, delta only

Contract: `dev/governance/roles/plan-review.md` and `architect-planner.md` at origin/main; read both in full. You wrote none of this plan.
The plan is `plan/r12` at e2440c620628293e5b27d51fbc115c8d3ee29e0d, directory `dev/audit/rounds/round12/plan/`.
The last review was of 225764e36d and returned `revise` with text points only: `refs/heads/probe/plan-r12-225764e3` (929af89ff1).
Your range is `git diff 225764e36d e2440c6206`: the answers to that review, the placement of D6-s6-01 and D6-s6-02, and the appended plan
deviations of 23 December. Check that each earlier point is resolved, that each new line is true against the tree and the refs it names, and
that the deviations match the approved cycle-lifecycle design split. Do not reopen what earlier reviews accepted. A defect you find outside the
range is a note with its route, not a revise point, unless it makes the plan impossible to execute.
Return: first line `Plan review: approve e2440c620628293e5b27d51fbc115c8d3ee29e0d` or `Plan review: revise <sha> <class>: <points>`, in
`verdict.md` as an orphan commit on `refs/heads/probe/plan-r12-e2440c62`, then DONE in your comms log. Refs only.


A review's ev/ holds at least one file naming the full head SHA its verdict names (the bus refuses it otherwise).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12-plan-review-r12-e2440c62`