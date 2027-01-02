Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-ha-deps

Model: sonnet because the reviewer named each fault, its place and its smallest repair, and each has a case that must go red.
Decision: whether the two pull requests for automatic Home Assistant type updates are ready for their second review.

tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Round 13 preparation: no pull request, nothing merges before v12.0.0. Follow dev/governance/roles/fixer.md at main (failing test first, mutation proof).
Read the review: 7c412f1031 or newer on refs/heads/probe/pre-t-review-r13-ha-deps, RESULT.md. PR 1 is 2814d8740e629749312df6f76920f3318829cb2c, PR 2 is 4ca626ed8f1f8867230c4d1e419010bf3e408f09 (contains PR 1).
Push the repaired heads to exactly refs/heads/handoff-wip/r13-ha-deps-pr1 and refs/heads/handoff-wip/r13-ha-deps-pr2 (PR 2 on top of the repaired PR 1), and RESULT.md, first line INCOMPLETE until done, to exactly refs/heads/probe/pre-t-fix-r13-ha-deps. Checkpoint every 20 minutes.
Repair F1, F2, F3, F4, N1 to N5, P1, P2, P3. Choices already made:
- F1: do not arm auto-merge at all. Approve, then merge by API with the sha whose conditions were read, only once `gate` is green at that sha, in a later scheduled run or on workflow_run, as tools/audit/seat/selftest_absorb.py does. All nine conditions are read again in the run that merges. With the switch off nothing is approved or merged, and an earlier approval of the App at that head is dismissed.
- F2: refuse to update a branch that is not exactly one commit by the App touching the lock alone.
- F4: one refused case for each condition, asserting the text that names that condition. Then delete each condition in turn: every deletion must turn a test red. Show the table; the review counted 15 of 17 survivors.
- P1: write only what the tree guarantees after the repair. It is a policy text: keep the change to the two sentences.
Null control: the one good case still passes everything. Do not touch the repository variable HA_TYPING_AUTOMERGE, no workflow dispatch, no secret read.
RESULT.md: one line per finding with commit, failing test before, passing after; rc and last line of tests/entities.py, tests/typing_ruler.py's own tests and tools/ci/ha_typing_bump.py --self-test if it has one; the three budgets tests/structure.py prints. Your work is reviewed by another seat.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-ha-deps`