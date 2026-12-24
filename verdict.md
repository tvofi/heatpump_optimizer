Fix review: merge 2fdc8da7615b672bcb28dc70aeb16628173cf7af

pending-ci: gate

R12-SEAM-modes-F, second round. I read what changed since 5f4e25bbdb8c, which another reviewer blocked (`probe/pre-modes-f-5f4e25bb`); what that verdict verified stands. The body is `handoff-body/r12-fix-modes-f-r2` at 4e4b82a35ae2 and names this head. Nothing blocks on code, tests or harness.

**It cannot land as it is.** It conflicts in `tests/features_actuation.py` with main b3809bfe1ab7 and with #4909, and in that file and `tests/features_plan.py` with #4908 and #4914. No production file conflicts. A seat is merging it with the stack; I then read that resolution.

## The block is answered

My own probe, not the author's test: a real solve at a price that changes every two hours, room 18.0 C, configured floor 19, away target 16, then the value `pump_arbiter._space_target` writes. Space only and two-zone read the same, except that recovery wrote 22.0 in the two-zone house.

| state | plan now, kW | written | floor published | floor the solve holds now |
|---|---|---|---|---|
| home (null control) | 5.00 | 23.0 | configured only | 19.0 |
| away, no return; return in 30 h | 0.00 | 16.0 | 16.0 beside 19.0 | 16.0 |
| away, return in 23 h; in 12 h | 0.00 | 16.0 | 16.0 beside 19.0 | 16.0 |
| recovering, return in 6 h | 5.00, 4.40 | 23.0, 22.0 | 16.0 beside 19.0 | 16.0 |
| recovering, return in half an hour | 5.00 | 23.0 | configured only | 19.0 |
| away with no target | 0.00 | 16.0 | 16.0 beside 19.0 | 16.0 |
| away target 20.5, above the floor | 5.00 | 23.0 | configured only | 19.0 |

- **B1**: the 19.0 written at 12 h and 23 h is 16.0 again. A step with no power has a set-point of 16.0 before the setback ends and 19.0 after it.
- **B2**: the published floor is the solve's floor in every row, recovery included.
- **B3**: the wrapped call is back. `max_class_loc` keeps its record, 7344, and I count 7344 lines in the class.
- **The class**: the body's rule gives 123 lines here as it says. I read every direct reader of `min_temp` and `target_temp` in `optimizer.py` and `coordinator.py` against its disposition and found none that writes or publishes a value of the wrong time.
- **The shared-step note**: `record_solve` now asks `channel_heating_steps` with the other channel, the plan's own rule.

## New in this round

The degree price tiles moved only the configured schedule, so before the return a degree was priced as nothing. `tile_base` moves the set-back schedule by the same degree. I read it and its check; the figures in the body are the author's.

## The merge of main in this head

`git show --remerge-diff` shows one place resolved by hand, two sections in `tests/features_model.py`, both whole. No production line of this branch changed across the merge.

## Not run by me

Every test script, `tests/structure.py`, `tests/entities.py`, `tests/class_ratchet.py`, the closures, the mutants, the architecture score and the gate. The author reports the scoped scripts green at this head, `tests/stress.py` before the merge of main.
