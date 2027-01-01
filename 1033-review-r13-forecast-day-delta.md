Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-forecast-day-delta
Model: opus because it signs the merge of a production fix.
Decision: whether the merge verdict at 84450037e0c42a82b28f0fca24a183a68dc6c209 stands at 7d91f77b2e28fa633bd6153bbb264e72d1d08ebc.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), not the builder. Review the delta only: `git diff 84450037e0c42a82b28f0fca24a183a68dc6c209 7d91f77b2e28fa633bd6153bbb264e72d1d08ebc` (commit on `refs/heads/handoff-wip/r13-forecast-day`, five pin files of `plan_step.py` `read_instants`). The earlier verdict is `RESULT.md` on `refs/heads/probe/pre-t-review-r13-stale-forecast-wind`.

1. Nothing but the five pin files changes. 2. Each pin is true: apply the mutant it names and see the driver it names fail; control green. 3. `tests/mutation_table.py --scope changed --base <merge base>` with `--max 0` accepts the head. 4. `git merge-tree --write-tree origin/main 7d91f77b2e28fa633bd6153bbb264e72d1d08ebc` is clean. 5. `BODY.md` on `refs/heads/probe/pre-t-land-r13-forecast-day` describes this head.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-forecast-day-delta`, first line INCOMPLETE until done, then `Fix review: merge 7d91f77b2e28fa633bd6153bbb264e72d1d08ebc` or `Fix review: request_changes <40-hex> <class>`, then the points in a few lines, each note with its `Carry:` to a live group. No other push, no pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-forecast-day-delta`