Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `r12-measure-stress-4854`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Measurement: is #4854 slower than main in `tests/stress.py`, or is it the box?

#4854's review is blocked only because no reading exists for its head. Measure head and main in pairs on one box, change nothing.

Trees, each in its own detached worktree:
- M = 11aa1bc382dc793619841bf3cf6b18c4fb30905b (main)
- P = dd75ca236c959c790246643242417391292970fa (`git fetch origin pull/4854/head`)

Nothing else may run on the box: no gate, no self-test, no second job. Heartbeats only. Same venv and PYTHONPATH for both.
Run `tests/stress.py` alone in this order: M, P, P, M, M, P. Six runs, one at a time, under `tests/gate_lock.py` as stress.py wants it. A run takes
about 17 minutes. For each: tree, start time, rc, solver CPU seconds, reference CPU seconds, the sweep ratio, the shoulder/tariff+pv+cycle CPU ms,
reference ms and ratio, any other scenario over its budget, nproc, CPU model line, load average before the start.
Push the table after every pair, so an early end still answers.

Return `RESULT.md` on `refs/heads/probe/r12-stress-main-r2` (-r3 if it exists): first line `head=dd75ca236c959c790246643242417391292970fa`,
then the rows; per tree the median and range of the sweep ratio, of the solver CPU seconds and of the shoulder scenario; the paired P minus M of
each pair. Verdict, for the sweep and for the shoulder scenario separately: `HOST` (P's median lies within M's range or below it), `DIFF`
(P above M in all three pairs and above M's range), `UNCLEAR` otherwise. No opinion, no fix, no budget proposal. Time box: 2 h 30.


Comms topic `measure-stress-4854`