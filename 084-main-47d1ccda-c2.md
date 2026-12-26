Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

HOW TO RUN (binding, overrides any 'wait with sleep' wording below): the session refuses repeated check-type calls, so never poll. Write ONE script that does everything: checkout, merge as this brief says, every command with its rc, then writes RESULT.md (head=, target=, main=<sha>, tree=, each command and rc, FAIL lines, VERDICT line), commits and pushes it to your result ref. Publish at the end also after a failure or a time limit, through a `trap` on EXIT/TERM, naming which scripts finished and which did not run (never FAIL for one that did not run). Start the script once in the background (run_in_background), then END YOUR TURN; the completion notice wakes you. No sleep/tail loop. Never set FRUGAL_ALLOW_INLINE.
ENVIRONMENT (binding): a test script run outside tests/run.sh needs `PYTHONPATH=tests/hastub:custom_components:tests`; without it homeassistant is missing. homeassistant is never installed. Set it in your script for every command; a step that failed with ModuleNotFoundError homeassistant is re-run, never reported as not run or red.

# main-47d1ccda-c2: full cloud test of main, rest of part c, half 2 (release candidate; highest priority)

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except the one result ref. `git fetch --unshallow --tags origin; git fetch origin main`; detached checkout of 47d1ccda4ec6353cfe235dab2b845db5c85165de (merge nothing). Set up as `.github/workflows/ci.yml` does; `python3 tests/env_drift.py --install-merge-driver`.
Run exactly these commands, in this order (finite_boundary last if listed):
- python3 tests/finite_boundary.py
- python3 tests/class_ratchet.py
- python3 tests/layout.py
- python3 tests/deployment_shape.py
- python3 tests/env_drift.py --all origin/main
A FAIL: say whether it is also red at tag v11.0.5.
Publish RESULT.md to refs/heads/ciproxy/main-47d1ccda-c2: `head=47d1ccda4ec6353cfe235dab2b845db5c85165de`, `tree=<sha>`, `main=47d1ccda4ec6353cfe235dab2b845db5c85165de`, every command with its rc, every FAIL line, then a line beginning exactly `VERDICT: PASS` or `VERDICT: FAIL`. Then end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `main-47d1ccda-c2`