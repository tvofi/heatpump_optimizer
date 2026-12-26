Fix review: merge 2dffeb3f1e5022e6c2fa3585d9fccf45140bed30
pending-ci: gate

The join of batch F (662463de) with the round's tools batch, #4924 at 9cd84063 (merge: `probe/pre-4924-9cd84063-local`). One merge commit. Batch F was last reviewed at 65b93716 (merge on three conditions: `probe/pre-batch-f-65b93716-local`); what it gained since is read below. This verdict is on the joins.

## The join keeps both

- Every tracked file was compared by content with both sides and their merge base. A file one side changed is that side's, without exception. 14 files hold both sides' lines.
- In those files the join adds to batch F exactly the lines the tools batch changes, and removes the same ones, except in the conflicts below.
- The closure table is the union of both, less what either removed: no entry is lost or added.
- `tests/structure_budgets.json`: the five size rows I compared are batch F's, none above main's.
- No line of the integration is in conflict; the tools batch changes one line of it, in thermal_model.py.

## The three hand resolutions

1. `_P2_CYCLE` in tests/entities.py. Batch F moved the solve into its pipeline, so its list names `_solve_tail` in place of `async_run_optimization`; the tools batch adds `_actuate_plan` and `_async_step_tail`. The join names all five, and all five exist in coordinator.py. `async_run_optimization` is now one call into the pipeline. The checks this list feeds plant exact lines into coordinator.py, which batch F rewrote, so I ran that section alone on the join (`ev/p2slice.py`): 51 checks, all pass, among them each planted unfenced step.
2. tests/features_cycle.py: both new sections are kept, with their own import names. The whole script passes: 91 checks.
3. `tests/features_frozen_budgets.json`: 105940, the exact line count of tests/features.py here, below either side's cap.

`closure.affected` still reads "skip" for the two calls #4924 was repaired for.

## Batch F since 65b93716

- c19f3a29 points the hold records at the function that now holds the solve-failure latch.
- The merges with main fa4cebec and with the score tool 40ec1fc4 (merge: `probe/pre-archscore-c15-memo-40ec1fc4-local`) were automatic; no line was resolved by hand.

## Still owed before the merge

- tests/entities.py, tests/arch_score.py and the closures check green at this head or on a tree with the same files, and the `replay` comparison: the conditions of the earlier verdicts. The box on 662463de had not finished when this was written, and it does not cover the files this join changes.
  Carry: dismissed: a condition of the merge, not of the code

## Not run

tests/entities.py beyond the one section, tests/features.py, tests/features_inputs.py, tests/features_surface.py, tests/finite_boundary.py, tests/rolling.py and the rest of the gate. The body was not read for this head.
