The numpy 2.6.0 update needs it: #5056 bumps numpy and scipy-stubs, whose stubs type seven results more loosely, and `mypy --strict` then reports six `no-any-return` and one `arg-type` in the package. This change annotates four results as `np.ndarray`, wraps two `np.where` results in `np.asarray`, and passes `np.isnan` an array instead of a list. No value changes: the annotations return the object they name, and `np.asarray` on an array returns that array. The package reads 0 errors under main's pins and under the bumped ones.

Nine mutation-ledger rows follow the rewritten lines: the eight rows naming lines that no longer exist are deleted, and the nine sites the new lines draw are pinned. This closes no issue.

## Head

6752fa39441151e440d574f1f1e9e590e5bd1187

## Mutation proof

Without the change, `tests/typing_ruler.py --mypy` under the bumped pins fails `errors did not grow` (7 against 0), `by_code[arg-type]` and `by_code[no-any-return]`.

Each new ledger row, re-driven alone with `tests/mutation_table.py --anchor`, is killed by the script it records:

| site | mutant | killed by |
|---|---|---|
| `dhw_planner.py:hot_water_gaps` | CLAMP_DROP | `tests/guard_pins.py` |
| `dhw_planner.py:hot_water_gaps` | CMP_BOUND | `tests/guard_pins.py` |
| `dhw_planner.py:hot_water_gaps` | RETURN_DEL | `tests/typing_ruler.py` |
| `runs.py:running_share` | CLAMP_DROP | `tests/features_plan.py` |
| `runs.py:running_share` | RETURN_DEL | `tests/typing_ruler.py` |
| `setup_history.py:_kept` | BOOLOP | `tests/setup_check.py` |
| `setup_history.py:_kept` | RETURN_DEL | `tests/setup_check.py` |
| `valve_store.py:wood_share` | RETURN_DEL | `tests/typing_ruler.py` |
| `zone_solver.py:_binding` | RETURN_DEL | `tests/guard_pins.py` |

`tests/typing_ruler.py` kills only where `HPO_TYPING_PYTHON` names an interpreter with the typing lock installed.

## Null control

The unmodified tree reads 0 errors under main's pins, so the change is needed by the bump and not by main. In each re-drive the comment-only edit survives the same script.

## Figures

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
