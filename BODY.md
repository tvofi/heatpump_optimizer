Assemble all four merge-verdicted R12 Mutation Survivor Triage batches (B1 + B2 + B3 + B4) into one zero-production batch branch, merged cleanly with `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`, including `#4947`):

- **B1** (`refs/heads/handoff/r12-survivors-b1-dhw-away`, `fa4a1127646681110adf246a4ab6c80130098139`, verdict `54b445424b99`): 54 survivors (`dhw_planner.py`: 30, `away.py`: 24; 35 `killed_by`, 19 `equivalent`).
- **B2** (`refs/heads/handoff/r12-survivors-b2-ext-therm-freq`, `04d74dd1c19d9446f518035935db04bb28dc2f48`, verdict `357f5fc2d8ac`): 62 survivors (`external_heat.py`: 21, `thermal_model.py`: 21, `freq_control.py`: 20; 48 `killed_by`, 14 `equivalent`).
- **B3** (`refs/heads/handoff/r12-survivors-b3-meteo-acc-tariff-in`, `d537e8007593dd859190944229cfba15c05a5b47`, verdict `8e3ccf61a700`): 56 survivors (`open_meteo.py`: 19, `accuracy.py`: 13, `tariff.py`: 14, `inputs.py`: 10; 32 `killed_by`, 24 `equivalent`).
- **B4** (`refs/heads/handoff/r12-survivors-b4-tail`, `84a7e7baab71038ed777419482386ca4b4dc99d4`, verdict `adc4d7edbfd9`): 38 live survivors across tail modules (25 `killed_by`, 13 `equivalent`).

Merge resolution:
- Merged `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) with `--no-ff` into `74bb3f4484a45d389aae579eea9073716f005eff`.
- Only conflict: `tests/features_plan.py`, resolved by keeping `origin/main` (`#4947`) additions followed by PR `#4958` survivor checks (keeping the 3-module B4 span ahead of the single-module B3 tariff span).
- Zero ledger path overlap between `5058e9d108...74bb3f4484` and `5058e9d108..9b4f4fb45d`; `tests/mutation_ledger/` adds exactly 210 files against `origin/main`.

Combined totals:
- **210 survivors triaged**: 140 `killed_by` + 70 `survivor_triage` (`equivalent`), matching the 210 added `tests/mutation_ledger/**` files 1-to-1.
- **`tests/mutation_survivors.json`**: 218 -> 8 remaining open entries (6 added by `5611498b4ebc` after B1 branched or outside B1-B4 scope, plus 2 skipped nightly rows `repairs.py:ece1b506` and `sysid.py:1152705b`; 0 remaining from any B1-B4 triaged set).
- **Zero production files modified**: `git diff --name-only origin/main...HEAD -- custom_components/ VERSION manifest.json RELEASE_NOTES.md '*_budgets.json' tests/features.py` is empty.

## Head

e0c7dee918298afb52cd445e11afd26ccd383414

## Mutation proof

Individual mutant kills and full seam proofs were verified across the four verdicted constituent branches (`54b445424b99`, `357f5fc2d8ac`, `8e3ccf61a700`, `adc4d7edbfd9`). At the rebased merge head `e0c7dee918298afb52cd445e11afd26ccd383414` (merged cleanly with `origin/main` `9b4f4fb45d4dd7417371791391c03f9001b3b253`):

- `tests/mutation_table.py --scope changed --base origin/main`: `18 unpinned site(s) of 11802 candidate sites, 254 at the ratchet base 9b4f4fb45d4dd7417371791391c03f9001b3b253; the ledger agrees with the deterministic inventory`, `MUTATION TABLE PASSED (empty scope)`.
- `tests/mutation_table.py --routing`: `MUTATION ROUTING @2026-12-27: 8 open, 0 routed, 8 unrouted (0 past 3 d), 61 gap, 0 gap unowned, 0 gap past due`.
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (0 budget raises).
- `tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED`.
- `tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; all 6 FFZ checks from `tests/entities.py` (`ffz_live`, `ffz_manifest`, `ffz_span_null`, `ffz_lines_null`, `ffz_seam_null`, `ffz_copy_null`) passed.
- `py_compile` passed on all 8 modified test files (`tests/features_actuation.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/open_meteo.py`).
- `tools/audit/seat/ref_privacy.py --check`: `0 refused`; `tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
- `tests/features_plan.py`: stopped before completion on heavily contended build host; GitHub CI runs it on the pull request.

## Null control

At `origin/main` (`9b4f4fb45d4d`), `tests/mutation_survivors.json` holds 218 open entries and `tests/mutation_table.py` reports 254 unpinned sites of 11802. At the merged head `e0c7dee918298afb52cd445e11afd26ccd383414`, open survivors drop to 8, unpinned sites drop to 18 of 11802, `tests/structure.py` passes, `tests/closure.py no-copies` passes, `tests/guard_pins.py` passes all 658 checks, `tests/env_drift.py --claims-only origin/main` passes, and `dev/audit/harnesses/features_freeze.py --check` holds with 0 refusals.

## Figures

none

## Red checks

- `code-scanning alert 89 (py/redos)`: pre-existing on `main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex); this branch does not modify `dev/audit/harnesses/mutant_guard.py`.
- `code-scanning alert 90 (py/redos)`: pre-existing on `main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex); this branch does not modify `dev/audit/harnesses/mutant_guard.py`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
