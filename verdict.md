Fix review: merge 03d37f3ab22a3f7335032cec130ba3bd633485ab
pending-ci: gate

This verdict is on the join. The members stand on their own verdicts, and the join holds exactly the heads those name:

| member | head | verdict |
|---|---|---|
| batch F3 | b747001e | `probe/pre-batch-f3-b747001e-local` |
| R12-SIMPLIFY-P01 | 8ce17525 | `probe/pre-simplify-p01-8ce17525-local` |
| R12-SIMPLIFY-P02 | a57488aa | `probe/pre-simplify-p02-a57488aa-local` |
| R12-SIMPLIFY-P07 | 01919f1c | `probe/pre-simplify-p07-01919f1c-local` |
| R12-CLASS-CLOSE-PRODUCT part 3 | 1e6d9668 | `probe/pre-class-close-product-p3-1e6d9668-local` |
| R12-SIMPLIFY-P15 | 98ce470e | `probe/pre-simplify-p15-98ce470e-local` |
| R12-SIMPLIFY-P06 | 3b9ffbc5 | `probe/pre-simplify-p06-3b9ffbc5-local` |

## The seven merges, each made again

Five equal the automatic merge. Two hold a hand resolution, and nothing else in them differs from the automatic one (`ev/`).

1. `coordinator.py`, the accuracy sample. P06 moved the pairing test up and prices both sides through `interval_cost`; batch F reads the cycle's mean draw. The join keeps P06's form and hands the mean draw to the power and to the cost. `interval_cost` gives nothing for no draw or no price, as batch F's two lines did, and prices at the same draw. The mean is read only for a paired interval, as before. Confirmed by a mutant of mine: with the cost alone taken from the meter's last reading, two checks of tests/features_inputs.py fail.
2. tests/features_inputs.py: both appended sections are kept.

## The structure rows

`class_excess_loc` 15415, `max_class_loc` 6633 and `module_excess_loc` 19747 are what tests/structure.py measures here, with no slack. All three are under main (15597, 6818, 20070) and under batch F3. No budget is raised.

## Run on this head

tests/features_cycle.py 91 checks, tests/features_inputs.py 370, tests/structure.py: all pass. tests/features.py has 105940 lines, its frozen count. No conflict marker is left, no name the simplifications removed is still used, and the head merges with main without a conflict.

## Findings

None on the join.

## Still owed before the merge

- What batch F3 owes, now at this head or a tree with the same files: tests/arch_score.py, tests/entities.py, the closures check and the `replay` comparison.
  Carry: dismissed: a condition of the merge, not of the code
- The rest of the gate at this head. features_model, features_plan, features_surface, features_actuation, debug_collect and guard_pins hold lines of several members and were not run on the join by me.
  Carry: dismissed: a condition of the merge, not of the code
- A body for this head. None was published when this was written, so none was read.
  Carry: dismissed: paperwork, asked of the batch owner
