Fix review: merge 7ed69ac4560c43b224eb30004fe4e8be448f05da

pending-ci: gate

A delta from fc4124b0e7dc37838b9ccd157b661994821e228b, which another reviewer gave merge (`probe/pre-test-barriers-r3-fc4124b0`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4908 at 1a9285d3d9af**, which this head holds, and with it #4845 at 0437a8e4b41f and main 29be5a78490e, each on its own verdict.

## The delta: one merge

- 7ed69ac456 merges 1a9285d3d9af. `git show --remerge-diff` shows no hand resolution; the merge driver joined `tests/closures.json` and `tests/structure_budgets.json`.
- The group's own patch, against the layer below it before (b1ba6677b1 with main 0ad00ad3c490) and after (1a9285d3d9af), has the same patch id in all 11 files.

## The point the earlier verdict asked to re-check

Its landing-order note says the checks of #4566 anchor on production lines and must be read again if the layer below is rebuilt. 25 files of the integration differ between the two heads, `coordinator.py` among them. So I ran the group's own checks of `tests/entities.py` at this head, each with only what it depends on:

- P2, the fenced cycle step: the owner check and its planted controls pass. Every line the plants replace is there once.
- The entry-covering-now lookups and the unlatched warnings: the package matches both reasoned lists, with their counts.
- The confounded-learner registry: 319 seams, each dispositioned; its three control checks pass, the settle filter's among them.
- The cited-program arm passes.

## Measured at this head

- All 21 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value.
- `N-finally-return`, the one class whose enumerator changes: 0, as recorded; its `--js` plants are all 14 found.
- `check_scopes.py --repo .`: rc 0. D5's fullest seat is s7 at 4461 units, cap 4500.
- `tests/features.py` has 105977 lines, its frozen cap.
- It merges with main 29be5a78490e without a conflict.

Not run by me: `tests/entities.py` as a whole, `tests/features_cycle.py`, `tests/finite_boundary.py` (stopped at a time limit; it holds the rule that `store.py` alone names `Store`, and that file changed below), `tests/class_ratchet.py` as a whole, the closure derivation, the mutants and the gate.

## Notes

- Note: the earlier verdict's other notes stand unchanged. Carry: dismissed: already carried by the verdict on fc4124b0e7dc
