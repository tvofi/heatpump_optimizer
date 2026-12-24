Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# classratchet-w1a: run one test script on batch/r12-w1a

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except the one result ref.
`git fetch origin refs/heads/batch/r12-w1a; git checkout --detach 65a506b610c94c457aa9d5f4c0d0470b61650942`. Set up python as `dev/governance/rules/gate-scoping.md` and `.github/workflows/ci.yml` do for the fast job.
1. `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` ; record rc, the line naming seams_not_carried_not_narrow_parse (if any) and the RESULT line.
2. Publish RESULT.md to refs/heads/ciproxy/batch-r12-w1a-65a506b6-classratchet: lines `batch=65a506b610c94c457aa9d5f4c0d0470b61650942`, `tree=<git rev-parse HEAD^{tree}>`, the command, its rc and those lines, then `VERDICT: PASS` only if rc is 0, else `VERDICT: FAIL` with the FAIL lines verbatim. Then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `class_ratchet on batch/r12-w1a`