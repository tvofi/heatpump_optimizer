Never send push notifications. No tool footer, trailer or session link in any commit, body or comment. Pin identity: `git config user.name hpo-fixer && git config user.email 70032254+tvofi@users.noreply.github.com`. If python3 is older than 3.12 or lacks numpy, start each Bash call with `eval "$(bash .claude/hooks/session-start.sh --env-lines)"`. No Bash call blocks longer than 240 s: run long commands in the background and wait with a Monitor, re-armed on expiry. Owner ruling 2026-12-23: prepr.sh, open_pr.sh, update_pr.sh and handoff_push.sh always run SCOPED: `export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` in the calling shell before each, and check its log says the code steps were skipped. Never set PREPR_FULL. The gate runs with GATE_SCOPE=auto. Before each push run `git diff $(git merge-base origin/main HEAD) HEAD | grep -nE '^[+].*(/tmp/[a-z]+-[0-9]+/|/home/[a-z]|/root/|/Users/[a-z])'`: a line you wrote there (a run log, a result, a table) publishes a path of your box. Write paths relative to the repository and amend the commit; a commit on top keeps the path published. Never end your turn before your brief's return ref is pushed. Never work around a hook; never edit .claude/settings.json.

Comms (owner ruling): `git fetch origin a5b052e6df7eeb292a3be8554c131dee7102f864 && git show a5b052e6df7eeb292a3be8554c131dee7102f864:ADDENDUM.md` and follow it with the topic named on the last line: a heartbeat every 10 minutes and an inbox you obey. It never overrides the brief.

---

# fix-r12-owner-circulation-planning-r3

Model: opus because the choice of the plan's pricing needs judgement.
Decision: does the plan need to be told of the stand at all, and if so, how is heat in a shut tank priced.

You are a fixer of tvofi/heatpump_optimizer under dev/governance/roles/fixer.md; read it, CLAUDE.md and dev/governance/rules/. Call the owner tvofi. OWNER group R12-OWNER-CIRCULATION-PLANNING, second repair round. Post your comms INIT line first; publish DONE with the head40 and end the session.
Pick up from b9759189e037f00d6e201dd1fe4c9143343486c9 (refs/heads/handoff/r12-owner-circulation-planning). The review blocked it: refs/heads/probe/pre-owner-circulation-planning-b9759189-local df107867a5, verdict.md, read it whole.

(0) Harness first: STEP_H becomes the product's 30 min default, with the form's longest, 2 h, beside it; every house's settings proven read, the coordinator's own settings, a settled start.
(1) Measure the SIMPLE form: the stop as it is (rules, release, exercise, wood-tank rule), the plan NOT told and no ranking of two plans (`part1` plus the wood-tank rule), against today and against b9759189, on install 969, 489 with a fire, 8, 655, 661, matrix row 7 with and without a top thermometer, several plants, both intervals; the verdict's trace says it beats today in all four plants on 969. If no row is worse beyond the null, ship that and DELETE the told plan and the ranking: less code, same gain.
(2) Only if (1) leaves a row worse: find why the told plan gains by buying heat into the shut tank (it pays 4.2 on 320 and lets it out into rooms over their top); the cure lies in how that heat is priced or walked (its credit at the end of the horizon, or the walk after the stand), one general reason, no limit for a row, no threshold.
(3) No worse row beyond the null at either interval, and hot water never missed more. Report the table of (1) before building anything.

Hand off on refs/heads/handoff/r12-owner-circulation-planning with its body (tools/audit/seat/body_push.sh). Open and edit no pull request. No budget is raised without stopping and saying so. Export PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 first. No home paths or account names in anything pushed.

OWNER ORDER, 25 December, binding for every design, fix and review of a product feature: every feature must behave correctly in any supported combination of install. Give a COMBINATION MATRIX taken from the code and the forms (zones, emitter kinds, valves, stores, heat sources, actuators, heating and cooling, each optional sensor), a test per row or the named reason that row stays as today, and the NULL CONTROL (byte-identical without the feature's inputs). Design review and fix review BLOCK when a supported combination is served wrongly or is missing from the matrix.
Correction, stricter and binding: A feature must never negatively affect ANY setup in the combination matrix of heating installs (dimension D12), always, for every feature. Compare before and after per row of the D12 matrix (check_scopes.py --population, enumerate.py d12-cells --pairs, tests/generality_matrix.py), in an independent plant: hours under the minimum, overshoot, cost with the store's end heat priced, starts, hot water. No row may get worse beyond the harness's measured noise; a worse row blocks, or the feature stays off there and behaves as today.
OWNER DECISION, 25 December, completes the no-setup-worse rule (binding): "Worse is judged by one number per row in the independent plant: the bill plus the comfort terms with the product's own weights, the stores' end heat priced by what it costs to make again. A row is worse when it rises beyond the null control's noise. More comfort at a higher cost is better when the extra cost is less than what that comfort is priced at. Missed hot water or a broken hard limit is never bought with money."
Before the handoff run tests/mutation_table.py on your head merged with its base: every production site you add or edit is pinned or triaged there, with fast checks written in your group's own test script (pattern: tests/features_cycle.py on refs/heads/handoff-wip/r12-batch-c-work, commit 38f1c4ed). The body gives the unpinned count before and after. Reason: two batches arrived with hundreds of open sites and each cost hours at the end. Before the handoff also run the freeze check of tests/entities.py ('tests/features.py keeps the freeze': each new test span stands in the script that is its home, and there are no copies of bindings of features.py or plants.py), beside tests/structure.py and tests/mutation_table.py. A batch fell on it at its last head.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.

If check scopes (prepr step 3f10) refuses D5 s2, take dev/audit/config/scopes.json's lines byte-identical from 69b4891c (handoff/r12-fix-4843-scope); make no other scope edit. tests/features.py has about 30 text units left in its scope: put new checks and comments into the features_* files.


LAST STEP (binding): after your result is published and DONE is posted, run `bash $HOME/seat_comms.sh done finished`, stop every Monitor and background task, then end.


A review's evidence: exactly one file, ev/HEAD.txt, holding the full head SHA its verdict names; no other ev/ file may differ from it only by case (the bus refuses both faults). Every finding item of the verdict, notes included, carries a line 'Carry: <group>', 'Carry: #<issue>' or 'Carry: dismissed: <reason of two words or more>' ('Carry: none' is refused).

End of the job: after your return ref is pushed, cancel all monitors and background commands and end the session.

Comms topic `fix-r12-owner-circulation-planning-r3`