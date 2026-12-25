Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `r12-measure-stress-main`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Measurement: does main itself exceed the stress sweep budget on a cloud box?

Three stand-ins read `tests/stress.py`'s "the sweep as a whole costs what it has always cost, relative to this machine" over its 68.54x budget:
#4811 69.15x, alone 66.80x; #4852 71.76x, alone 71.22x; #4854 68.90x, alone 76.60x. main was never measured. Measure, change nothing.

Trees, each in its own detached worktree, full SHAs from `git rev-parse`:
- M = origin/main at a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3
- B = c2f41ca8ac4ee9382702b0d19c31ab8dfb575871 (main before #4811, the base of both heads)
- P52 = 1334ef29ff47db8a890044a9d4c3563cae89c761
- P54 = 28028f372e787f698fe291b7a56f96605712d674

Nothing else may run on the box: no gate, no self-test, no second worktree job. Heartbeats only. Same venv and PYTHONPATH for all.
Run `tests/stress.py` alone in this order: B, P54, M, P52, then P52, M, P54, B, then B, P54, M, P52. Twelve runs, one at a time, under
`tests/gate_lock.py` as stress.py wants it. For each log: tree, start time, rc, solver CPU seconds, reference CPU seconds, the ratio, nproc, the
CPU model line and the load average before the start. Push the table after every full pass, so an early end still gives an answer.

Return `RESULT.md` on `refs/heads/probe/r12-stress-main`: the twelve rows; per tree the median and range; per head its paired difference from B
and from M in each pass; and for each head one of: `HOST` (its median is within the range of B and M), `DIFF` (above the range of both in every
pass), `UNCLEAR`. No opinion, no fix, no budget proposal. If time runs short, finish whole passes, not single runs. Time box: 2 h.


Comms topic `r12-measure-stress-main`