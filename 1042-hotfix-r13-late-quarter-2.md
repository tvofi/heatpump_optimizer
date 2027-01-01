Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# hotfix-r13-late-quarter-2
Model: opus because it changes what real houses are told to do and ships in v12.0.1.
Decision: whether the repair of #5065 is right also where a fuse or a power limit caps the hot-water charge.

You continue a hotfix. Code: refs/heads/handoff-wip/r13-hotfix-late-quarter at 20957512e7bdebd43e19da6d48e842a208ad6b78. Its result, BODY.md and TITLE.txt: refs/heads/probe/pre-t-hotfix-r13-late-quarter. Its review, still being written and heading to request_changes: refs/heads/probe/pre-t-review-r13-hotfix-late-quarter-20957512. Read all three first, and read the review again before you end: every blocking point in it is yours, not only the one below. Contract: `dev/governance/roles/fixer.md`.

The blocking finding: `solve_lead.hot_water_off` calls the hot water idle under half of the pump's maximum (`p_max / 2`). Where a main fuse caps the charge at 2.1 kW of 5, a running charge reads as idle, so each slow plan stops it when it lands. 200 l tank at 44 °C, 8-minute solves, 3 hours: 180 min under 45 °C against 18 on the merge base, 11 starts against 3, 39.2 °C at 18:00 against 52.1.

1. Reproduce it with the reviewer's harness; write the failing test first.
2. Repair the cause, not the number: whether hot water runs in a quarter is what the plan in force decided there (its own on/off or duty), never a share of the pump's size. No other threshold in its place. Check every other comparison in the new module for the same thing: space heating, two stores, a combi tank, a backup heater, a power limit per quarter, an inverter at its lowest step, a pump that serves both at once.
3. Null controls: a house without a cap plans as at 20957512e7bdebd43e19da6d48e842a208ad6b78; 20-second solves give main's plans; a capped house on slow solves is at least as warm, with no more starts, than on the merge base. Give the largest difference of each.
4. Then the contract's rest for the changed lines: mutants, pins, structure, the gate scripts the diff reaches (scoped, several at once), stress counts, a clean merge with origin/main and with each refs/heads/handoff-wip/r13-hotfix-* head (floor-reason appends to the same place of `tests/features_plan.py`: put your section elsewhere so both merge clean).

Push the code to refs/heads/handoff-wip/r13-hotfix-late-quarter (fast-forward), and RESULT.md, BODY.md, TITLE.txt to refs/heads/probe/pre-t-hotfix-r13-late-quarter-2. First line of RESULT.md: `Fix done: <40-hex>` or `Fix stopped: <reason>`. The gate's pins: see `dev/governance/rules/ci-autofix.md`; a commit that changes measured lines owes its mutant pins before you end. Open no pull request.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `hotfix-late-quarter-2`