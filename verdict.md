Fix review: merge 7830b821b851b1fdc1d0f02a52ff161388e2511c

pending-ci: gate

A delta from 6edaf15357f7, which another reviewer gave merge (`probe/pre-4858-6edaf153`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4878 or #4859.** Main fcaf97616798 is itself over a cap: D5 audit seat s2 holds 4505 units, cap 4500, since #4905. This pull request adds nothing to that seat, but it does not carry the repair, which those two do.

## The delta

- One merge of main 7fb57fa32cdc. `git merge-tree` finds one conflict, in `tests/seam_map.json`, where both sides added an entry at the end; both are kept. The budget file is the merge driver's. Everything else is git's.
- The pull request's own patch is unchanged in all 21 files; only the lines around the new seam-map entry differ.
- Every line either side added to `coordinator.py`, `tests/entities.py` and `tests/features.py` is there, and neither side removed a name.
- It merges with main fcaf97616798 without a conflict.

## Measured

- All 24 structure budgets, by `tests/structure.py`'s own `measure()` at this head: each equals its recorded value, the three new counters among them. No value shared with main rises.
- `tools/audit/check_scopes.py`'s own check on D5: at this head s2 holds 4499 units, which passes. Merged with main fcaf97616798 it holds 4505, the same as main alone.

Not run at this head: `tests/structure.py`'s self-checks, `tests/entities.py`, `tests/features.py`, `field_coverage.mjs`, `tests/class_ratchet.py`, the other dimensions of `check_scopes.py`, the mutants and the gate.

## Notes

- Note: the earlier verdict's items and their carries stand unchanged. Carry: dismissed: already carried by the verdict on 6edaf15357f7
