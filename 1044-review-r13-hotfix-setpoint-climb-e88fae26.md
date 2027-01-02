Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-hotfix-setpoint-climb-e88fae26
Model: opus because it signs a hotfix that changes what real houses are told to do.
Decision: whether e88fae268bbec8c01824c9e30b0af04099079a86 merges and goes out in v12.0.1.

You are the fix reviewer (`dev/governance/roles/fix-review.md`), not the builder; read that contract whole and work detached at the commit. Fault: #5064. Its `RESULT.md`, `BODY.md` and `TITLE.txt` are on `refs/heads/probe/pre-t-hotfix-r13-setpoint-climb`, the commit on `refs/heads/handoff-wip/r13-hotfix-setpoint-climb`. Other jobs repair the sibling faults of group R13-HOTFIX-LIVE-1 (#5064, #5065, #5066, #5067, #5070) at the same time.

1. Reproduce the fault of the issue on the merge base with a harness of your own, not the builder's tests; then run it on the commit.
2. The cause is repaired where it is owned, without a threshold, flag or special case that only hides it.
3. Null controls of your own: houses the fault never touched plan as before (one and two zones, one and two stores, combi, with and without the actuator concerned). Name the largest difference and its cost.
4. An installation that updates with stored data from v12.0.0 comes out right without a reset.
5. Each new test fails for its mutant and for a second wrong value of yours. `tests/mutation_table.py --scope changed` with `--max 0`, `tests/structure.py`, the scoped gate, golden claims by the rules.
6. `git merge-tree --write-tree origin/main e88fae268bbec8c01824c9e30b0af04099079a86` and the same with each sibling's `handoff-wip/r13-hotfix-*` head: clean, or name the conflict and which should merge first.
8. The mutation pins are still being measured and come as a later commit: judge the code and the tests, run  on the changed lines for your own proof, and do not block on unpinned sites. BODY.md and TITLE.txt may be missing yet: then leave point 7.
7. `BODY.md` describes this head, closes its issue by the contract's wording, and holds no detail of any installation beyond the issue.

`RESULT.md` on `refs/heads/probe/pre-t-review-r13-hotfix-setpoint-climb-e88fae26`, first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <class>`, then the points with their numbers, each note with its `Carry:` to a live group. Save and push after each step: a patch release waits for this. No other push, no pull request, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-hotfix-setpoint-climb-e88fae26`