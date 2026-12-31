Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# review-m2j-houses-3321d46d

Model: opus because it reviews repairs that write set-points in running houses and change the physics of valve houses
Decision: whether the second merge of the round's closeout (late repairs and safety repairs) may go in.

Part HOUSES: the reviews probe/pre-t-review-m2-safety-f7d6eeec (202aa470a2) and probe/pre-t-review-m2-heat-fe8fa4f6 (6293e2f5b1), and what they rest on (probe/pre-t-late-4967*, -late-5016*, -late-4962*).
tvofi/heatpump_optimizer, full history (`git fetch -q --unshallow --tags origin`). Role: dev/governance/roles/fix-review.md; you wrote none of this. Head: 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d (refs/heads/handoff-wip/r12-cloud-m2-joined). Base: e6494df9f1ae41f006d10eac922fbf4f9bd0d47b, the first merge, already reviewed: review only e6494df9..3321d46d. The pieces were reviewed one by one before they were joined, and every review asked for changes. This is the difference review of the joined tree: are the findings repaired, and did the join lose or add anything?

1. A table with one row for EVERY finding of the reviews named below: the finding in a few words, the commit and file:line that repairs it here, and REPAIRED, NOT REPAIRED or DISMISSED WITH REASON. For each REPAIRED finding that touches production code, run the finder's own reproduction red at its old head and green here; a mutant of the repair turns a test red; a null control.
2. The join: for each commit of the range whose original stands on handoff/r12-safety-s0, handoff-wip/r12-safety-s0, handoff/r12-late-repairs or handoff-wip/r12-late-repairs, compare its patch with the original (`git range-diff` or patch against patch). Name each line lost or changed and say why. Look for a resurrected or doubled block (this happened twice this week).
3. The later commits a0ecb90f99, 382a0517a3, 2e7b837081, 6e823b02f3, 651922375b, b6c476d2ee and 3321d46ddb are new since those reviews: read them whole. Can any of them write a higher temperature, start the pump where it was held off, or drop a learned value of a house that has not changed? A house without the feature a repair is about: the same plan, bit for bit (at least twelve houses, one and two zones, with and without tank, valve and wood).
4. Run whole at this head: tests/features_actuation.py, tests/features_model.py, tests/features_plan.py, tests/features_dhw.py, tests/guard_pins.py, tests/env_drift.py --all, tests/physics_metamorphic.py. Print each command with its return code and last line.

Take no finding as repaired because a commit message says so. Two small additions follow on this branch (a zone-group test in tests/features_actuation.py and pins for two mutants); a short delta review takes them, so do not wait for them.
Publish early and often to refs/heads/probe/pre-t-review-m2j-houses-3321d46d, RESULT.md, first line exactly `Fix review: approve 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d` or `Fix review: changes needed 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d` or INCOMPLETE. Then new findings, worst first: file:line, which house, how to see it, the smallest repair, `Carry: #<number>` or `Carry: dismissed: <reason>`. Then the table. Say what was not covered. No repair of your own, no push elsewhere, no comment on GitHub. A security matter: write only 'one private finding' and keep its text out of every ref. No host names, home paths or session links in any ref.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `review-m2j-houses-3321d46d`