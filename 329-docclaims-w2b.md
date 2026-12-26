Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# docclaims-w2b: doc_claims.py on the wave 2b batch tree without one long sentence

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except the one result ref.
`git fetch --unshallow origin; git fetch origin refs/heads/batch/r12-w2b`; detached checkout of a19c1343a92f5416c3eb996dfde7bcd195866e54. Set up as `.github/workflows/ci.yml` does.
In tests/harness_headers.py the sentence beginning "Frozen baseline files that predated this check are grandfathered per" is over 40 words (the comment ratchet).
1. Split that one sentence into sentences of at most 40 words, keeping its meaning; change nothing else. Record `git diff` in the result.
2. `PYTHONPATH=tests/hastub python3 tests/doc_claims.py > dc.log 2>&1; echo rc=$?` (about 6 minutes: run in the background, poll, never one call over 240 s).
3. Publish RESULT.md to refs/heads/ciproxy/batch-r12-w2b-a19c1343-docclaims: `batch=a19c1343a92f5416c3eb996dfde7bcd195866e54`, the diff, the command, rc, the summary line,
   every FAIL line, then `VERDICT: PASS` if rc 0 else `VERDICT: FAIL`. Then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `docclaims-w2b`