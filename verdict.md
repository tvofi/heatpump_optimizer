Fix review: merge a105b98f710ae1b668334268a5dfdd42686d2e19

pending-ci: gate

A delta from 7830b821b851b1fdc1d0f02a52ff161388e2511c, which I gave merge (`probe/pre-4858-7830b821-local`). That verdict stands for the change itself. Nothing blocks on code, tests or harness.

**Merge after #4909 and #4908.** This head holds c93e03691396 (#4909, with #4845, #4880, #4879 and main 29be5a78490e) and #4908 at 1a9285d3d9af, each on its own verdict.

## The delta: two merges and two commits

- e8c1e84abc merges c93e03691396, and a105b98f71 merges 1a9285d3d9af. `git show --remerge-diff` shows no hand resolution in either; the merge driver joined `tests/structure_budgets.json` and `tests/closures.json`.
- a4eb3fe5ac changes the clone counter in `tests/structure.py`, read as code below.
- 65379a9f5d records `inherited_excess_loc` 889 to 882, down, as measured.

This pull request's own patch against the layer below it is the same in every file but three. In `entity.py` only the surroundings moved. `tests/structure.py` gains a4eb3fe5ac and nothing else. The budget file is measured instead.

## The clone counter

The digest reads `x: T = v` as `x = v`, but the 30-node floor still counted the nodes of `T`. The new `_statement_nodes` leaves the annotation out. That is right: a window is now weighed as it is compared.

| | new rule | old size put back |
|---|---|---|
| nodes of `x = f(1)` and `x: dict[str, int] = f(1)` | 7, 7 | 7, 17 |
| an empty start inside an `if`, plain and annotated | 8, 8 | 8, 14 |
| the new arm's two programs, plain and annotated | 0, 0 groups | 0, 1 |
| clone groups in the package at this head | 2 | 4 |

The two groups that go are `issued_forecasts.py` with `price_model.py` and with `settings_index.py`, the pairs the commit names: annotated empty starts, not copies. So the new arm is red on the old rule, and the count is not lowered by hiding a real copy.

## Measured at this head

All 24 structure budgets, by `tests/structure.py`'s own `measure()`: each equals its recorded value.

Not run by me: `tests/structure.py`'s self-checks as a whole, `tests/class_ratchet.py`, `check_scopes.py`, the field census, `tests/entities.py`, the feature suites, the closure derivation, the mutants and the gate. The author reports the first three green at this head.

## Notes

- Note: the earlier verdict's items and their carries stand unchanged. Carry: dismissed: already carried by the verdict on 7830b821b851
