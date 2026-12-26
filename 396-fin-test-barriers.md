Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `fin-test-barriers`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.


Wait for long runs as CLAIM.md says: `wait_for.sh` in the foreground, never ending your turn while one runs.

---

# Finish R12-SEAM-test-barriers: code without an accepted body, two days behind main

Contract: `dev/governance/roles/fixer.md` and `CLAUDE.md` at origin/main. Group entry: `R12-SEAM-test-barriers` in
`git show origin/handoff/audit-r12-roster:dev/programme/rosters/wave-r12-groups.json` (fetch that ref); read its brief, findings and carries.
The work so far is one commit, `handoff/r12-seam-test-barriers` at 390acbc438 (tests/entities.py, features.py, finite_boundary.py). Its first
body was refused: `handoff-wip/r12-seam-test-barriers-body` at b4fa0dc0. It conflicts with main in `tests/entities.py`.
Since then main gained the class ratchet (`tests/class_ratchet.py`, #4839, #4844) and #4874 (head 0279b5fcaf, about to merge) changes how a
swallowed failure is counted. First decide per barrier in 390acbc438 whether main or #4874 already has it: drop a duplicate, keep what is
missing, one owner per check, and list each with its disposition and the command that shows it. Then merge origin/main in (never a re-cut from
an older base without diffing line by line), resolve keeping both sides, and finish: each barrier shown failing on the defect it is for and
passing without it, mutation proof, null control, scoped gate, no budget raise.
The group is size L: if the roster asks for a design and none is approved, or the remaining scope exceeds the group's brief, stop, write that in
your comms log with what is left, and still hand off the part that stands alone.
Return: fast-forward `handoff/r12-seam-test-barriers`, body through `tools/audit/seat/body_push.sh` to `handoff-body/r12-seam-test-barriers`,
then DONE with the head in your comms log. Refs only, never a pull request.


A review's ev/ holds at least one file naming the full head SHA its verdict names (the bus refuses it otherwise).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `r12-fin-test-barriers`