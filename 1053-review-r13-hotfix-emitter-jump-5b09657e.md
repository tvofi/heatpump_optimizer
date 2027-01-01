Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-hotfix-emitter-jump-5b09657e
Model: opus because it answers for a merge of production code.
Decision: whether pull request 5081 (#5067) may merge at 5b09657e0c8249651ef5dc9f65aa0fb7eecb410c.

You are the fix reviewer (`dev/governance/roles/fix-review.md`) for a merge resolution only. The verdict at `refs/heads/probe/pre-t-review-r13-hotfix-emitter-jump-51faa806` says merge at 51faa806ace7283fed1ef5d0ad53b10b0d581cd1. 5b09657e0c8249651ef5dc9f65aa0fb7eecb410c is that commit with main 8eef4ff1b8be7808075df70a4a96b467a687d698 merged in by the repository's merge drivers. `review_carry.py` refuses the carry because one line of the branch's own diff differs: `class_excess_loc` in `tests/structure_budgets.json`, 13989 to 13985 before, 13980 to 13976 now, and the `recorded_at` line.
1. Build the merge yourself (`python3 tests/env_drift.py --install-merge-driver`, the other drivers of `.gitattributes` installed as the tree says, then merge): the tree equals 5b09657e0c8249651ef5dc9f65aa0fb7eecb410c's.
2. Every line the branch adds or removes outside that file is the same before and after; in `tests/features_model.py`, `tests/features_plan.py` and `tests/guard_pins.py` each side's sections are whole.
3. `python3 tests/structure.py` passes at 5b09657e0c8249651ef5dc9f65aa0fb7eecb410c, and `tests/features_model.py` and `tests/guard_pins.py` pass.
Nothing else. Aim at 20 minutes; long scripts in the background.

Result: `RESULT.md` on `refs/heads/probe/pre-t-review-r13-hotfix-emitter-jump-5b09657e`, first line exactly `Fix review: merge 5b09657e0c8249651ef5dc9f65aa0fb7eecb410c` or `Fix review: request_changes 5b09657e0c8249651ef5dc9f65aa0fb7eecb410c <slug>`; every note ends with `Carry: R13-HOTFIX-LIVE-1` or `Carry: dismissed: <reason>`.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-hotfix-emitter-jump-5b09657e`