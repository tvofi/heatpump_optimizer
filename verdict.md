Fix review: merge b4f2483208e70209e6564016ebae99207e4493c4

pending-ci: gate

Delta review of 885689e7..b4f24832. The verdict at 885689e7 (`probe/pre-4855-885689e7-local`) blocked on one point and found the rest of the merge of main 7fb57fa3 sound; that rest is unchanged here.

- The block is repaired. One commit renames the callback parameter of `whatif.steady_pair` from `build` to `make_job`, in its signature, its docstring and its two calls. Nothing else changes, and the two callers, in `coordinator.py` and `tests/features_plan.py`, pass it by position.
- I made this same rename on a copy of 885689e7: `n_stale_step_actuation.py` then reads 26 seams, its record, against 27 before (`ev/seams-head.txt` is the list before the rename).
- It merges with main 9f4fa043 without a conflict. It conflicts with the #4854 rebuild (96442c21) in `tests/features_cycle.py`, so whichever merges second needs a new head.

## Not run

- `tests/features_inputs.py`, `tests/features_plan.py`, `tests/structure.py`, `tests/class_ratchet.py` as a whole, and the other suites at this head. pending-ci: gate
