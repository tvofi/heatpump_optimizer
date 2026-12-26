Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# stressbase-4854: does one stress check fail on #4854's merge base?

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except the one result ref.
Question: at head bd5117ce666415f8c24a7d0e7f935cf86ccf7a31, `tests/stress.py` fails "shoulder: cheaper than holding the setpoint [4.76 vs 3.96]". Does the same
check fail on the merge base d5d04e266d5ac7d3baefa095c5c240dec232f96b?
`git fetch --unshallow origin; git fetch origin d5d04e266d5ac7d3baefa095c5c240dec232f96b`, detached checkout there, python set up as `.github/workflows/ci.yml` does for the fast job.
1. `PYTHONPATH=tests/hastub python3 tests/stress.py > stress.log 2>&1; echo rc=$?`, alone on the box. Never wait in one tool call longer than 240 s; run it in the background and poll.
2. Publish RESULT.md to refs/heads/ciproxy/stressbase-4854-d5d04e26: `base=<head>`, rc, every line containing "shoulder:", every FAIL line, and the last summary lines.
   Then `VERDICT: PASS` if the shoulder check line is ok on the base, `VERDICT: FAIL` if it fails there, verbatim either way. Then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `stressbase-4854`