Fix review: merge ba97b02c870c43faed4157113d0d4d571c276afa

Delta review of fa69ae2fb1992634530fb69c4fd98d22a882fb55..ba97b02c870c43faed4157113d0d4d571c276afa, after the merge verdict at fa69ae2f. The head is read from the handoff ref; the live pull request head was still 0e78eaec0605.

pending-ci: gate

## Does production code change

No. `git diff fa69ae2f ba97b02c -- custom_components` is empty. The delta is one new check in `tests/config_flow_steps.py`, one in `tests/features_model.py`, and 23 added rows under `tests/mutation_ledger/killed_by/`. No row, check or budget is removed or changed.

## Are the pins real

Six mutants of this reviewer's choosing, each applied alone and driven by the check block its row's script holds (`ev/spot.txt`, `ev/slices.py`). Unmutated, the three blocks pass. All six are killed, each by a named check:

| site | mutant | killed in |
|---|---|---|
| `thermal_model.py:1458` `fully_metered` | RETURN_DEL | `features.py`, 2 checks |
| `thermal_model.py:1640` `levels_clamped` | RETURN_DEL | `features.py`, 2 checks |
| `thermal_model.py:1503` `probe_install` | BOOLOP | `features_model.py`, the new check |
| `thermal_model.py:1702` `heat_loss_basis` | BOOLOP | `features_model.py` |
| `thermal_model.py:1388` `metered_heat_basis` | BOOLOP | `features_model.py` |
| `thermal_model.py:1231` `dhw_windows_save_updates` | GUARD_OFF | `config_flow_steps.py`, the new check |

Both new checks drive the shipped functions and hold rows that answer each way. The other 17 rows were read, not driven.

## Are the merges automatic

- The delta holds one merge, c6e64a89cf39, of the pull request's own pin commit. It equals git's automatic merge.
- Main is not merged in this delta. A trial merge with main ed93672c0413 is clean: `tests/features.py` has 106190 lines and the frozen budget records 106190, and the line of each of the 23 rows is still in the merged tree (`ev/merge_main.txt`).

Not run: any test script in full, the 17 other mutants, the full gate.

## Findings

none
