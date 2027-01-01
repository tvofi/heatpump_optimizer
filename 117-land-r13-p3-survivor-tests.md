Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# land-r13-p3-survivor-tests
Model: sonnet because the tests exist and the mutation run is the oracle.
Decision: whether the tests on an old branch still add something main lacks, and go to review.

`refs/heads/handoff/r12-pr4958-p3-complete` (`ea8d5d2ec52`) holds four commits that never reached main: tests that pin eight surviving mutants, two triaged as equivalent, and a skip in the test harness. Merged into today's main it still adds 22 files with about 944 lines.
1. On a branch from `origin/main`, take the change per test, not as one block. For each: does main already hold a test that kills the same mutant (its ledger under `tests/mutation_ledger/`)? Drop what main has. Drop a test that pins behaviour main has changed since, and say so.
2. Keep what is left only if it fails on its mutant and passes on main: prove both, per test.
3. Records and ledger files by the project's own tools, never by hand. No production file changes, no budget raise.
4. Run the tests the diff selects.
Commit without attribution lines, as hpo-fixer. Push to `refs/heads/handoff-wip/r13-p3-survivor-tests`. Report on `refs/heads/probe/pre-t-land-r13-p3-survivor-tests`: `RESULT.md` with a table (test, mutant, kept or dropped, why), the commit, and what was not run; `BODY.md` with the headings of `.github/PULL_REQUEST_TEMPLATE.md`. "Nothing is left to land" is a valid result. Open no pull request.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `build`