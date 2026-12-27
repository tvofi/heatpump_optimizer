Assemble all four merge-verdicted R12 Mutation Survivor Triage batches (B1 + B2 + B3 + B4) into one zero-production batch branch on `origin/main` (`5058e9d1086f91df5e33afec140ce3120f1197e2`):

- **B1** (`refs/heads/handoff/r12-survivors-b1-dhw-away`, `fa4a1127646681110adf246a4ab6c80130098139`, verdict `54b445424b99`): 54 survivors (`dhw_planner.py`: 30, `away.py`: 24; 35 `killed_by`, 19 `equivalent`).
- **B2** (`refs/heads/handoff/r12-survivors-b2-ext-therm-freq`, `04d74dd1c19d9446f518035935db04bb28dc2f48`, verdict `357f5fc2d8ac`): 62 survivors (`external_heat.py`: 21, `thermal_model.py`: 21, `freq_control.py`: 20; 48 `killed_by`, 14 `equivalent`).
- **B3** (`refs/heads/handoff/r12-survivors-b3-meteo-acc-tariff-in`, `d537e8007593dd859190944229cfba15c05a5b47`, verdict `8e3ccf61a700`): 56 survivors (`open_meteo.py`: 19, `accuracy.py`: 13, `tariff.py`: 14, `inputs.py`: 10; 32 `killed_by`, 24 `equivalent`).
- **B4** (`refs/heads/handoff/r12-survivors-b4-tail`, `84a7e7baab71038ed777419482386ca4b4dc99d4`, verdict `adc4d7edbfd9`): 38 live survivors across tail modules (25 `killed_by`, 13 `equivalent`).

Combined totals:
- **210 survivors triaged**: 140 `killed_by` + 70 `survivor_triage` (`equivalent`), matching the 210 added `tests/mutation_ledger/**` files 1-to-1.
- **`tests/mutation_survivors.json`**: 218 -> 8 remaining open entries (6 added by `5611498b4ebc` after B1 branched or outside B1-B4 scope, plus 2 skipped nightly rows `repairs.py:ece1b506` and `sysid.py:1152705b`; 0 remaining from any B1-B4 triaged set).
- **Zero production files modified**: `git diff --name-only origin/main...HEAD -- custom_components/ VERSION manifest.json RELEASE_NOTES.md '*_budgets.json' tests/features.py` is empty.

## Head

d5d5b02fe4686322dd5810d554f64fc05a85e214

## Mutation proof

Individual mutant kills and full seam proofs were verified across the four verdicted constituent branches (`54b445424b99`, `357f5fc2d8ac`, `8e3ccf61a700`, `adc4d7edbfd9`). At the combined merge head `d5d5b02fe4686322dd5810d554f64fc05a85e214` (merged cleanly with `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2`):

- `tests/mutation_table.py --scope changed --base origin/main`: `18 unpinned site(s) of 11735 candidate sites, 254 at the ratchet base 5058e9d1086f91df5e33afec140ce3120f1197e2; the ledger agrees with the deterministic inventory`, `MUTATION TABLE PASSED (empty scope)`.
- `tests/mutation_table.py --routing`: `MUTATION ROUTING @2026-12-27: 8 open, 0 routed, 8 unrouted (0 past 3 d), 61 gap, 0 gap unowned, 0 gap past due`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `py_compile` passed on all 8 modified test files (`tests/features_actuation.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/open_meteo.py`).
- `tools/audit/seat/ref_privacy.py --check`: `0 refused`; `tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.

## Null control

At `origin/main` (`5058e9d1086f`), `tests/mutation_survivors.json` holds 218 open entries and `tests/mutation_table.py` reports 254 unpinned sites of 11735. At the combined head `d5d5b02fe4686322dd5810d554f64fc05a85e214`, open survivors drop to 8, unpinned sites drop to 18 of 11735, `tests/structure.py` passes, and `dev/audit/harnesses/features_freeze.py --check` holds with 0 refusals.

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
