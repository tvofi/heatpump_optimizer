Fix review: merge a310eb6b9237bfab7ce911ee8d650629a278d17a

pending-ci: gate

A delta from b78926586bb6afa28a597de5492095993d20be1a, which I gave merge (`probe/pre-4809-b7892658-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4858 at a105b98f710a**, which this head holds, and with it #4909, #4908, #4845, #4880, #4879 and main 29be5a78490e, each on its own verdict.

## The delta: two merges, no other commit

- 7ab0ecbfde merges #4858. Two places are resolved by hand, and both are right:
  - `price_model.py`, `prices_from_tibber_payload`: #4858's comprehension reads the rows, then this pull request's `_keep_plausible_rows` filters them, with the same currency bound, owner and latch key. The two tests on a row, a finite total and a readable start, are the same as in the old loop. An empty result still ends as `NO_PRICES`.
  - `tests/features_surface.py`: both sides added a section at the same place, and both are whole.
- a310eb6b92 merges #4858's new head. Nothing is resolved by hand.

This pull request's own patch, against the layer below it before and after, has the same added and removed lines in every file of the integration; in `coordinator.py` and `price_model.py` only the surroundings moved. In `tests/features_cycle.py` no line of either side is lost. In `tests/features_surface.py` the only lines gone are the 24 this pull request itself replaces, by the same edits as before. The budget file is measured instead.

## Measured at this head

- All 24 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value.
- It merges with main 29be5a78490e without a conflict.

Not run by me: `tests/features_surface.py` (the author reports 910 of 910 at 7ab0ecbfde), `tests/structure.py`'s self-checks, `tests/class_ratchet.py`, `check_scopes.py`, `tests/entities.py`, the other feature suites, the closure derivation, the mutants and the gate.

## Notes

- Note: the earlier verdict's items and their carries stand unchanged. Carry: dismissed: already carried by the verdict on b78926586bb6
