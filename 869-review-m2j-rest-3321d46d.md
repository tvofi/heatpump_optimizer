Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-m2j-rest-3321d46d

Model: opus because it reviews repairs of faults that reached users and the time limits of the required checks
Decision: whether the second merge of the round's closeout (late repairs and safety repairs) may go in.

Part REST: the reviews probe/pre-t-review-m2-rest-fe8fa4f6 (a370b5e09d), probe/pre-t-review-l1-partb-6714408a (f45b75adbd) and probe/pre-t-review-l1-4bbe6752 (96925bc1a0).
tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Role: dev/governance/roles/fix-review.md; you wrote none of this. Head: 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d (refs/heads/handoff-wip/r12-cloud-m2-joined). Base: e6494df9f1ae41f006d10eac922fbf4f9bd0d47b, the first merge, already reviewed: review only e6494df9..3321d46d. The pieces were reviewed one by one before they were joined, and every review asked for changes. This is the difference review of the joined tree: are the findings repaired, and did the join lose or add anything?

1. A table with one row for EVERY finding of the reviews named below: the finding in a few words, the commit and file:line that repairs it here, and REPAIRED, NOT REPAIRED or DISMISSED WITH REASON. For each REPAIRED finding that touches production code, run the finder's own reproduction red at its old head and green here; a mutant of the repair turns a test red; a null control.
2. The join: for each commit of the range whose original stands on handoff/r12-late-repairs, handoff-wip/r12-late-repairs or the L1 branches those reviews name, compare its patch with the original (`git range-diff` or patch against patch). Name each line lost or changed and say why. Look for a resurrected or doubled block (this happened twice this week).
3. Read whole: the changes to .github/workflows (coverage deadline base 60 to 80, closures 150 to 210 minutes, instrument-self-tests 45 to 75): does each inner deadline still end before the job's own limit, so that a cut job says so, and is any check weakened? tests/golden/card_claimed_drift.txt: is every claim true and every drift claimed (tests/env_drift.py)? The new row winter/1z/space/valve-hybrid in tests/stress_budgets.json: a new scenario or a raised limit, and is its cost measured? Texts in six languages, the settings store and an older store that still loads, tools/audit/seat/closeout.py.
4. Run whole at this head: tests/entities.py, tests/config_flow_steps.py, tests/debug_collect.py, tests/doc_claims.py, tests/structure.py, tests/env_drift.py --all, node tests/card.mjs, node tests/card_drift.mjs, tools/audit/seat/closeout.py --self-test. Print each command with its return code and last line.

Take no finding as repaired because a commit message says so. Two small additions follow on this branch (a zone-group test in tests/features_actuation.py and pins for two mutants); a short delta review takes them, so do not wait for them.
Publish early and often to refs/heads/probe/pre-t-review-m2j-rest-3321d46d, RESULT.md, first line exactly `Fix review: approve 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d` or `Fix review: changes needed 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d` or INCOMPLETE. Then new findings, worst first: file:line, which house, how to see it, the smallest repair, `Carry: #<number>` or `Carry: dismissed: <reason>`. Then the table. Say what was not covered. No repair of your own, no push elsewhere, no comment on GitHub. A security matter: write only 'one private finding' and keep its text out of every ref. No host names, home paths or session links in any ref.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-m2j-rest-3321d46d`