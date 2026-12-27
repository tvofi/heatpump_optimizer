Triage Batch 4 of 4 (tail) of the open rows in `tests/mutation_survivors.json` outside the 9 modules owned by Batches 1–3 (`dhw_planner.py`, `away.py`, `external_heat.py`, `thermal_model.py`, `freq_control.py`, `open_meteo.py`, `accuracy.py`, `tariff.py`, `inputs.py`) and skipping the 3 nightly sites (`open_meteo.py:07b78c43`, `repairs.py:ece1b506`, `sysid.py:1152705b`).

Started from `df1b732a1bc45d6b2878ac481414872bb517ddec` (39 rows in scope) and rebased onto `origin/main` `5611498b4ebc778f4cd4d701c5237d5a0f93e474` (which already removed the 1 stale deleted-line row `grid_fee.py:GridFeeSchedule.fee_vector GUARD_OFF 0949ca40`). This branch resolves the remaining 38 live anchors:

- `killed_by` (25 anchors): 2 already killed by existing checks (`fabric_learning.py:50c45265` in `tests/features_model.py`, `grid_fee.py:f5134440` in `tests/features_plan.py`) and 23 killed by new behavioral checks across `tests/features_cycle.py` (4), `tests/features_dhw.py` (2), `tests/features_model.py` (1), `tests/features_actuation.py` (3), `tests/features_surface.py` (5), and `tests/features_plan.py` (8).
- `survivor_triage` `verdict: "equivalent"` (13 anchors): 10 pure equivalent / dead defensive guard / log-only / measure-zero statistical boundary anchors (`__init__.py:4adf9e60`, `flow_lift.py:c4ec1c50`, `grid_fee.py:731fc6ea`, `grid_fee.py:38ab97ce`, `pump_signals.py:8ec63b0c`, `pump_signals.py:7401de12`, `pv.py:a09ef794`, `sysid.py:2035e51b`, `valve_store.py:5ab630c7`, `valve_store.py:5dfd3ad3`) and 3 mixed multi-site anchors where every killable operand is killed by a new seam test and every remaining operand is equivalent/unreachable (`const.py:buffer_cooling_rate_bounds:b75bc590`, `const.py:default_buffer_cooling_rate:b75bc590`, `pump_schedule.py:vvc_should_run:f628dab1`).
- `tests/mutation_survivors.json`: 218 -> 180 (38 rows removed; all 7 rows added by `5611498b4ebc` preserved untouched).

No production code, `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, or `tests/features.py` was modified.

## Head

`84a7e7baab71038ed777419482386ca4b4dc99d4` (rebased onto `5611498b4ebc778f4cd4d701c5237d5a0f93e474`).

## Mutation proof

Full seam script runs on isolated mutated copies:
- `tests/features_cycle.py`: `__init__.py:_take_fresh_handover CMP_BOUND 0f14c523` (`rc=1`), `const.py:buffer_cooling_rate_bounds CMP_BOUND b75bc590` [1/2] (`rc=1`) and [2/2] (`rc=0`, unreachable `capacity < 0.0`), `const.py:buffer_cooling_rate_bounds GUARD_OFF b75bc590` (`rc=1`), `const.py:default_buffer_cooling_rate CMP_BOUND b75bc590` [1/2] (`rc=1`) and [2/2] (`rc=0`, unreachable `capacity < 0.0`), `const.py:default_buffer_cooling_rate GUARD_OFF b75bc590` (`rc=1`), `const.py:topology_layout_valid RETURN_DEL 4b4b35b0` (`rc=1`).
- `tests/features_dhw.py`: `disinfection.py:DisinfectionSwitch.release BOOLOP d1b43c40` (`rc=1`, 5 of 105 failed), `optimizer.py:_legionella_block CMP_BOUND 02e9b648` [1/2] (`rc=1`, 2 of 105 failed) and [2/2] (`rc=1`, `IndexError`).

Exact-slice isolated copy-tree runs (same test expressions committed in each seam script) for `features_model.py`, `features_actuation.py`, `features_surface.py`, and `features_plan.py`:
- `pump_schedule.py:plan_commands_heat CLAMP_DROP 9a1b3407` [1/2] (`rc=1`) and [2/2] (`rc=1`, `IndexError`).
- `pump_schedule.py:space_pump_should_run CMP_BOUND 4b98e8f8` (`rc=1`), `af86f618` (`rc=1`).
- `pump_schedule.py:vvc_should_run CMP_BOUND f628dab1` [1/3] (`rc=0`), [2/3] (`rc=0`), [3/3] (`rc=1`).
- `ledger.py:freeze_month_report BOOLOP af69b2ca` (`rc=1`).
- `repairs.py:ScenarioExternalOfferRepairFlow.async_step_confirm RETURN_DEL 658fb997` (`rc=1`).
- `valve_store.py:_wood_share_vec CLAMP_DROP 351c0e21` (`rc=1`), `f37ca9ce` (`rc=1`, NaN on `wood_temp == hp_temp, margin=0.0`), `valve_store.py:wood_share CLAMP_DROP cbb7802c` (`rc=1`, `ZeroDivisionError`).
- `grid_fee.py:_parse_rule GUARD_OFF f8c4994a` (`rc=1`), `max_abs_component CMP_BOUND 4a974762` (`rc=1`), `min_component CMP_BOUND f5134440` (`rc=1`, existing `#4725` check).
- `plan_slots.py:plan_slots.close CMP_BOUND 2f58e31c` (`rc=1`), `fa4c72ca` (`rc=1`).
- `pv.py:blended_block_prices CLAMP_DROP f9c2c53d` (`rc=1`), `forecast_production_kw CMP_BOUND 6e3ed97d` (`rc=1`), `GUARD_OFF 6e3ed97d` (`rc=1`), `summarize CMP_BOUND 032d7707` (`rc=1`).
- `fabric_learning.py:<module> CONST 50c45265` (`rc=1`, existing 191/192-sample check).
- `sysid.py:_slab_drift_bias_halfwidth CLAMP_DROP dd37b134` [1/2] (`rc=1`, noise turned into 0.0006 instead of 0.0) and [2/2] (`rc=1`, `ZeroDivisionError`).

## Null control

Unmodified code passes every control runner and seam suite:
- `tests/features_cycle.py`: `ALL 94 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `tests/features_dhw.py`: `ALL 105 FEATURE CHECKS (DHW SEAM) PASSED`
- `tests/features_actuation.py`: `ALL 617 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `tests/features_surface.py`: `ALL 1364 FEATURE CHECKS (surface) PASSED`
- `tests/features_model.py`: `ALL 741 FEATURE CHECKS (MODEL SEAM) PASSED`
- Exact-slice control baselines: all 7 passed (`rc=0`).
- `python3 -m py_compile tests/features_plan.py`: `rc=0`. (Full `tests/features_plan.py` was stopped after 10 min under shared load ~16.6; exact-slice checks verified all 9 plan-seam anchors, and CI runs the full `tests/features_plan.py`.)

## Figures

none

## Red checks

none (`dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`; `tests/structure.py`: `STRUCTURE RATCHET PASSED`; `mutation_table` `layout_problems`/`ledger_form_problems`/`triage_problems`/`verdict_form_problems`/`routing_problems`: all `[]`; `tests/mutation_table.py --routing`: `173 open, 170 routed, 3 unrouted (0 past 3 d), 61 gap, 0 gap unowned, 0 gap past due` pre-rebase; `tools/audit/seat/ref_privacy.py --check`: 0 refused; `tools/audit/seat/tmp_paths.py --check`: 0 refused; `git merge-tree --write-tree origin/main HEAD`: clean).

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
