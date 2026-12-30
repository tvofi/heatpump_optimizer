Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# entities-under-coverage-e6494df9

Decision: whether four entity checks that failed under the coverage tracer hold back the merge of fix/r12-main-repair at e6494df9f1.

tvofi/heatpump_optimizer. Read-only except your one result ref `probe/pre-t-entities-under-coverage-e6494df9`: no pull request, no other push, no repair. Post your comms INIT line and one heartbeat first. `git fetch -q --unshallow --tags origin; git fetch -q origin refs/heads/fix/r12-main-repair` and check out e6494df9f1ae41f006d10eac922fbf4f9bd0d47b detached (it must be that commit, else say SETUP-REFUSED).

The coverage job's measuring step (`tools/coverage/coverage_tree.sh fast`) ran `tests/entities.py` in the cloud at this commit and it ended with `4 of 3498 ENTITY CHECKS FAILED`. The stored log keeps only its last 400 lines, so nobody knows which four. The same script passes without the tracer. Find the four by name.

Run these three, each to its own complete log, in the interpreter the tests use, with the packages of tests/requirements-ci.txt and tests/requirements-coverage.txt:
1. `tests/entities.py` at this commit, plain (`env -u BASH_ENV -u COVERAGE_PROCESS_START`).
2. `tests/entities.py` at this commit exactly as coverage_tree.sh runs it: read the script and set the same coveragerc, COVERAGE_PROCESS_START, W5P variables and working folder. Do not run the other scripts. If the failures do not appear with this script alone, say so, and look at what the measuring step sets or leaves behind before entities.py that could cause them.
3. The same as 2 at the commit 2ac50c3b08 (an earlier main).

RESULT.md on your ref: `head=e6494df9f1ae41f006d10eac922fbf4f9bd0d47b`, then one table: every check that fails in any of the three runs, its full printed text with its detail, and in which runs it fails. For each check that fails only under the tracer, name the line of the check and the reason the tracer changes its answer, shown by the output, not guessed; write "reason not shown" where you cannot show it. Do not call any of them harmless; that is the reader's decision. Push an interim RESULT.md with the names as soon as run 2 ends.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `merge-1`