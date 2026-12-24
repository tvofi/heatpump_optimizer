Fix review: merge 1a24eebb8e2a2e8d1a92e6cf4774660b466c9783

pending-ci: gate

A delta from fd3556a47781, which I gave merge (`probe/pre-4880-fd3556a4-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4843, #4845 and #4907.** This head holds all three, at 197f4dc99ba6, 453644b5877d and 8fefed0c03cc, each on its own verdict.

## The delta: two merges, no other commit

efe4a2d1e3 merges #4907. Both pull requests had changed what the entities show as the heat-curve displacement, so four files are resolved by hand. I read each:

- `published_displace` in `entity.py` now answers only where `heat_curve.commanded()` is true, and there gives the payload's value with its fallback. #4907's rule decides whether a displacement is shown, this pull request's which value. `climate.py` and `sensor.py` both read that one function.
- The output slots are named once, in `entity.py`: the three that command, and the same three with the state topic, which only reads. `sensor.py`'s own copy is gone, and its displacement sensor uses the commanding three, as in #4907.
- `tests/features_actuation.py`: 7 of the 20 rows of the displacement check expect something else, and they are the ones the rule changes: four with only the state topic, three with no output but a value in the action. All seven now show nothing. A new check counts the three rows that must show the fallback, so the first check cannot pass by showing nothing everywhere.

1a24eebb8e merges main b669484abf, which holds #4878. Its tree is exactly the one git gives.

No import is missing or left unused in the three production files, and every module of the integration imports; I checked the imports at the top of the stack.

## Measured

- All 21 structure budgets at this head, by `tests/structure.py`'s own `measure()`: each equals its recorded value, and none is above main's.
- `tools/audit/check_scopes.py`'s check on dimension D5 passes: seat s2 holds 4471 units, cap 4500.
- Every class enumerator, at the top of the stack bdd0df732e, whose tree holds this one: none that this head brings is above its recorded count. P1 reads 75 of 75. `N-silent-zero` reads 51 of 52 and `N-restore-race` 16 of 17, which passes and asks only for a re-record. `P2` reads 33 of 33. P7 reads 31 of 31 at this head; the two sites above it at bdd0df732e are the top layer's own.

Not run at this head: `tests/structure.py`'s self-checks, `tests/entities.py`, the feature suites, `tests/validate.py`, `tests/stress.py`, `tests/class_ratchet.py`'s own controls, the closure derivation, the mutants and the gate. The cloud test owes them.

## Notes

- Note: the notes of the earlier verdicts stand unchanged. Carry: dismissed: already carried by the verdict on fd3556a47781
