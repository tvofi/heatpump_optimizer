CLOUD FIXER seat for PR #4333 of tvofi/heatpump_optimizer, at head fd055376df5d5cb4ea95c8de8e7c69d6ea07f7de. Never send push notifications. Seat key: group=- role=fixer dimension=- model=claude-opus-5-5 seat=fixer-r11-owner-two-tank-coupling-cop-r4-1217
Fetch fd055376df5d5cb4ea95c8de8e7c69d6ea07f7de for the base you were given.
Output: push each verified step, fast-forward only, to refs/heads/handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217 before any wait on a background run, so an idle container loses nothing; never step-push to handoff/r11-owner-two-tank-coupling-cop-r4-1217, whose move updates the pull request. Hand off at your first clean `tools/pr/prepr.sh` head (the body check included), fixing what it refuses; a main that has moved since that run needs no re-merge and no second run, because the train re-proves the head on the current main. Merge origin/main and rerun prepr.sh only when `git merge-tree --write-tree origin/main HEAD` reports a conflict or the head's pull request reads `DIRTY` (fixer.md step 6: the merge drivers your clone runs resolve what GitHub's driverless merge cannot). When prepr.sh's closures step fails in this environment, rerun it with `PREPR_SKIP_CLOSURES=1` (closures-autofix covers the pull request) rather than stopping, and say so in a `## Friction` line of the body (the owner's ruling, triage s6-batch194 P616). Your stop channel: every stop (a refusal, a hook, a setup REFUSE, an environment failure, a question) first pushes `BLOCKED.md` to refs/heads/handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217, code or no code, holding the refusing command and its last lines; a question opens it with a `Question:` line. Then push the code to refs/heads/handoff/r11-owner-two-tank-coupling-cop-r4-1217, then write the PR body and run `bash tools/audit/seat/body_push.sh r11-owner-two-tank-coupling-cop-r4-1217 <body.md>`, which pushes refs/heads/handoff-body/r11-owner-two-tank-coupling-cop-r4-1217; that second push is the return signal. Once it succeeds, delete the step ref: `git push origin :refs/heads/handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217`. When body_push.sh refuses with anything but CARRY-LANDED (a carry not named in the body, a carry_audit UNROUTED, a stale body), repair the body as the refusal line names and re-run `body_push.sh`, until refs/heads/handoff-body/r11-owner-two-tank-coupling-cop-r4-1217 names your code tip. When it exits 4 (its output ends `body_push: REFUSED CARRY-LANDED`), the carry lands on the roster you may not write: push a BLOCKED.md holding that output to refs/heads/handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217 and stop; the relay folds the carries and re-runs body_push.sh. A refusal you cannot repair from the body stops the same way. Push nothing else, open no pull request and write no delivery row. A return push carries only your own result: no system-file dumps, no environment output.
Never write to any branch except your return refs and refs/heads/handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217 and refs/heads/handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217-body.

Brief (snapshotted when this payload was rendered):
Kill seat for PR #4333 (R11-OWNER-TWO-TANK-COUPLING-COP P1+P2) at head fd055376df5d5cb4ea95c8de8e7c69d6ea07f7de. CRITICAL PATH for round-11 closure.

Four measurement seats drove the 34 candidate sites against all 38 mutation drivers at adbeeb06 (refs handoff-wip/4333-meas-q1 0298616e, q2 b4989807, q3 9f9f264a, meas-4333-q4 284d5859; each RESULT.md lists its share and rows). Killed: process_plant.py:296 GUARD_OFF;services.py:1160 BOOLOP;services.py:1160 GUARD_OFF;. These mutants survived every driver that ran (some drivers did not start for budget; read each RESULT.md's note):
cmd: python3
command: python3
flow_lift.py:198 CMP_BOUND
flow_lift.py:233 CMP_BOUND
flow_lift.py:274 CLAMP_DROP
flow_lift.py:286 CMP_BOUND
flow_lift.py:427 CMP_BOUND
flow_lift.py:428 CMP_BOUND
flow_lift.py:430 CMP_BOUND
flow_lift.py:443 CMP_BOUND
note: ALIVE
process_plant.py:296 GUARD_OFF
services.py:1160 BOOLOP
services.py:1160 GUARD_OFF
thermal_model.py:2616 GUARD_OFF
thermal_model.py:2694 GUARD_OFF
thermal_model.py:2720 CLAMP_DROP
thermal_model.py:3400 BOOLOP
thermal_model.py:3658 CMP_BOUND
thermal_model.py:3660 CLAMP_DROP
valve_store.py:120 GUARD_OFF
valve_store.py:136 CMP_BOUND
valve_store.py:136 GUARD_OFF
valve_store.py:138 CLAMP_DROP
valve_store.py:38 CONST
valve_store.py:46 CMP_BOUND
valve_store.py:55 CONST
valve_store.py:70 CMP_BOUND
valve_store.py:75 BOOLOP
valve_store.py:75 GUARD_OFF
valve_store.py:77 CLAMP_DROP

Your job, per fixer.md's mutation proof:
1. For each surviving site, write the check that kills it, in the test script that owns that seam (tests/features*.py or the script whose closure already reaches the file); a test that re-implements the production formula pins nothing (tests/README.md). Prove each kill with python3 tools/audit/seat/mutant_run.py --probe on that site (rc and the KILLED line in your RESULT), and the comment-only null control surviving.
2. A site that no sound check can kill because the mutant is equivalent (same behaviour on every reachable input) is triaged, not tested: add it to the survivor triage with the reason, as tests/mutation_table.py's triage format requires. Name the argument in one line per site.
3. Run python3 tests/mutation_table.py --pin-killed --scope changed --base $(git merge-base origin/main HEAD) at your head, so the ledger pins every kill; then the scoped gate (gate-scoping.md) and tests/structure.py. Do not raise any budget beyond the three raises the body already records; if a kill needs more, stop and ask on your stop channel.
4. Push checkpoints to handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217 as you go (one per file is enough), and hand off on handoff/r11-owner-two-tank-coupling-cop-r4-1217 with handoff-body updated (## Head names the new commits; the mutation line says pinned/triaged with counts from the command). Stop channel: BLOCKED.md on handoff-wip/r11-owner-two-tank-coupling-cop-r4-1217 with a Question line.
Change no production behaviour. Work on top of fd055376 (merge origin/main in only if a conflict forces it).
