# BLOCKED: R11-CARRY-MERGE-TRAIN part 1 (seat fixer-r11-carry-merge-train)

Question: The machinery ratchet's target refuses this non-production pull request, and the answer is not mine to give. Does the owner grant a raise or an exemption of `machinery_target_budgets.json` for it, or is part 1 held until production merges bring `nonproduction_merges` under the target?

The refusal. `python3 -I tools/audit/machinery_ratchet.py --check --base origin/main --head HEAD` at code head 53973dc6c5a6cd293496a273a15f61580fac163d prints `FAIL target nonproduction_merges 454 <= 430 + band 5 (295 merge(s) past anchor b3831ff64eca, 48 down per 290)` and exits 1. This is the step `governance / policy-docs` runs (`--check-event`), and `policy-docs` is in the set `merge_train.py owed-reds` prints. `prepr.sh` refuses at its `machinery ratchet` step.

Inherited, not caused by this diff. The same command run with origin/main 95e30c6d40 checked out as both base and head prints the same `FAIL target nonproduction_merges 454 <= 430 + band 5`. ratchet-budgets.md (\"A target, not a record\") refuses every non-production pull request past the target. This branch changes only tools/, dev/audit/harnesses/ and tests/closures.json.

What I could not do. Production work is outside this group's scope. An exemption needs a measured improvement above 20 % in CI time, programme completion time, right-first-time or token usage. Carry 3's measure (10 of 180 serial entries become batchable, v10.0.0..95e30c6d40) does not reach that. A raise is the owner's (CLAUDE.md rule 2).

State of the code at 53973dc6c5a6cd293496a273a15f61580fac163d (also the previous commit on this ref). Carries 0-4 are built or dispositioned:
- Part A: the structure-budget batch arm (carry 3).
- Part B: the tick's RED label (carry 1 (i)).
- Part C: refresh skips a green gate that covers its event (carry 2; 4 covering re-runs counted in the window).
- Part D: the bench's forced-serial null arm (carry 0).
- Carry 4: recorded as pending owner confirmation.
Self-tests pass at this head: merge_train 859/0, orchestrator_tick 398/0, gate 142/0, merge_throughput. Every mutant listed in the body draft fails at least one check.

prepr.sh's other refusal, the inline-walk depth seam in dev/audit/harnesses/budget_share.py, is fixed at this head. Its run (PREPR_SKIP_CLOSURES=1) was stopped at the background limit after its `merged structure` step, so the steps after that are unread. The code is not pushed to handoff/r11-carry-merge-train, and no body is pushed.
