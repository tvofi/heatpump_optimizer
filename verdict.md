Fix review: merge 453644b5877d8b34569f7858cebd20cc4143513a

pending-ci: gate

A delta from 81a35b0c1a15, which I gave merge (`probe/pre-4845-81a35b0c-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4859 and #4843.** This head holds both, at c8e0dd05b9a1 and 197f4dc99ba6, each on its own verdict.

## The delta: two merges, no other commit

- ea5e4c371f merges #4843's head. The committed tree differs from git's own merge in one place, `tests/features_model.py`: both sides had added sections at the same spot. The resolution keeps both whole, this pull request's first, and adds only the closing bracket the two shared. No top-level name is set by both.
- 453644b587 merges main 9737753e8f. Its tree is exactly the one git gives.

This pull request's own patch, measured against the layer below it, is the same as at 81a35b0c1a15 in 91 files. The 92nd is `tests/features_model.py`, for the bracket above. The budget file is measured instead.

## Checked for a clash git cannot see

- The only production module both layers change is `coordinator.py`. The new callers of the tank capacity read `dhw_store.capacity_kwh_per_c`, which the plant changes below still provide. `_ceiling_frozen` and `at_running_floor`, whose arguments this change extends, have no caller with the old form.
- No name either side removed is still used from where it was removed. Every module of the integration imports, and none refers to an undefined name; I checked those two at #4880's stacked head fd3556a477, whose tree holds this one.
- It merges without a conflict with #4907 (8fefed0c03), #4858 (7830b821b8), #4885 (6c85489f0f) and #4878 (db35ec771a). With #4809 (b78926586b) it conflicts in `tests/features_inputs.py`: the second of the two needs a new head.

## Measured

- All 21 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value, and none is above main's.
- `tools/audit/check_scopes.py`'s check on dimension D5 passes at #4880's stacked head fd3556a477, whose tree holds this one, with the same `scopes.json`: seat s2 holds 4409 units, cap 4500. At this head itself it had not finished.

Not run at this head: `tests/structure.py`'s self-checks, `tests/features_model.py`, `tests/features_inputs.py`, `tests/features_dhw.py`, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, `tests/class_ratchet.py`, the closure derivation, the mutants and the gate. Whether the learner changes here work together with the plant changes of #4843 and #4859 is only read, not run: the cloud test owes it.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdict on 81a35b0c1a15
