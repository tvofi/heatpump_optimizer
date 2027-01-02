Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# Fixer, repair round 1: the store pull request #4897

You are the fixer under `dev/governance/roles/fixer.md`; read it, `CLAUDE.md` and `dev/governance/rules/` first. Repository tvofi/heatpump_optimizer. Topic: `r12-fix-seam-store`. Call the owner tvofi.
Start from the resolution on wave 1b: `git fetch origin refs/heads/handoff-wip/r12-seam-store-on-w1b` (if it is not there yet, wait at most 10 minutes, then stop with BLOCKED.md). The resolution is a pure
merge and stays separate: your code change is its own commit(s) on top. #4897's head does not move until the five wave 1 production heads are on main; push no pull request branch.

## The verdict you answer

`git fetch origin refs/heads/probe/pre-seam-store-caae4689` and read verdict.md and its ev/. Its first line: Fix review: blocked 9b1737721e70e5b8b0a98a4bd69ba80608e42673 class-open: store.peek beside the owner's failing read (coordinator._stored_fuse_advisor)
Every block item, class not instance (the review reports a peek race confirmed through real setup). Failing test first, mutation proof, a null control for every figure.

## Return
Push the head to `refs/heads/handoff/r12-fix-seam-store` and the body with `tools/audit/seat/body_push.sh`, starting from the live PR body. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 before any prepr or
handoff push, and unset both before any self-test. No structure budget is raised; VERSION, manifest, release notes and claim files stay byte-identical. Then post DONE and end your session.


## Scope, read by the coordinator 19:01Z (this wins over anything above it)

Only this blocker: `store.peek` samples `unread` while the owner's own read is still in flight; if that read fails, the block is lifted and the next save
overwrites the month. Plus the arm in `tests/finite_boundary.py` with two reads of one key at once, failing first. `ev/peek_race_coord.py` (on
probe/pre-seam-store-caae4689, 9c865203) is the reviewer's measure: the late arm must keep the month; the early and ok arms are unchanged. Waiting for the
read in flight is one way; you choose. No other scope.
Base: handoff-wip/r12-seam-store-on-w1b if that seat has handed it off, else caae4689662dfa20871d07952f6189991513ec95 (do not wait for it); say which in DONE.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-seam-store-r1`