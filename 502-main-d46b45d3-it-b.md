Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

VERDICT RULE (binding, overrides any other wording in this brief): RESULT.md starts with `VERDICT: INCOMPLETE`. `VERDICT: PASS` is written only by the last step of the script, after every planned command has run and each has rc 0. The EXIT/TERM trap publishes what ran and NEVER writes PASS. A list of the planned commands stands at the top, each with its rc or NOT RUN.
HOW TO RUN (binding, overrides any 'wait with sleep' wording below): the session refuses repeated check-type calls, so never poll. Write ONE script that does everything: checkout, merge as this brief says, every command with its rc, then writes RESULT.md (head=, target=, main=<sha>, tree=, each command and rc, FAIL lines, VERDICT line), commits and pushes it to your result ref. Publish at the end also after a failure or a time limit, through a `trap` on EXIT/TERM, naming which scripts finished and which did not run (never FAIL for one that did not run). Start the script once in the background (run_in_background), then END YOUR TURN; the completion notice wakes you. No sleep/tail loop. Never set FRUGAL_ALLOW_INLINE.
A result with any NOT RUN step is never PASS: end with VERDICT: NOT RUN and the list. Run every command your brief names, by its command; do not choose a subset.
ENVIRONMENT (binding): a test script run outside tests/run.sh needs `PYTHONPATH=tests/hastub:custom_components:tests`; without it homeassistant is missing. homeassistant is never installed. Set it in your script for every command; a step that failed with ModuleNotFoundError homeassistant is re-run, never reported as not run or red.

# main-d46b45d3-it-b: the instrument-self-tests job of governance.yml at main d46b45d3, the second half (everything after the first half; split at the middle step by count)

tvofi/heatpump_optimizer. Read-only: no pull request, no branch push except the one result ref.
`git fetch --unshallow --tags origin; git fetch origin main`; detached checkout of d46b45d398089621ed95b75472d37d67034498f9. Set up as `.github/workflows/governance.yml`'s instrument-self-tests job does; PYTHONPATH=tests/hastub:custom_components:tests.
Run the second half (everything after the first half; split at the middle step by count) of that job's run steps, in file order, each by its command, one script, none left out (list them at the top of RESULT.md first). Known red that is not new: the prepr self-test "6b refuses a recording that exited non-zero as failed" (also red at v11.0.5 in this environment, ciproxy/main-47d1ccda-i-r2); record it as such with its figures and compare any other red with that run.
Publish RESULT.md to refs/heads/ciproxy/main-d46b45d3-it-b: `head=d46b45d398089621ed95b75472d37d67034498f9`, `target=d46b45d398089621ed95b75472d37d67034498f9`, `main=d46b45d398089621ed95b75472d37d67034498f9`, `tree=<sha>`, every step with its rc or NOT RUN, every FAIL line, then the verdict line. Then end.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `main-d46b45d3-it-b`