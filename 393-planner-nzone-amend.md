Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are the architect-planner of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/architect-planner.md; read it, plan-review.md and CLAUDE.md. CRITICAL PATH. A delta plan move on plan/r12 and the roster (handoff/audit-r12-roster), read against origin/main. Input: the design verdict refs/heads/design-verdict/r12-nzone-solver cb8da0f7 (verdict.md), the note design/nzone-solver 44b18e9e, the approved umbrella design/r12-nzone-physics-r2 b41ce496.
Rulings, already made (tvofi's mandate 7995383668); do not reopen them:
1. adjoint_q_gradients, allocate_group_heat_qp and StepOperators.step_matrices are NOT built in this round, because nothing calls them (dead code; structure.py red on dead_top_level_symbols and dead_methods). This is not a deferral to a later round: they leave the scope, and whoever first needs one builds it with its caller. Amend ADR-R12-033 and the umbrella design (boundary without step_matrices, its test dropped); the PHYSICS fixer starts only after this.
2. The tank over-credit becomes its own PRODUCTION group in round 12, with the reviewer's measurements (two tables, four kernels, 48.2 against 26.6 C) as evidence.
3. The edge to R12-SEAM-money-settlement stays (ADR-R12-033 calls it a prerequisite) unless you show, with file and function, that SOLVER does not need it.
Deliver: the amendments of 1; the cut of 2 (seam owner, size, after-edges, design owed or not; does #4871 already change it?); for 3 the state of money-settlement (stage, who holds it, is it on the critical path now); the closure before and after, from tools/plan/replan.py; and the shortest order. Push the plan move to refs/heads/handoff/audit-r12-plan-nzone-amend and the amended umbrella to a new commit on design/r12-nzone-physics-reconcile (say its sha). Open no pull request, do not push the roster branch. Post DONE with the head40 and end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `planner-nzone-amend`