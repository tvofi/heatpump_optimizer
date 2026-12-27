Implements the `R12-PROP-UNIT-SCALE-BARRIER` (`P852`) class barrier for `N-missing-unit-scale` by adding a table-driven dynamic normaliser section to `tests/features_inputs.py` and registering it on `N-missing-unit-scale` in `dev/audit/config/bugclasses.json` (`status: "barriered"`, `trigger.barriered_any: true`). Frozen `tests/features.py` is untouched, and no production files are modified (`0` duplicated factor tables).

Wait-free runtime overhead of the added section is `0.000547 s` excluding pre-existing imports (`12` new checks: `380 -> 392`). Existing `tests/features_inputs.py` coverage checked only `price_per_kwh("1e306", "SEK/Wh")` (major currency overflow) and held `0` checks of `PRICE_MINOR_UNITS`, `normalize_price_per_kwh`, `normalize_power_kw`, `normalize_flow_kg_s`, `normalize_temperature_c`, `normalize_energy_kwh`, `temperature_from_c`, `read_temperature_delta_k`, or `_forecast_in_model_units`.

Seam dispositions (all module-level unit tables in `custom_components/heatpump_optimizer/*.py` and all seams from `dev/audit/rounds/round11/sweep-N-missing-unit-scale.md`):
- `inputs.py` `normalize_price_per_kwh` (`PRICE_MINOR_UNITS`, `PRICE_ENERGY_TO_KWH`, `PRICE_MAJOR_SYMBOLS`, plus ISO codes `SEK`, `EUR`, `NOK`): guarded in `tests/features_inputs.py` (`30` lowercase minor pairs, `30` uppercase minor pairs incl. 3-letter codes before ISO matching, `24` major pairs, `3` unit-less identity inputs, `7` unparseable `None` refusals).
- `inputs.py` `normalize_power_kw` (`POWER_UNIT_TO_KW`, `4` units + `3` unknown `None`): guarded in `tests/features_inputs.py`.
- `inputs.py` `normalize_flow_kg_s` (`FLOW_UNIT_TO_KG_S`, `8` units + `3` unknown `None`): guarded in `tests/features_inputs.py`.
- `inputs.py` `normalize_temperature_c` (`TEMPERATURE_UNIT_TO_C`, `7` units + `3` unknown `None`): guarded in `tests/features_inputs.py`.
- `inputs.py` `normalize_energy_kwh` (`ENERGY_UNIT_TO_KWH`, `3` units + `3` unknown `None`): guarded in `tests/features_inputs.py`.
- `inputs.py` `temperature_from_c` (`TEMPERATURE_UNIT_TO_C`, `7` units + identity `"degR"`): guarded in `tests/features_inputs.py`.
- `inputs.py` `read_temperature_delta_k` (`TEMPERATURE_UNIT_TO_C`, `7` units factor-only + `"degR"` `None` + unit-less identity): guarded in `tests/features_inputs.py`.
- `coordinator.py` `_wind_speed_scale_of` and `_forecast_in_model_units` (`TEMPERATURE_UNIT_TO_C`, `_WIND_UNIT_TO_MS`, `_PRECIPITATION_UNIT_TO_MM`): guarded in `tests/features_inputs.py`.
- `inputs.py` `_value_in_model_units`: residue by design (power units stay raw because `read_power_kw` owns power slots).
- `const.py` `SPACE_SETPOINT_UNITS`, `SPACE_SETPOINT_WATER_UNITS`: non-scaling mode labels.
- `scenario_offer.py` `_STAT_UNITS`, `_CLASS_UNITS`: delegates to `normalize_power_kw`, `normalize_energy_kwh`, and `normalize_temperature_c` (pinned in `tests/features_surface.py`).

## Head

faadfcea0fef1fdf496188e91e23c165f307650c

Measured on base `5058e9d1086f91df5e33afec140ce3120f1197e2`, 2026-12-27.

## Mutation proof

No production lines changed; mutation proof drops scaling inside copied trees (`custom_components/` and `tests/` both real copies, verified `inputs.__file__` resolves inside the copy):

