Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-derived-done-ci
Model: opus because it judges a restricted closure recording and a moved self-test against the tree.
Decision: whether pull request 5052 may merge at `1a055a25e75721e329730ba8dc9ce1c3a9a4fef1`.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), from a detached worktree at that commit. You wrote none of it.
- The last merge verdict stands at `e5a548d3ad7f70d02bdcab77b66fb834d44e9a31` (`refs/heads/probe/pre-t-review-r13-derived-done-exact`). Review only the delta `e5a548d3ad..1a055a25e7`, six commits, on `refs/heads/handoff-wip/r13-derived-done-ci`; the builder's result is `refs/heads/probe/pre-t-fix-r13-derived-done-ci`. `review_carry.py` says FRESH-REVIEW for this delta.

1. The function that drives the roster readers moved to the new file `roster_lib_readers.py`, which `roster_lib.py` runs as a subprocess. Does a failing reader still fail the self-test? Plant one fault in a reader and one in the new file.
2. `tests/closure.py` takes the roster readers, the roster and the new file off its INERT list. Is each now in a measured closure, and does an edit of each select the right scripts?
3. The entry of `tests/entities.py` in `tests/closures.json` is a filtered recording, not a plain one: the builder says which files were left out. Is a file that the script reads missing from it? Record the script yourself on Linux and compare; name every difference.
4. The four fixture repositories use `tests/throwaway_git.py`: do those self-tests still test what they tested?
5. Merge with `origin/main` and run `python3 tools/pr/ci_predict.py --self-test`, `bash tools/pr/prepr.sh --self-test`, the self-tests of the three tools, `tests/closure.py no-copies` and `tests/entities.py`.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-derived-done-ci`, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: blocked <40-hex> <class>`; then the blocking points, the notes with their `Carry:` markers, and the commands. State what you did not run. Push nothing else, open no pull request, write no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `derived-done-ci`