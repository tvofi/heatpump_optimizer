R12-OWNER-ASSISTANT-GUIDE Part 2 (suggested figures from sensor data), stacked on Part 1a handoff `534d26267a065ffa8ce6522a1f40103e19ff28d0` (`refs/heads/handoff/r12-owner-assistant-guide-1a`) following approved design `ff5889b2d4a4d7fac2c3cd25b36c17996a9f0889` (`refs/heads/design/r12-owner-assistant-guide-figures`, approved by `11246fad1c98633f4a2092eaea41df7f01bc7b4b`).

Implements click-to-take-over suggestions for the four approved settings, reusing existing learners and Part 1a verdicts with no coordinator import in `setup_check.py`, no second estimator, no new recorder query, and no new store field:

1. `heat_pump_max_power` (`0.5 kW`, `[1, 20]`): upward raw p99 only (`setup_check.power == QUESTION`, `not heater_unseen or heater_metered is False`, `candidate > (1 + AGREE_TOLERANCE) * entered`); downward `learned_max_kw` is status-only (`why_refused="transient_ceiling_cap"`), preserving `solve_band` lapse/overdraw and `immersion_level_kw`.
2. `heat_pump_min_power` (`0.5 kW`, `[0, 10]`): raise-only from `data["pump_max_power"]["learned_min_kw"]`, silent when `plan_writes_power` or `learned_min_kw is None`, active for `min_reason == "cycled"`.
3. `heat_pump_max_outlet_temp` (`1 °C`, `[40, 85]`): `outlet_limit == QUESTION`, `SENSORS_DIFFER_K` (`1.0 °C`, not `AGREE_TOLERANCE`), `entered is None` supported (`"not set"`), `candidate > reached + SENSORS_DIFFER_K` refused as `out_of_widget_range`, off-step corner (`55.6` vs `56.7` -> `56`, gap `0.7 < 1.0`) explicitly suppressed and tested.
4. `house_heat_loss_coefficient` (`0.01 kW/°C`, `[0.01, 1.0]`): single-zone only, `samples >= round(4 / HOUSE_LOSS_ALPHA)` (`200`), `0.3 < scale < 3.0`, exact 6-state COP predicate (`COP_HEAT_METERED`, `COP_SENSOR`, or `COP_NO_ELECTRIC and metered_heat_basis and (not heat_counter or heat_basis_earned)`), `|candidate - entered| > AGREE_TOLERANCE * entered`.

