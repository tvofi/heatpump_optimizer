Fix review: merge f57c260316474246dc3d79bd803565bd04a9ed3b

bus-nonce: 88cf46b7ddab9670fae7d00d9562cffc
pending-ci: gate

Carried from 8fefed0c, signed on `probe/rev-4907-56db421e`. This head adds two merges: #4843 at 197f4dc9, which this pull request is stacked on, and main b669484a. `review_carry.py` prints FRESH-REVIEW, because #4843's commits are not on main yet. So the comparison was made by hand, with #4843 and main as the base.

- Neither merge has a line resolved by hand: both show only the ledger driver's output against git's automatic merge.
- 80 of 83 files carry exactly the changed lines read at 8fefed0c (`ev/own_diff.txt`). The other three are:
  - `dev/audit/config/scopes.json`: #4843 already makes the same move of `tools/release` to seat s10, so nothing is left of it here. The largest D5 seat holds 4466 units of 4500.
  - `tests/structure_budgets.json`: all four changed entries are below main and below #4843.
  - `tests/closures_recorded/tests/features_model.py.json`: a recorded time.
- `tests/features_cycle.py` passes 10 of 10 at this head, including the order in the failing cycle's `finally` (`ev/features_cycle.txt`).
- #4843's own change was reviewed separately, on `probe/pre-4843-197f4dc9-local`, and is not judged again here.

## Not run

- `tests/structure.py` was started and stopped by its time limit, so it gives no result.
- `tests/class_ratchet.py`, `tests/features_actuation.py`, `tests/features.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/entities.py`, `tests/stress.py`, the mutation proofs, the golden drift run and the architecture score. pending-ci

## Findings

- Note: merge-order: this head contains #4843 at 197f4dc9 and merges after it. Carry: #4843
- Note: merge-order: #4855 merges after this one. Carry: #4855
- Note: merge-order: the branch `handoff/r12-seam-test-barriers-r2` plants its checks on lines of `_actuate_plan` and `_async_step_tail` that this change rewrites; whichever lands second re-anchors them. Carry: R12-SEAM-test-barriers
