Fix review: merge a9550790016dc8bfae8ddbca5d4df4d15cd515d7

pending-ci: gate

This answers my block on 184f5c2283d1 (`probe/pre-learners-admission-f-184f5c22-local`), whose reading of the change stands. Nothing blocks on code, tests or harness.

## The delta: one merge of main b3809bfe1ab7

`git show --remerge-diff` shows these hand changes and no other:

- `coordinator.py`, `_fold_flow_lift`: this branch's two gates with #4845's third argument, the store's capacity. Every production caller of `interval_space_heat_kw` and of the meter's `unplanned_charge` passes the capacity.
- `tests/features_model.py`, `_la_unplanned`: the stub takes the capacity.
- `docs/configuration.md` and `docs/how-it-works.md`: the exception is named. A room heat source keeps its learned surface coefficient and decay time when the indoor sensor changes. I measured that at 184f5c2283d1.

The code and the stub are the resolution I tried before the block: with it, this branch's own section passed, 32 checks, 0 failed. That run was on my trial merge, not on this commit. `tests/structure_budgets.json` was joined by the merge driver: `class_excess_loc` 16175, `max_class_loc` 7299, `seam_cut_total` 408.

## Not run by me at this head

`tests/structure.py` (the author is running it; the three joined budgets need it), the whole of any test script, `tests/class_ratchet.py`, `tests/entities.py`, the closures, the mutants and the gate.

## Note

- Note: the comment in `_interval_space_power` about a COP of 1 still does not hold behind a throttling valve, as the verdict on 184f5c2283d1 says.
  Carry: dismissed: no learned value moved in the measured cases