1. Full `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/features_inputs.py` with `/ 100.0` deleted at `inputs.py:940` (`return value * per_kwh / 100.0` -> `return value * per_kwh`):
   - Head (`faadfcea0fef`): rc=1, `2 of 392 FEATURE CHECKS (inputs) FAILED`:
     - `FAIL N-missing-unit-scale: normalize_price_per_kwh divides every PRICE_MINOR_UNITS x PRICE_ENERGY_TO_KWH pair by 100  [30 mismatch(es): [('c/kwh', 2.0, 0.02), ('c/mwh', 0.002, 2e-05), ('c/wh', 2000.0, 20.0), ('cent/kwh', 2.0, 0.02), ('cent/mwh', 0.002, 2e-05)]]`
     - `FAIL N-missing-unit-scale: uppercase minor price units (incl. 3-letter codes) still divide by 100 before ISO matching  [30 mismatch(es): [('C/KWH', 2.0, 0.02), ('C/MWH', 0.002, 2e-05), ('C/WH', 2000.0, 20.0), ('CENT/KWH', 2.0, 0.02), ('CENT/MWH', 0.002, 2e-05)]]`
   - Base (`5058e9d1086f`) `tests/features_inputs.py` on the exact same mutated `inputs.py`: rc=0, `ALL 380 FEATURE CHECKS (inputs) PASSED` (failing-first confirmed).
2. Isolated barrier sweep across 15 planted defects (all 15 killed, rc=1):
   - `price_drop_div100`: 2 checks failed (30 lowercase + 30 uppercase mismatches)
   - `price_drop_minor_before_iso`: 1 check failed (30 uppercase mismatches)
   - `price_drop_per_kwh`: 1 check failed (16 mismatches)
   - `power_drop_factor`: 1 check failed (3 mismatches)
   - `flow_drop_factor`: 1 check failed (7 mismatches)
   - `temp_drop_offset`: 2 checks failed
   - `temp_drop_factor`: 2 checks failed
   - `energy_drop_factor`: 1 check failed (2 mismatches)
   - `temp_from_c_drop_offset`: 1 check failed (4 mismatches)
   - `temp_delta_drop_scale`: 1 check failed
   - `forecast_drop_wind_scale`: 1 check failed
   - `forecast_drop_rain_scale`: 1 check failed
   - `forecast_drop_temp_conv`: 1 check failed
   - `table_empty_power`: 1 check failed (precondition)
   - `table_only_identity_energy`: 1 check failed (precondition)

## Null control

Clean tree with no production changes:
- Baseline `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/features_inputs.py` at `5058e9d1086f`: rc=0, `ALL 380 FEATURE CHECKS (inputs) PASSED` (`user 2m5.837s`, `real 4m9.476s` under shared VM load).
- Head `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/features_inputs.py` at `faadfcea0fef`: rc=0, `ALL 392 FEATURE CHECKS (inputs) PASSED` (`user 2m1.503s`, `real 4m23.188s` under shared VM load).
- Existing install goldens are untouched (test + `bugclasses.json` metadata only).

## Figures

- `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/features_inputs.py` -> `ALL 392 FEATURE CHECKS (inputs) PASSED` (rc=0; baseline `380`).
- Isolated barrier section (`time.perf_counter()` excluding pre-existing imports) -> `0.000547 s` (`12` checks passed, rc=0; well under `<1 s`).
- `python3 -I tools/audit/fold_ledger.py check` -> `fold_ledger: 88 classes, 1232 instances, 336 in-tree judge survivors (rounds [8, 10, 11]), 201 rca entries`, `fold_ledger: 0 violation(s)` (rc=0).
- `python3 -I tools/audit/fold_ledger.py --self-test` -> rc=0.
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (rc=0).
- `python3 tests/closure.py no-copies` -> `closure: no test file defines a symbol production also defines` (rc=0).
- `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/class_ratchet.py` -> `RESULT classes=27 controls_run=25 void=1 failed=0` (rc=0).
- `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/layout.py` -> `layout self-test: ok` (rc=0).
- `HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok` (rc=0).
- `python3 -I tools/audit/seat/ref_privacy.py --check` -> `ref_privacy --check at HEAD: 38 file(s) with a push site, 14 guarded, 3138 line(s) added since 5611498b4ebc judged, 0 refused` (rc=0).
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base origin/main` -> `CI PREDICT: no closures, fast, governance or instrument red predicted against 5058e9d1086f (a data-file read is not seen)` (rc=0).
- `tests/closure.py select` scoped set (`4` scripts, `40` skipped): `tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/features_inputs.py`. `tests/doc_claims.py` (recorded `444.9 s`) and `tests/entities.py` (recorded `4064.8 s`) timed out at the 600 s shell limit under shared VM CPU load and are left to CI.
- `git diff --stat 5058e9d1086f...faadfcea0fef` -> `2 files changed, 196 insertions(+), 3 deletions(-)` (`dev/audit/config/bugclasses.json`, `tests/features_inputs.py`).

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
