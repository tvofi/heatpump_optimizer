Fix review: merge 8fefed0c03cce4bf74a8ddffb99bf6a4451ea410

bus-nonce: 56db421ec5d8d83f363dbd017c1b40a1
pending-ci: gate

Carried from 96442c21 (`probe/pre-4854-96442c21-local`), the reviewed head of the #4854 rebuild, which this pull request replaces. This head adds one automatic merge of main 8627b00d (#4905 and the nightly mutation ledger) and this pull request's own delivery row.

- The pull request's own changed lines are the same as at 96442c21 in all 82 files, apart from the delivery row (`ev/own_diff.txt`). The merge had no conflict and no hand resolution, and main's new commits touch no file this change touches.
- What the verdict at 96442c21 found stands. In the `finally` of `_async_update_data` the hand-back runs first, then the disinfection follower, then the handle is cleared once, then a trailing refresh is taken (`ev/resolution.txt`). `tests/features_cycle.py` passed 10 of 10 there, and its new check fails when the clear is put above the hand-back (`ev/features_cycle_mutant.txt`).

## Not run

- `tests/structure.py`, `tests/class_ratchet.py` as a whole, `tests/features_actuation.py`, `tests/features.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/entities.py`, `tests/stress.py`, the mutation proofs, the golden drift run and the architecture score, at this head. pending-ci: gate

## Findings

- Note: merge-order: #4855 at b1ba6677 contains 96442c21 and merges after this one. Carry: #4855
- Note: merge-order: the branch `handoff/r12-seam-test-barriers-r2` plants its checks on lines of `_actuate_plan` and `_async_step_tail` that this change rewrites; whichever lands second re-anchors them. Carry: R12-SEAM-test-barriers
