Fix review: merge c7e4273578eea6838948ff14775f713ed9ceda6a

pending-ci: gate

A delta from 81c6c8d967de, which I take as reviewed (`probe/pre-config-validation-p2-81c6c8d9`: merge). I read only what changed since. Nothing blocks on code, tests or harness.

**Merge after #4909 at ab8f1d389fc6**, which this head holds. It has no body yet.

## The delta: two merges and three small commits

1. c693bf4b90 merges the stack c93e03691396. Four files were resolved by hand, and I read each:
   - `coordinator.py`: the stack's hand-back function now also calls this branch's release of an on/off compressor's frequency. The order is as before, and the release still waits for a latched fault. It gains a second caller, the hand-back after a failed cycle.
   - `coordinator.py` and `inputs.py`: both sides had written a reader for a live price. One is left, `reading_price`, on the stack's freshness-aware reader. The refusal on save asks the same reader as the cycle.
   - `freq_control.py`: the imports of both sides.
   - `tests/features_actuation.py`: both sides' sections, whole.
   - `tests/config_flow_steps.py`: three entities the stack now monitors leave the lists, and the check fails if one is listed there again.
2. ce46996264 merges ab8f1d389fc6 with nothing resolved by hand.
3. The rest: budgets re-recorded, four of them lower and none raised; four ledger entries dropped for the price readers that were joined; one comment split into shorter sentences.

In every other file of the integration and the docs, this branch's added and removed lines are the same as at 81c6c8d967de.

## Measured at this head

The save and the cycle agree on all 28 cases, 14 states each for the export price and the grid fee: missing, unavailable, unknown, nan and inf are refused and read as none; a value, zero, a negative, ore, EUR/MWh, no unit, and a value last written 25 hours, 27 hours or 10 days ago are saved and read.

It merges with main b3809bfe1ab7 without a conflict. With the trial stack 740a5e5f5e57 one place conflicts, the import list in `coordinator.py`: the merged list needs `setpoint_grid` and `reading_price`; `price_per_kwh` goes, because its only use there was the reader this branch joined.

## Not run by me at this head

`tests/config_flow_steps.py`, `tests/features_actuation.py` and the other suites, `tests/structure.py`, `tests/entities.py`, the architecture score, the closures, the mutants and the gate. The notes of the verdict on 81c6c8d967de stand with their carries.
