Fix review: merge 69b4891c5a569e4a2a6a4a7856c1bfb83877217b

pending-ci: gate

A delta from c0d43e053a74, which I gave merge (`probe/rev-4843-a721d0bb`). That verdict stands for the change itself; this one covers what came after. Nothing blocks on code, tests or harness.

## From the reviewed commit to this head

- c20371f81347 merges main 7e94959af0a1. `git merge-tree` gives the committed tree exactly, so there is no hand resolution. The pull request's own patch over main, 76 files, is unchanged byte for byte.
- 69b4891c5a56 changes only `dev/audit/config/scopes.json`: D5 seat s10 takes `tools/release/**` from s2.

## The scope change

The merge put seat s2 over its cap. Measured with `tools/audit/check_scopes.py`'s own check on dimension D5, at both commits:

| commit | s2 | s10 | cap | result |
|---|---|---|---|---|
| c20371f81347 | 4518 units | 3827 | 4500 | FAIL, s2 over the cap |
| 69b4891c5a56 | 4346 units | 3999 | 4500 | ok |

At this head every D5 file is still owned once, 1137 in all. The cap itself is unchanged.

## What main brought in, checked for a clash git cannot see

- Every line either side added to `tests/entities.py`, `tests/features.py`, `tests/features_model.py` and `coordinator.py` is in the merged files.
- Main's side removed no name. The one name this pull request removed, `_room_source_store`, has no use left.
- `tests/structure_budgets.json`: measured at this head, `max_class_loc` 7345, `module_excess_loc` 21446 and `class_excess_loc` 16288, each equal to the recorded value. No budget is above main's.

Not run by me at this head: `tests/structure.py` as a whole (it ran out of time here), `check_scopes.py` for the other dimensions and its self-test, `tests/entities.py`, `tests/class_ratchet.py`, `tests/harness_headers.py`, the feature suites, the closure derivation and the gate.

## Notes

- Note: the earlier verdicts' notes and their carries stand unchanged. Carry: dismissed: already carried by the verdict on c0d43e053a74
