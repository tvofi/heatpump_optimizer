Fix review: merge 7915e45cc8f6c74b304f9f43d27b51b80bf3c2cf
pending-ci: gate

This verdict is on the join. The two sides stand on their own verdicts, and the head contains both reviewed heads: the outside batch at 9b78484b89633c048a765c24643ba301b476e84f (`probe/pre-batch-outside-9b78484b-local`) and the round's tools batch, #4924, at 9cd84063b9e1374a75d9b33ff33722224c736f11.

## The two merges, made again

- main fa4cebec into the outside batch equals the automatic merge.
- #4924 into that differs from the automatic merge in one line, the hand resolution: `lines` in tests/features_frozen_budgets.json is 105530. tests/features.py has 105530 lines here, and the two sides' removals from main's 106159 add up to it (415 and 214). It is under both sides, so no budget is raised.
- In the integration the tools side changes one comment line of `thermal_model.py`. All else there is the outside batch's.
- The two ledgers the merge driver wrote are right (`ev/bud.py`). tests/structure_budgets.json holds the outside batch's lower rows, and #4924 lowers none. Every set of tests/closures.json holds what both sides added and nothing either removed.

## The three commits on the outside batch since its verdict

- 39 `killed_by` rows and one triage row: each names a line that still stands in its file here. One row names tests/features.py, from which #4924 moves checks away. The 285 lines that left it are not about the floors that row is for.
- The equivalent row is right: `_direction` returns before that line for a cost of 0, so `>` and `>=` agree, for a missing number too.
- The new check on `mark_later_floor` passes, and fails with its guard off and with the guard's `or` made `and` (`ev/mlf.py`).

## Run on this head

tests/structure.py and tests/features_inputs.py (308 checks): all pass.

## Findings

None on the join.

## Still owed before the merge

- tests/stress.py on a cloud box, as at 9b78484b.
  Carry: dismissed: a condition of the merge, not of the code
- The rest of the gate at the head that merges. The ledger rows still to come on top move the head, so they need a delta reading.
  Carry: dismissed: a condition of the merge, not of the code

## Not run

tests/features_surface.py and tests/features_cycle.py on the join, tests/features.py, tests/stress.py, tests/entities.py, the closures check, the mutants behind the 39 rows, and the rest of the gate.
