Fix review: merge d7d852bfa7124cd1335f5a7813936e3e722dc382

pending-ci: gate

A delta from ab09cd6f9132, which another reviewer gave merge (`probe/pre-4879-ab09cd6f-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4880.** This head holds #4880 at 1a24eebb8e2a, and with it #4843, #4845 and #4907.

## The delta: one merge

d7d852bfa7 merges #4880's head. Its tree is exactly the one git and the repository's ledger driver give, so nothing was resolved by hand.

This pull request's own patch, measured against the layer below it, is the same in 60 files. In `coordinator.py` the changed lines are the same and only their surroundings moved. Two recorded run times are gone, because the driver kept the other side's.

Its new constant `SOLVING_MODES` replaces the pair of modes in `coordinator.py` at every place, including the one #4907 touches. Other modules still spell the pair out, as on main.

## Measured

- All 21 structure budgets at this head, by `tests/structure.py`'s own `measure()`: each equals its recorded value, and none is above main's.
- `tools/audit/check_scopes.py`'s check on dimension D5 passes: seat s2 holds 4487 units, cap 4500.
- Every class enumerator, at regret-installs' stacked head bdd0df732e, whose tree holds this one: none that this head brings is above its recorded count. P1 reads 75 of 75. `N-silent-zero` reads 51 of 52 and `N-restore-race` 16 of 17, which passes and asks only for a re-record. `P2` reads 33 of 33. P7 reads 31 of 31 at this head; the two sites above it at bdd0df732e are the top layer's own.

Not run at this head: `tests/structure.py`'s self-checks, `tests/entities.py`, the feature suites, `tests/validate.py`, `tests/stress.py`, `tests/class_ratchet.py`'s own controls, the closure derivation, the mutants and the gate. The cloud test owes them.

## Notes

- Note: the notes of the earlier verdict stand unchanged, its main-merge note apart, which this head answers. Carry: dismissed: already carried by the verdict on ab09cd6f9132
