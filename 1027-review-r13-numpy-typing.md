Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-numpy-typing
Model: opus because it reviews seven production files.
Decision: whether the numpy typing repair merges, so that Dependabot's pull request 5056 can go green after it.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), not the builder. The commit is `4ee90bafc7b884d12eed9d67ecac354da34f4f5d` on `refs/heads/handoff-wip/r13-numpy-typing`; the builder's `RESULT.md` and `BODY.md` are on `refs/heads/probe/pre-t-fix-r13-numpy-typing`. Work detached at that commit.

1. Read the diff: types only? Show that each changed line returns the same object or value as before (dtype, shape, copy or not), for ordinary, empty and odd inputs; say what an added `np.asarray` costs in the solver's inner calls, if it is reached there.
2. Run mypy --strict with main's pins and with 5056's (numpy 2.6.0, scipy-stubs 1.18.1.3), on Python 3.14; the scoped gate for the diff; `tests/structure.py`.
3. Main has moved since: name any overlap with `git merge-tree --write-tree origin/main 4ee90bafc7b884d12eed9d67ecac354da34f4f5d`.
4. Does `BODY.md` pass `PREPR_SKIP_CLOSURES=1 bash tools/pr/prepr.sh BODY.md`? Name what it lacks; do not repair it.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-numpy-typing`, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <class>`; then the points with their numbers, and each note with its `Carry:`. No other push, no pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `numpy-typing-review`