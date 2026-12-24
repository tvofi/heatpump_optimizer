Fix review: merge c8e0dd05b9a12eacacb8aad1ebead141e3328554

bus-nonce: 6ed13fe12cfbac9773a46b22bdfec2d9

pending-ci: gate

A delta from 1959104b715e, which I gave merge (`probe/rev-4859-1682ae5d`). That verdict stands for the change itself; this one covers what came after. Nothing blocks on code, tests or harness.

## From the reviewed commit to this head

- a07920d6acc7 changes one check in `tests/features_model.py`. No production line.
- a80c29303fba merges main 7e94959af0a1. `git merge-tree` gives the committed tree exactly, so there is no hand resolution.
- d1257c3de2c0 merges main c9c5b96f4fc1 (#4876), again exactly `git merge-tree`'s result.
- c8e0dd05b9a1 changes only `dev/audit/config/scopes.json`: D5 seat s10 takes `tools/release/**` from s2. Measured with `tools/audit/check_scopes.py`'s own check on D5: s2 holds 4358 units at this head, cap 4500, and every D5 file is owned once. The cap is unchanged.
- The pull request's own patch over main was compared file by file: apart from `scopes.json`, only `tests/features_model.py` differs from the reviewed patch.

## The changed check

The old check demanded a step with both space heating and hot water from a plan solved at derate 0. Whether such a step exists is the solver's choice. In my run the plan has none, and the old check fails on healthy code. The new check asks the flux at a space plan 1 kW higher instead: at derate 0 it must be the same, at derate 0.3 it must differ. At derate 0.3 a plan without a two-leg step still fails.

I ran the check's own lines with one planted fault each (`ev/lx_check.py`), as (plan, plan + 1 kW, no space):

| check | code | zones, derate | result | wanted |
|---|---|---|---|---|
| new | as it is | one, 0 | same, same, same | same, same, same |
| new | reads the level at derate 0 | one, 0 | same, differs, differs | red |
| new | as it is | one, 0.3 | same, differs, differs | same, differs, differs |
| new | flux at the hot water's own draw | one, 0.3 | differs, differs, same | red |
| new | as it is | two, 0 | same, same, same | same, same, same |
| old | as it is | one, 0 | no two-leg step: fails | the fault repaired |
| new | reads the level at derate 0 | two, 0 | same, differs, differs | red |
| new | as it is | two, 0.3 | same, differs, differs | same, differs, differs |
| new | flux at the hot water's own draw | two, 0.3 | differs, differs, same | red |

These runs were at a80c29303fba. Neither the test nor any file under `custom_components/` changed after it.

## What main brought in, checked for a clash git cannot see

- Every line either side added to `tests/entities.py`, `tests/features.py`, `tests/features_model.py` and `coordinator.py` is in the merged files.
- #4876 adds the class `N-untracked-task`. Its enumerator finds 9 seams at this head, the recorded 9.
- Main's side removed no name. The names this pull request removed have no use left.
- `tests/structure_budgets.json`: measured at a80c29303fba, with the same production files as this head, `max_class_loc` 7380, `module_excess_loc` 21371 and `class_excess_loc` 16227, each equal to the recorded value. No budget is above main's.

Not run by me at this head: `tests/features_model.py` as a whole, `tests/structure.py`, `tests/entities.py`, `tests/features.py`, `tests/stress.py`, `tests/class_ratchet.py` as a whole, the other dimensions of `check_scopes.py`, the closure derivation, the mutants and the gate.

## Notes

- Note: the fixer reports one more red of `tests/features_model.py` on macOS only, the known-defect row "flat-price 1z valved (carnot=True)", with main 7e94959af0a1 giving the same. I did not check it; the Linux gate at this head decides. Carry: dismissed: main's own on that platform, by the fixer's report
- Note: the earlier verdicts' notes and their carries stand unchanged. Carry: dismissed: already carried by the verdict on 1959104b715e
