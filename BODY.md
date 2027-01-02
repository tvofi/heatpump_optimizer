R13-NZONE-PUBLISH join with the newest `refs/heads/handoff-wip/r13-write-door-joined` (`af587d87d7a325a82ed59e7513e053f143ff5c0d`, which contains `7fc49a9bae` from #5824/#5822 and `8e8e37da24` from #5823) onto `29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14` (#5761). Resolves review B1: two marked conflicts (`coordinator.py` `_solve_hubs`, `tests/features.py` relax wiring check) and two unmarked cross-side breaks (`coordinator.py` `_solve_readings` calling deleted `coord._floor_widening()`, `tests/features_surface.py` `_zp_limits` passing removed `banded=True`). See `RESOLUTION.md` and `TABLE.tsv` (132 rows across 16 ours and 84 theirs Python files, plus imports and JS references).

## Head

`461d13af4a4a9a7a21047dd5ac9bde7f8b4f586f`

## Mutation proof

No production code logic was added by the join beyond wiring existing `away_mode.floor_widening(...)` into `_solve_hubs` and `_solve_readings`. The review at `29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14` verified hand-planted faults m01, m05, m07, m08, and m09. On this merge tree, `mutation_table.py --scope changed --max 0` reports 0 unpinned sites of 13559 candidates against both bases (`logs/mutation_table_joined.log`, `logs/mutation_table_main.log`).

## Null control

- `node tests/card_drift.mjs origin/handoff-wip/r13-write-door-joined`: identical in all 51 states (`logs/card_drift_joined.log`, rc 0).
- `node tests/card_drift.mjs origin/main`: 3 state(s) moved and claimed (`advisor_page`, `advisor_empty`, `advisor_feedback`, from `write-door-joined`'s mixing-valve row), 48 identical (`logs/card_drift_main.log`, rc 0; measured while `origin/main` was `307d9a2dff98`).
- Cross-side AST comparison (`TABLE.tsv`): checked all 16 Python files changed on ours and 84 on theirs (plus imports); only `_floor_widening` and `_solve_hubs(banded=...)` had cross-side breaks.

## Figures

- `env PYTHONPATH=tests/hastub python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (class_excess_loc=13877, inherited_excess_loc=376, max_class_loc=5337, module_excess_loc=16421, seam_cut_total=273; rc 0, `logs/structure.log`)
- `env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/plan_view.py` -> `plan reason codes, price provenance and slot energy OK` (rc 0, `logs/plan_view.log`)
- `node tests/card.mjs` -> `ALL CARD CHECKS PASSED` (rc 0, `logs/card_mjs.log`)
- `node tests/card_drift.mjs origin/handoff-wip/r13-write-door-joined` -> `card_drift: identical in all 51 states` (rc 0, `logs/card_drift_joined.log`)
- `node tests/card_drift.mjs origin/main` -> `card_drift: 3 state(s) moved and claimed, 48 identical` (rc 0, `logs/card_drift_main.log`)
- `env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base origin/handoff-wip/r13-write-door-joined --max 0 --jobs 1` -> `0 unpinned site(s) of 13559`, `MUTATION TABLE PASSED (empty pool)` (rc 0, `logs/mutation_table_joined.log`)
- `env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --scope changed --base origin/main --max 0 --jobs 1` -> `0 unpinned site(s) of 13559`, `MUTATION TABLE PASSED (empty pool)` (rc 0, `logs/mutation_table_main.log`)
- `env PYTHONPATH=tests/hastub python3 tests/features_surface.py` -> `ALL 1475 FEATURE CHECKS (surface) PASSED` (rc 0, `logs/features_surface.log`)
- `env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/guard_pins.py` -> `ALL 1248 GUARD PIN CHECKS PASSED` (rc 0, `logs/guard_pins.log`)
- `env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/doc_claims.py` -> `ALL 493 checks PASSED` (rc 0, `logs/doc_claims.log`)
- `env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/entities.py` -> `ALL 3529 ENTITY CHECKS PASSED` (rc 0, `logs/entities.log`)
- `env OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 -u tests/features.py` -> `ALL 6454 FEATURE CHECKS PASSED` (rc 0, `logs/features.log`)
- `python3 tools/audit/archscore/score.py --diff origin/handoff-wip/r13-write-door-joined` -> `Architecture score: dS +0.0014 IMPROVES` (`coord_footprint 2102 -> 2100`, `logs/archscore.log`)

## Red checks

none

## Forward-carry

none

## Notes

- From review N3: a later zone made on the options page shows as modelled, and the first listed zone takes the indoor reading (pre-existing; tracked for R13-SEAM-READINGS).
- From review N4: per-zone temperature sensor and `zone_identifiability` diagnostics (absorbed from R12-NZONE-CYCLE-SURFACE) are not built and await assignment by the lead.
- `origin/main` moved from `307d9a2dff98` to `5d4513b465e2` (#5825, whose code commits are in `write-door-joined` except closure re-record `4e701b95e9`) during the test run; `handoff-wip/r13-write-door-joined` stayed at `af587d87d7a3` on re-fetch.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
