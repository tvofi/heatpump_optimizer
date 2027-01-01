Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-r13-hotfix-floor-reason-f90a357d
Model: opus because it judges a hotfix that ships in v12.0.1.
Decision: whether pull request 5077 (issue #5066) merges at f90a357d0a3e7ceaa58a3866de2cfa685956d454.

Second round, the difference only. Contract: `dev/governance/roles/fix-review.md`. Round 1 is RESULT.md on refs/heads/probe/pre-t-review-r13-hotfix-floor-reason-b524c0a3: it blocks on one missing check (F1) and calls the production code right. Since then: 18 mutation pins (788116a2e0b95a6f8f0b361e7511e1d60c1474cc), round 1's own patch of `tests/guard_pins.py` (34ab9e0bfc24d5ad473956c1d65f6a202a98973d), and a merge of main (f90a357d0a3e7ceaa58a3866de2cfa685956d454).

1. F1: the check is in the tree at f90a357d0a3e7ceaa58a3866de2cfa685956d454, passes, and fails with `k` replaced by `0` in `slot_drivers._missed_floor`.
2. `git diff origin/main...f90a357d0a3e7ceaa58a3866de2cfa685956d454` holds no production line that `git diff 2c64fe34c4503cd03de6a694d60c81cb6c48ed44 b524c0a33eb9ac779a81aacf47e06f2cd2cbd512` lacks, and the merge dropped none (read the merged files both sides touched).
3. `tests/guard_pins.py`, `tests/structure.py`, `tests/mutation_table.py --scope changed --max 0`, and round 1's gate scripts that were left unrun and that the merge can reach, several at once. GitHub's own run at this head counts for a script it has finished.
4. The pull request's body describes this head.

RESULT.md on `refs/heads/probe/pre-t-review-r13-hotfix-floor-reason-f90a357d`: first line INCOMPLETE until done, then `Fix review: merge <40-hex>` or `Fix review: request_changes <40-hex> <class>`, then the points, each note with its `Carry:` to a live group. This is a short job: aim for 30 minutes. No other push, no comment on GitHub, no attribution lines.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-r13-hotfix-floor-reason-f90a357d`