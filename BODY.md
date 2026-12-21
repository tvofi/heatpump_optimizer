Round 3 repair for PR #4809 (`fix/r12-seam-money-tariff`, group `R12-SEAM-money-tariff`), resuming from R2 head `5d68aa9b0770e0ed887327bdf2021ae85d2b1768` (all R2 fixes intact: `#4663`, `#4665`, `#4502`, `#4692`).

Closes #4653, Closes #4663, Closes #4659, Closes #4692, Closes #4665, Closes #4439, Closes #4725, Closes #4489, Closes #4502.

Summary of Round 3 changes:
- `tests/guard_pins.py`: updated `_mpc_power_folds` fake `PeakTracker.threshold_kw` stub to accept optional `when=None` matching the R2 signature (#4663), fixing `R11-MUTPIN-coordinator ff55e496 the power fold's spacing bounds` (`606/606` passing). That baseline failure had also caused CI `tests / mutation-pins (2..4)` on `5d68aa9b07` to exit with `skip-measure-failed`.
- `tests/mutation_ledger/killed_by/`: pinned 13 sites killed by `tests/features_cycle.py` via `python3 -u tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_cycle.py --jobs 2` (`coordinator.py`: 2, `price_model.py`: 7, `tariff.py`: 4). Remaining 61 `ADDED UNPINNED` anchors (63 sites; 64 sites in `--pin-killed` including `tariff.py:774 CLAMP_DROP`) are listed under `## Unpinned sites` for CI `mutation-autofix` (12 parallel shards) now that `tests/guard_pins.py` passes baseline.

## Head

8b2ac2127f1a441c00908070c3539cce4f75722e

## Mutation proof

Failing-first reproduction on `24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf` before the round-2 edits:
- `#4663` (`tests/features_cycle.py`): `FAIL live guard, headroom, and peak_threshold_kw use 6.0 kW today and 4.5 kW otherwise (#4663)` with `d1=(4.5, {'available': True, 'limit_kw': 4.5, 'headroom_kw': 0.0, ...}, True, True)` (suppressed at 5.2 kW despite today holding 6.0 kW).
- `#4502` (`tests/features_cycle.py`): `_c_vnd_e._fetch_tibber_prices()` raised `UpdateFailed: Price entity published no today/tomorrow series`.
- `#4665` (`VERDICT.md` probe on `24dbb3def6b0`): spring-forward `[01:50 CET, 03:10 CEST)` returned `0.000000` (want `0.500000`) for `03:00-04:00` and `0.500000` (want `0.000000`) for `02:00-03:00`; fall-back `[02:50 CEST, 02:05 CET)` returned `0.666667` (want `1.000000`) for `02:00-03:00`; fall-back `[01:50 CEST, 03:10 CET)` returned `0.428571` for both `02:00-03:00` (want `120/140`) and `03:00-04:00` (want `10/140`).
- `#4502` (`tests/class_ratchet.py` on `24dbb3def6b0`): `SEAM P1 bool-number custom_components/heatpump_optimizer/price_model.py::_keep_plausible_rows`, `seams_flagged=52` (recorded `51`).
- Typing (`tests/typing_ruler.py --mypy` on `24dbb3def6b0`): `tariff.py 1`, `errors [recorded 0, measured 1 (+1)]`, `by_code[no-any-return] [recorded 0, measured 1 (+1)]`.

Post-fix checks at `5d68aa9b0770e0ed887327bdf2021ae85d2b1768`:
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 6 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `features_plan.py` R12 section (lines 7907-end): `ALL 12 FEATURE CHECKS (PLAN SEAM) PASSED`
- `features_inputs.py` `#4502` section: `ALL 1 FEATURE CHECKS (inputs) PASSED`
- `python3 tools/audit/classes/p1_nonfinite_input.py`: `SEAM bool-number custom_components/heatpump_optimizer/price_model.py::_keep_plausible_rows ok 795`, `RESULT seams_flagged=51`
- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`
- `$HPO_TYPING_PYTHON tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED`
- `python3 tests/structure.py --record`: `class_excess_loc=16407` (`was 16422`), `functions_cc_over_15=25`, `max_class_loc=7419`, `module_excess_loc=21566`, `seam_cut_total=416`
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.5548 IMPROVES`

Round 3 checks at `8b2ac2127f1a441c00908070c3539cce4f75722e`:
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 606 GUARD PIN CHECKS PASSED` (was `1 of 606 GUARD PIN CHECKS FAILED`: `FAIL R11-MUTPIN-coordinator ff55e496 the power fold's spacing bounds` on `5d68aa9b07`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16407`, `functions_cc_over_15=25`, `max_class_loc=7419`, `module_excess_loc=21566`, `seam_cut_total=416`).
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 -u tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_cycle.py --jobs 2`: `PIN KILLED: 13 pinned, 64 left unpinned`.

## Null control

- `#4663` (`tests/features_cycle.py`): `distinct_days=False` with same peaks keeps `peak_threshold_kw=4.5`, `limit_kw=4.5`, and suppresses at `5.2 kW`; `distinct_days=True` on tomorrow (no peak recorded yet) keeps `peak_threshold_kw=4.5` and `limit_kw=4.5`.
- `#4665`: naive datetimes bypass DST splitting (`01:50-03:10` with `02:00-03:00` returns `0.75`); `fee_vector` across Europe/Stockholm spring-forward and fall-back transitions matches 1-minute UTC sample mean within `5.55e-17`.
- `#4502`: `scenario_savings._resolve_entity_price` still rejects `1e300` as `(None, 'entity_unavailable')` under `VND/kWh`; `_keep_plausible_rows` drops `True` and `False` and keeps `1.5`.

## Figures

- `grep -n 'threshold_kw(' custom_components/heatpump_optimizer/coordinator.py`: 4 sites, all dispositioned (`_solve_hubs` passes `today_peak` via `_tariff_fields`; `_grid_view`, `_on_power_event`, and `_power_headroom` pass `now`).
- `FeeRule.coverage` DST probe (Europe/Stockholm): spring-forward `[01:50 CET, 03:10 CEST)` -> `03:00-04:00: 0.5`, `02:00-03:00: 0.0`, `02:30-04:00: 0.5`; fall-back `[02:50 CEST, 02:05 CET)` -> `02:00-03:00: 1.0`, `02:30-03:30: 0.6666666666666661`; fall-back `[01:50 CEST, 03:10 CET)` -> `02:00-03:00: 0.8571428571428571`, `03:00-04:00: 0.07142857142857155`.
- `python3 tools/audit/classes/p1_nonfinite_input.py`: `RESULT seams_flagged=51` (`price_model.py::_keep_plausible_rows ok 795`).
- `python3 tests/structure.py`: `class_excess_loc=16407` (`16422 -> 16407`, `-15`), `functions_cc_over_15=25`, `max_class_loc=7419`, `module_excess_loc=21566`, `seam_cut_total=416`.
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.5548 IMPROVES`.

## Red checks

- `tests / fast (3.14, 2/4)` (`tests/guard_pins.py`): resolved in R3 `8b2ac2127f` (`606/606` passing). Cheaper detector: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` (~18 s CI / ~43 s local); no new process mechanism owed because the test already existed and failed only after R2 updated `PeakTracker.threshold_kw`.
- `tests / mutation`: 13 killed sites pinned in R3 `8b2ac2127f` via `tests/features_cycle.py`; 61 remaining `ADDED UNPINNED` anchors (63 sites; 64 in `--pin-killed` including `tariff.py:774 CLAMP_DROP`) are listed under `## Unpinned sites` for CI `mutation-autofix` (12 parallel shards, previously blocked by `skip-measure-failed` on `guard_pins.py` `ff55e496`).
- `tests / nightly-status`: non-required check inherited red from `main` (run `50715060230`: `mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)`).
- `governance / wave-script` local prediction (`ci_predict.py`): `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a`.

## Forward-carry

`none`

## Friction

`none`

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:9052 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:213 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:213 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:216 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:219 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:220 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:220 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:223 BOOLOP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:223 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:226 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:233 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:236 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:240 BOOLOP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:240 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:240 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:242 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:244 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:251 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:258 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:261 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:264 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:265 CLAMP_DROP*3` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:266 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:266 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:324 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:420 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:422 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:424 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:61 CONST` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:795 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:798 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:798 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:800 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:803 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:952 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:411 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:421 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:775 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:780 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:780 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:791 CLAMP_DROP` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:792 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:921 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:924 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:924 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:927 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:927 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:929 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:931 RETURN_DEL` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1027 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1027 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1031 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1032 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1034 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1051 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1051 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1054 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1054 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1057 CMP_BOUND` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1057 GUARD_OFF` — pending CI mutation-autofix
- `custom_components/heatpump_optimizer/tariff.py:1060 RETURN_DEL` — pending CI mutation-autofix

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`

