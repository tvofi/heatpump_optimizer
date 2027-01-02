Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-p3-survivor-tests
Model: opus because it judges whether tests can fail for the right reason.
Decision: whether the test-only commit fc0f6f26418091b4876c8c7273fa6a7b887d2cc1 merges.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), not the builder. The commit is on `refs/heads/handoff-wip/r13-p3-survivor-tests`; the builder's `RESULT.md` and `BODY.md` are on `refs/heads/probe/pre-t-land-r13-p3-survivor-tests`. Work detached at that commit.

1. Test-only: no production line, no budget, no fixture changed. 2. For each new check: the mutant it was written for fails it, a second wrong value of your own fails it too, and the unchanged code passes. No check repeats a production formula, and none passes when its subject never ran. 3. The time the checks add to their script. 4. The scoped gate for the diff, `tests/structure.py`, and `git merge-tree --write-tree origin/main` with the commit. 5. `BODY.md` describes this head and passes `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md`; name what it lacks, do not repair it.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-p3-survivor-tests`, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <class>`, then the points with their numbers, each note with its `Carry:` to a live group. Save and push after each step. No other push, no pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-p3-survivor-tests`