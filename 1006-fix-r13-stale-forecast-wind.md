Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r13-stale-forecast-wind

Model: opus because it changes what the solver is given when the forecast has ended.
Decision: whether the second repair for a forecast that has ended may merge.

tvofi/heatpump_optimizer, full history. Contract: dev/governance/roles/fixer.md. Commit 576d005f44761506c870a913f1441db02cae9c73 (on ab997709dd, branch handoff-wip/prework-r13-stale-weather-and-mode or the ref the review names) was blocked: read refs/heads/probe/pre-t-review-r13-stale-weather-and-mode whole, RESULT.md, harness/ and results/. In short: a plan made after the forecast has ended repairs the temperature but sets the wind to 0, so a house loses the heat the wind takes (19 % less at 4 m/s, 36 % less at 8 m/s) and gets colder than before.
1. Repair every blocking point in the review, the second one too. The likely repair for the first is to keep the last row's wind; look at what the code does with sun and every other forecast column in the same step, and treat them by one rule with a stated reason, no special case.
2. Failing test first, importing the production function; mutation proof on the lines you add. Run the reviewer's harness at the base 9fdad610b6 and at your head. No set-up may be worse than before: with and without an outdoor thermometer, calm, 4 and 8 m/s, one and two zones, with hot water; null: a forecast that has not ended plans bit for bit the same.
3. Build it as one commit on current main WITHOUT ab997709dd (that one was reviewed `merge` and goes in alone); check that the two join without a conflict.
Push it to refs/heads/handoff-wip/r13-stale-forecast-wind (no pull request, no `handoff/` ref). tests/structure_budgets.json is not raised. RESULT.md on refs/heads/probe/pre-t-fix-r13-stale-forecast-wind, first line INCOMPLETE until done, then `Fix done: <40-hex>`. No comment on GitHub, no attribution lines.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r13-stale-forecast-wind`