`setup_history.live_figures` and `setup_history.async_check_inputs` are the sole reader of `coordinator.data` (`pump_max_power` for both ends; no `pump_min_power` key; no `extra_state_attributes` keys) and `heat_energy.meter_of(coord).earned` (read only when `heat_counter` is set). `setup_page.py` renders `{suggestions}` on screen 1 and screen 2, adds `take_over_<key>` menu entries for actionable items only (opening the menu whenever `wanted or actions`), and routes all four `async_step_take_over_<key>` handlers to shared confirm step `setup_check_apply` (`confirm` boolean defaulting to `False`). Confirm re-reads fresh `{**entry.data, **entry.options}`, re-runs `config_flow._thermal_save` (`_power_errors`, `_partload_errors`, `freq_control.modulation_errors`, `cop_law.map_errors`, `_silent_floor_errors`, `_disarm_preset_on_derived_edit`), and persists only via `async_update_entry(options=...)`. `config_flow.py` replaces two class lines with one `setup_page.bind_steps(...)` call after `HeatPumpOptimizerOptionsFlow` (`class_excess_loc` `-2`, `module_excess_loc` flat). Strings shipped in `strings.json` and all 6 languages (`da`, `de`, `en`, `fi`, `nb`, `sv`); `docs/configuration.md` updated for `setup_check_apply.confirm`; Part 2 entries classified in `tests/entities.py`. `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, and `*_budgets.json` are untouched.

## Head

64ba89528f5a27982fd5cc1f43e4bf4b5402d833

## Mutation proof

- Failing-first baseline before production edit (`tests/setup_check.py`): 177 existing checks passed, 7 new Part 2 checks failed (`AttributeError: SUGGESTED_SPECS`, `live_figures`, `async_check_inputs`, `KeyError: setup_check_note`, missing `{suggestions}` placeholder).
- Guard-mutation checks in `tests/setup_check.py` (`suggested_rules`):
  - `MIN_LOSS_SAMPLES=50` wrongly opens `n=100` (head blocks `n=199` as `still_learning`).
  - `AGREE_TOLERANCE=0.5` wrongly suppresses `7.5` on `6.0` (head offers `7.5`).
  - `SENSORS_DIFFER_K=9.0` wrongly suppresses `55` vs `60` (head offers `55.0`).
- Part 2 deterministic mutation-site inventory (`534d26267a..64ba89528f`): 63 sites (36 `setup_check.py`, 3 `setup_history.py`, 24 `setup_page.py`, 0 `config_flow.py`); unpinned in `tests/mutation_ledger/`. `tests/mutation_table.py --scope changed --base 534d26267a` refused on 7 pre-existing stale pins in untouched files (`comfort_floor.py`, `fd_gradient.py`, `optimizer.py`, `room_source.py`).

## Null control

- `suggested_figures` on unready inputs (no power meter, no DHW setpoint/duty/sensor, `n=100`, `COP_NOT_MEASURABLE`) emits zero actionable rows.
- `confirm=False` on `setup_check_apply`, downward `learned_max_kw` (`4.52 kW` on `6.0 kW`), concurrent edit triggering `min_power_above_max`, and concurrent edit raising `heat_pump_min_power` above candidate all write nothing and leave `entry.options` unchanged; `immersion_level_kw` remains `6.9 kW`.
- `tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok`.

## Figures

Measured on `64ba89528f5a27982fd5cc1f43e4bf4b5402d833` (base `534d26267a065ffa8ce6522a1f40103e19ff28d0`):

- `PYTHONPATH=tests/hastub python tests/setup_check.py` -> `ALL 302 SETUP CHECK CHECKS PASSED` (`rc=0`).
- `PYTHONPATH=tests/hastub python tests/guard_pins.py` -> `ALL 664 GUARD PIN CHECKS PASSED` (`rc=0`).
- `PYTHONPATH=tests/hastub python tests/structure.py` -> all 25 metrics pass (`rc=0`); `class_excess_loc 15284 <= 15286` (`-2`, unrecorded so `structure_budgets.json` stays untouched), `module_excess_loc 19610 <= 19610`, `functions_cc_over_15 24 <= 24`, zero budget raises.
- `python tests/env_drift.py --claims-only origin/main` -> `claims hygiene: origin/main ok` (`rc=0`).
- `python tests/closure.py no-copies` -> 12 pre-existing collisions from Part 1a (`534d26267a`); 0 new Part 2 collisions.
- `python -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-assistant-guide-p2 --commits 64ba89528f5a27982fd5cc1f43e4bf4b5402d833 --over 534d26267a --strict` -> `PRIVACY_OK` (`rc=0`).
- `PYTHONPATH=tests/hastub python tests/entities.py` (pre-classification run prior to `docs/configuration.md` + `tests/entities.py` commit): 17 of 3402 checks failed (pre-existing Part 1a failures including `state_docs.py`, `setup_history.py::_temperature`, `features_frozen_budgets.json`, plus 4 Part 2 items now patched in `64ba89528f`: `docs/configuration.md` `setup_check_apply.confirm`, `_EC_RESIDUAL["setup_page.py"]`, label walk `options.setup_check_apply`, and `_R11_CL_REGISTRY` entries for `async_check_inputs`, `apply_step.step`, `bind_steps`, `take_over_step.step`). Full `entities.py` was not re-run after that fix.
- Not run here: `tests/config_flow_steps.py`, light/dark rendered previews, `tests/generality_matrix.py` independent-plant sweep, `tools/audit/archscore/score.py --diff`, and pinning the 63 mutation sites.

## Friction

none
