Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin cb841675c324d4c231eabb7ad5134e326f97adbf && git show cb841675c324d4c231eabb7ad5134e326f97adbf:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

HOW TO RUN (binding, overrides any 'wait with sleep' wording below): the session refuses repeated check-type calls, so never poll. Write ONE script that does everything: checkout, merge as this brief says, every command with its rc, then writes RESULT.md (head=, target=, main=<sha>, tree=, each command and rc, FAIL lines, VERDICT line), commits and pushes it to your result ref. Publish at the end also after a failure or a time limit, through a `trap` on EXIT/TERM, naming which scripts finished and which did not run (never FAIL for one that did not run). Start the script once in the background (run_in_background), then END YOUR TURN; the completion notice wakes you. No sleep/tail loop. Never set FRUGAL_ALLOW_INLINE.
ENVIRONMENT (binding): a test script run outside tests/run.sh needs `PYTHONPATH=tests/hastub:custom_components:tests`; without it homeassistant is missing. homeassistant is never installed. Set it in your script for every command; a step that failed with ModuleNotFoundError homeassistant is re-run, never reported as not run or red.

# ciproxy-records-4901-4902: cloud records for the two stamp-batch record PRs

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except the two result refs. `git fetch --unshallow --tags origin; git fetch origin main refs/pull/4901/head refs/pull/4902/head`. #4901 head 8c77f81776c73e4e691c724f8c47dd1860629613 (delivery rows only), #4902 head 77275af45a0152e835c1b31664b383d3d781789c (dev/programme/RULINGS.md only). Set up as `.github/workflows/ci.yml` does.
For EACH head, in a clean detached checkout with origin/main merged (`python3 tests/env_drift.py --install-merge-driver` first): list the changed files against the merge base (a file outside the description above is a FAIL), run the gate as CI runs it (GATE_SCOPE=auto ./tests/run.sh against origin/main), node tools/policy/policy_lint.mjs, node tools/policy/brief_lint.mjs, python3 tests/closure.py no-copies.
Publish RESULT.md twice, to refs/heads/ciproxy/4901-8c77f817 and refs/heads/ciproxy/4902-77275af4: `head=<head40>`, `target=<head40>`, `main=<sha>`, `tree=<sha>`, every command with its rc, every FAIL line, then a line beginning exactly `VERDICT: PASS` or `VERDICT: FAIL`. Then end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `ciproxy-records-4901-4902`