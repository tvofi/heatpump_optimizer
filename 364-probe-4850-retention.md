Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with topic `r12-probe-4850`: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Probe: why did the retention probe fail once on #4850?

The full cloud CI of #4850 failed `the retention probe for summer/1z/space ran [probe --memory-retain produced no parsable output]`
once; it passed 135/135 alone. #4850 changes stress scope, so the cause is either in its diff or memory/load on the box. Change nothing in any tree you report on.

Trees: P = 4be447b997eb4ed15da2a274957a7c49b31ef61d (`git fetch origin pull/4850/head`), M = 11aa1bc382dc793619841bf3cf6b18c4fb30905b (main), each in its own detached worktree.
Run `tests/stress.py` three times at P and three times at M, alternating, one at a time, alone on the box, under `tests/gate_lock.py`, same venv and PYTHONPATH.
When the retention probe fails, print the probe subprocess's own stderr, stdout tail and exit code (a local, uncommitted print beside the call is
allowed and must be named), plus `free -m` and `dmesg | tail -5` at that moment. List each run's rc, the check counts, peak memory and time.
Return `RESULT.md` on `refs/heads/probe/r12-4850-retention`: first line `head=4be447b997eb4ed15da2a274957a7c49b31ef61d`, the six rows, the captured
failures, and one of `DIFF` (fails on P only, with the cause in the diff named), `HOST` (fails on both, or never, or from the box's memory), `UNCLEAR`.


Comms topic `probe-4850-retention`