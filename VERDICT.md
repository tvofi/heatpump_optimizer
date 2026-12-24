Fix review: merge 197f4dc99ba65d067d8679bf2585fd6625947284

bus-nonce: 1d62834db3c83467338382a51d383195

pending-ci: gate

A delta from 69b4891c5a56, which I gave merge (`probe/pre-4843-69b4891c-local`). That verdict stands for the change itself. **Merge #4859 first**: this head contains it at c8e0dd05b9a1. Nothing blocks on code, tests or harness.

## The delta

- One merge of c8e0dd05b9a1 (#4859, reviewed at `probe/pre-4859-c8e0dd05-local`) into 69b4891c5a56. `git merge-tree` finds one conflict, two import lines in `sysid.py`, and the committed tree is its result everywhere else.
- That conflict is resolved by hand: `Mapping` (this pull request) and `field` (#4859) are both imported, and both are used. The touched modules import.
- Taken against #4859, the pull request's own patch is the reviewed one. `button.py` and `sysid.py` have the same added and removed lines with other lines around them, and `scopes.json` drops out because #4859 carries the same change.

## Checked for a clash git cannot see

- `sysid.py`: #4859 adds the field `pump` to the house model an experiment is sized on. This pull request changes only how an experiment is armed, restored and seeded; it builds no house model, so none is left without the field.
- `button.py`: #4859 removes the base class's constructor and this pull request changes one call in a press. They do not meet.
- Every line either side added to `coordinator.py`, `sysid.py`, `button.py`, `tests/entities.py`, `tests/features.py`, `tests/features_model.py` and `tests/features_actuation.py` is in the merged files, and no name either side removed is still used. Every value of `tests/seam_map.json` is what a three-way merge gives.
- `tests/structure_budgets.json`: measured at this head, `max_class_loc` 7344, `module_excess_loc` 21365 and `class_excess_loc` 16209, each equal to the recorded value and below #4859's.
- `tools/audit/check_scopes.py`'s own check on dimension D5 passes: seat s2 holds 4375 units, cap 4500.

Not run by me at this head: `tests/structure.py` as a whole, `tests/entities.py`, `tests/class_ratchet.py`, the feature suites, the other dimensions of `check_scopes.py`, the closure derivation and the gate.

## Notes

- Note: the earlier verdicts' notes and their carries stand unchanged. Carry: dismissed: already carried by the verdict on 69b4891c5a56
