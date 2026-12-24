Fix review: merge fd3556a477816300831f6a6586744734e775b91b

pending-ci: gate

A delta from 258951c6edf5, which has a merge verdict (`probe/pre-4880-258951c6-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4859, #4843 and #4845.** This head holds all three, at c8e0dd05b9a1, 197f4dc99ba6 and 453644b5877d, each on its own verdict.

## The delta

- c70ca3d1a86c, the live head, is the reviewed commit with main d46b45d398 merged. Its tree is exactly the one git gives.
- fd3556a477 merges #4845's stacked head. The committed tree differs from git's own merge in one place, `tests/features_actuation.py`: both sides had added sections at the same spot. The resolution keeps both whole, this pull request's first. No top-level name is set by both.

This pull request's own patch, measured against the layer below it, is the same as at c70ca3d1a86c in 33 files. The 34th is `tests/features_actuation.py`, for the changed surroundings above. The budget file is measured instead.

## Checked for a clash git cannot see

- No name either side removed is still used from where it was removed. Every module of the integration imports, and none refers to an undefined name.
- `_apply_unsolved_payload`, whose arguments this change alters, has one caller, in the new form.
- It merges without a conflict with #4858 (7830b821b8), #4885 (6c85489f0f) and #4878 (db35ec771a). It conflicts with #4907 (8fefed0c03) in `climate.py` and `sensor.py`, and with #4809 (b78926586b) there and in `tests/features_inputs.py`: whichever lands second needs a new head.

## Measured at this head

- All 21 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value, and none is above main's.
- `tools/audit/check_scopes.py`'s check on dimension D5 passes: seat s2 holds 4409 units, cap 4500.

Not run at this head: `tests/structure.py`'s self-checks, `tests/features_actuation.py`, `tests/features_model.py`, `tests/entities.py`, `tests/features.py`, `tests/doc_claims.py`, `tests/stress.py`, `tests/class_ratchet.py` (eight of its counts were started and had not finished), the closure derivation, the mutants and the gate. This is the first tree with all four changes together, so results at older heads do not cover it.

## Notes

- Note: the notes of the earlier verdict stand unchanged. Carry: dismissed: already carried by the verdict on 258951c6edf5
