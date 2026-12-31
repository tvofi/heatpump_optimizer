Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

You are a fixer of tvofi/heatpump_optimizer, model opus, under dev/governance/roles/fixer.md; read it and CLAUDE.md. Call the owner tvofi. CRITICAL PATH (merge drain). Topic fix-reads-4830.
Once #4830 (fc812189c61a66298ac9ed00e07f6d695a4d1907) is on main, every class in class_ratchet.json must declare "reads". Missing, per review: PR #4876 one class, #4870 five, #4782 the same five; #4878 conflicts in that file.
For each of #4876, #4870, #4782, #4878: take the live PR head, `git merge` fc812189 as a trial (python3 tests/env_drift.py --install-merge-driver first), add the TRUE "reads" value of each missing class (derive it from what the class's checker reads; no placeholders),
resolve #4878's conflict by union, and run tests/class_ratchet.py until it passes. #4870 and #4782 add the same five classes: make those entries byte-identical so the second merges cleanly.
Push each result to refs/heads/handoff/r12-fix-<pr>-reads with the delta named in the commit message. Push no pull request branch, open nothing. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before a handoff push. No budget is raised.
Instrument freeze (round 12): no new tooling change beyond these entries. Post DONE with the four head40s and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-reads-4830`