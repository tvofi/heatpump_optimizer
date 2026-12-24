Fix review: merge 0c5a4ee27ab647b8ab31831a256f8254026ff918

pending-ci: gate

A delta from c7e4273578ee, which I gave merge (`probe/pre-config-validation-p3-c7e42735-local`); that verdict stands for the change itself. The body is `handoff-body/r12-fix-config-validation-p4`. Nothing blocks on code, tests or harness.

**Merge after #4908 at da253ec1f38a, #4914 at 3fc2b8a5ddc7 and #4909 at 30cde02f13c3**, which this head holds.

## The delta: two merges and one record

- 5b81180eaf merges #4914. One place is resolved by hand, the import list in `coordinator.py`: `reading_price` and `setpoint_grid` stay and `price_per_kwh` goes. The merged file uses the first two and not the third.
- 9fb120de74 merges #4909's comment fix. Nothing is resolved by hand.
- 0c5a4ee27ab6 changes only `recorded_at` in `tests/structure_budgets.json`.

This branch's own patch against the new layer has the same added and removed lines in every file, but for the budget rows and the comment in `tests/features_plan.py`, which is now #4909's. Against #4914 four budget rows go down and none goes up. The head merges with main b3809bfe1ab7 without a conflict.

## Readings of the author at this head, not mine

`tests/config_flow_steps.py` 1169 of 1169 and `tests/features_actuation.py` 281 of 281; `tests/structure.py` with no budget raised.

## Not run by me at this head

Every test script, `tests/entities.py`, `tests/class_ratchet.py`, the architecture score, the closures, the mutants and the gate.

## For the landing order

It conflicts with R12-SEAM-learners-admission-F at ab86d4493bc5 in `coordinator.py`, with #4910 and #4858 in `tests/entities.py`, and with #4809 in that file and `tests/features_frozen_budgets.json`. Whichever lands second needs a merge, and I read that as a delta.
