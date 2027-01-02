Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-card-python-test
Model: opus because it judges whether a new test reads the card's values soundly, and three repairs a user sees.
Decision: whether `b5e500ff45aba882c2a448da6e68a95e387a5326` may be opened as a pull request and merged.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), from a detached worktree at that commit. You wrote none of it.
- The change: `refs/heads/handoff-wip/r13-card-python-test`, one commit on `1af297f6c8`; result and body on `refs/heads/probe/pre-t-build-r13-card-python-test` (`282ebfc529`).
- Settled by the orchestrator: the quiet-mode step stays 0.01. #3783 made it so on purpose, and the brief that asked for 0.05 had missed that. Do not reopen it; do check that the declared exception cannot hide a wrong step.

Look at these, each with your own run:
1. Plant at least six wrong values the builder did not plant: another limit, another fallback, a name read through a new helper, a name read off the wrong entity, a limit built from an expression, a field added without a limit. Which pass unseen? The builder says names read off the wrong non-plan entity are not caught: how many of the 93 names does that leave open, and is it cheap to close?
2. How much does the test break on an innocent change of the card (a renamed variable, a reordered attribute, a moved function)? A test that fails on those costs more than it saves.
3. The three repairs in the card: 26 instead of 24 in both places, and the tank-heating flag read from the hot water temperature sensor. Drive the card with a home that has that sensor off, missing, renamed or unavailable. Does any home read something wrong that it read right before?
4. The unowned one: the card reads `unique_id`, which Home Assistant never puts in a state's attributes, so a renamed entity is not found. Confirm it or refute it, and name the owning seam.
5. Null control, the card fixtures against `dev/governance/rules/claim-files.md`, the structure budgets, the closure checks; and the commit merged with `origin/main`.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-card-python-test`, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: blocked <40-hex> <class>`; then the blocking points, the notes with their `Carry:` markers, and the commands. State what you did not run. Push nothing else, open no pull request, write no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `card-python-test`