Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# record-rulings-add: add two owner rulings to the record branch

tvofi/heatpump_optimizer. Call the owner tvofi. `git fetch --unshallow origin; git fetch origin handoff/r12-record-rulings`; detached checkout of it. Pin identity:
hpo-fixer / 70032254+tvofi@users.noreply.github.com. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1. Open and edit no pull request.
In dev/programme/RULINGS.md, in the file's own format and order, add tvofi's two rulings of 2026-12-23, verbatim:
1. "Critical path, outside and owner groups are never on hold, they go above the cap"
2. (from 09:21Z, mark it "as recorded"): the drain order: 42 open pull requests against the soft cap of 20, a drain strategy with merge order, batching, stacking and admin
   merges with ruleset disable for instrument-only errors.
Add nothing else and state no opinion. If either is already there, leave it and say so. Commit and push to refs/heads/handoff/r12-record-rulings (fast-forward only). Then
post the new head40 and end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `record-rulings-add`