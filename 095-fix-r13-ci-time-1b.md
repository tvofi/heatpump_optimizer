Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-ci-time-1b

Model: sonnet because the repair is written out as a diff and each missing check is named with the mutant that shows it.
Decision: parts 1c and 5 of R13-OWNER-CI-TIME open as a pull request; part 5 is dropped if this round does not close it.

tvofi/heatpump_optimizer, full history; dev/governance/roles/fixer.md at main. Head d82171779cbfe3edd5e870d68826eca1437d51dd (refs/heads/handoff-wip/r13-ci-time-1). The review: refs/heads/probe/pre-t-review-r13-ci-time-1, blocks 1 to 3, with harness/repair.diff, harness/sig.py, harness/mut.py, harness/probe.py.
1. harness/repair.diff; harness/sig.py then leaves 0 drivers in all six cases.
2. The two planted drivers that pin the main-process test (os.getpid) and `if run.stopped: return True`; harness/mut.py: 12 of 12 killed.
3. The fake records `stop` and the check asserts it; deleting either `stop=True` in main() is red.
4. Join with origin/main; tests/entities.py whole; prepr.sh scoped. BODY.md by the template and TITLE.txt: the body says plainly that the median does not move (0 % of 98 minutes), what the change is for, and that .github/workflows/tests.yml is code-owned.
Push to refs/heads/handoff-wip/r13-ci-time-1b; RESULT.md, BODY.md, TITLE.txt on refs/heads/probe/pre-t-fix-r13-ci-time-1b, first line INCOMPLETE until done, then `Fix done: <head in 40>`. No pull request, no attribution lines.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-ci-time-1b`