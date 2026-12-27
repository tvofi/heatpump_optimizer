Pre-verification comment and docstring sweep for `R12-TEXT-verify-comments` over `custom_components/heatpump_optimizer/` on `4d5b96bb01332597d49d4138b425ee278c4b6766` (disjoint from `#4957`'s eight modules and from `www/heatpump-optimizer-card.js`).

Fixes verified dead symbol references, a dead repository path, and comment-vs-code contradictions across 11 modules (`51 insertions(+), 54 deletions(-)`):

- `custom_components/heatpump_optimizer/open_meteo.py`: `OpenMeteoClient.diagnostics` -> `OpenMeteoSolar.diagnostics` (`SolarDiagnostics` docstring).
- `custom_components/heatpump_optimizer/payload.py`: scope `total=False` to `Payload` and its view slices (fixed-shape sub-records such as `WhyNow`, `LearnerProgress`, and `Room` are total `TypedDict`s); `_ecl110_legacy_payload` -> `heat_curve.ecl110_legacy_payload`; `DisinfectView.view` -> `DisinfectionSwitch.view`.
- `custom_components/heatpump_optimizer/store_schema.py`: `DhwLegionella.async_load` -> `LegionellaGuard.async_load`.
- `custom_components/heatpump_optimizer/heat_energy.py`: `:meth:HeatEnergyMeter.close_span` -> `:func:close_span`.
- `custom_components/heatpump_optimizer/config_flow.py`: replace removed `DEFAULT_*_TOPIC` and dead `coordinator._ecl110_topic` references with `EntryConfig` empty defaults and `heat_curve`'s empty-topic guard.
- `custom_components/heatpump_optimizer/tariff.py`: `tools/audit/round3/D2/window_size_sweep.py` -> `dev/audit/rounds/round3/D2/window_size_sweep.py`.
- `custom_components/heatpump_optimizer/store.py`: replace stale `~11` store count; mark `apply_cooling_rate` as former; note `room_record._load` and `slab_keep.py` handle load errors directly instead of `load_mapping`; note `lead=None` is also used by `boost._hybrid_store`.
- `custom_components/heatpump_optimizer/thermal_model.py`: describe the linear rain ramp (0.1 to 2 mm/h); note unrecognised `compressor_modulation` values fall through to `clamp_planned_levels`; note `flow_setpoint_driven` accepts `flow` or `return` (`const.SPACE_SETPOINT_WATER_UNITS`).
- `custom_components/heatpump_optimizer/topology.py`: scope the empty-slot statement to `slot_driven` (empty `ASSIGNED_ONLY` rows are omitted); note `rank_sensor_gaps` reads `_SLOTS` directly; state 1.5 h (`HOUSE_LOSS_MAX_SAMPLE_HOURS`) and 6 h (`DHW_COOLING_MAX_SAMPLE_HOURS`) instead of "two of the learner's maximum sample intervals".
- `custom_components/heatpump_optimizer/valve_store.py`: distinguish no-probe 0 from a probed install returning its prior below `FLOW_BIAS_MIN_SAMPLES`; note `charging_outlet_c` returns `store_c` unclipped below `CHARGE_OFFSET_MIN_K`.
- `custom_components/heatpump_optimizer/mixing_valve.py`: scope the hard-wired buffer-draw statement to installs without a valve.

No code AST changes, no files under `docs/`, `www/`, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, or `*_budgets.json` touched.

## Head

3f9e9cb71bd7451e758bfc840bec5971fc36405f

## Mutation proof

n/a: comment and docstring-only change (`python3 tests/comment_ratchet.py --text-only 4d5b96bb01332597d49d4138b425ee278c4b6766` reports `RESULT code_changed_files=0 line_shifted_hunks=5`).

## Null control

At base `4d5b96bb01332597d49d4138b425ee278c4b6766`, `tests/comment_ratchet.py` reported 2216 long units across 262 scoped files, and the dead symbol/path references and comment contradictions listed above were present. At head `3f9e9cb71bd7451e758bfc840bec5971fc36405f`, long units remain 2216 with 0 code AST changes, `STRUCTURE RATCHET PASSED` (`module_excess_loc 19719 <= 19719`), and `Architecture score: dS +0.0000 NULL`.

## Figures

- `python3 tests/comment_ratchet.py --text-only 4d5b96bb01332597d49d4138b425ee278c4b6766`: `RESULT code_changed_files=0 line_shifted_hunks=5`
- `python3 tests/comment_ratchet.py --base 4d5b96bb01332597d49d4138b425ee278c4b6766`: `RESULT base=4d5b96bb0133 files=262 long_units_base=2216 long_units_head=2216` (`comment_ratchet: OK`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (115 counting rules hold, all 25 budget metrics passed, `module_excess_loc 19719 <= 19719`)
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `PYTHONPATH=tests/hastub python3 -I tools/audit/archscore/gate.py --base 4d5b96bb01332597d49d4138b425ee278c4b6766 --head 3f9e9cb71bd7451e758bfc840bec5971fc36405f --body BODY.md`: `PASS: dS +0.0000 NULL, no gate metric rose`
- `PYTHONPATH=tests/hastub python3 tools/pr/ci_predict.py --base 4d5b96bb01332597d49d4138b425ee278c4b6766`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 4d5b96bb0133 (a data-file read is not seen)`
- `tests/doc_claims.py` targeted subchecks (`check_service_count_comments`, `check_ha_free_imports`, `check_prefill_fault_hold`, `check_docs_strings_residue`): `ALL 77 checks PASSED`

## Red checks

- `tests/entities.py`: hit the 600 s local command timeout under shared VM load (load average 9.07) after printing 2705 `ok` lines; one non-self-test `FAIL` appeared on the `#2835` `BASH_ENV` control check (`control='stand-in'`, `read='stub'`), unrelated to these comment-only edits (`code_changed_files=0`). Nested self-test `FAIL` lines printed inside subprocess arms were expected planted-defect checks. CI runs the full scoped gate for these files.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
