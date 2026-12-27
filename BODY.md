Implements Part 0 of `R12-OWNER-COMBI-LAYERED` on top of `60032bc8ebd4111caea1bf870c59f3c9be7a737d` (`62 files changed, 1695 insertions(+), 2152 deletions(-)`, net `-457` lines). Replaces the one-tank combi path (`dhw_combi_tank_enabled`, `dhw_combi_tank_type`, post-solve combi walks, `_COMBI_EXCHANGE_ROUNDS`, `_combi_flux_exchange`, `_combi_dhw_exo`, `combi_dhw_fraction`, `exo_kw`, `dhw_split_attributes`, `SwitchContext.combi`) with the general two-tank combi model (`combi_store` in `layered`, `tank_in_tank`, `uniform`, `unasked`; `combi_charge_below`; `combi_dhw_effectiveness`; idempotent `store_as_two_tanks` migration; `CombiStoreRepairFlow`; and translations across `strings.json` and `da`, `de`, `en`, `fi`, `nb`, `sv`). Part 2 (`www/heatpump-optimizer-card.js` SVG drawing) stays separate per `design.md` section 6.

### Binding rulings (quoted verbatim)

1. **Option 1B (default for existing `unasked` combi stores):** Existing active combi stores migrate with `combi_store = "unasked"` and are planned as `layered` (share `0`) until the user answers the repair notice (NOT `uniform` `0.7`). New setups preselect `layered`. Repair notice asks owners to choose `layered` (`0`) vs `uniform` / mixed (`0.7`) vs `tank_in_tank` (`0`).
2. **Option 2A (clean general model, residuals accepted):** Build the clean, general two-tank model with no per-setup special-case off switches.
3. **Decision 3:** `tank_in_tank` stays at share `0` until real tank-in-tank sensor readings exist.
4. **Pre-merge gate (`ce4fcc18`):** Report owner's 25 Dec single number per row (bill + product-weighted comfort terms + priced end-heat) and null-noise spreads on both plants and both intervals (30 min and 2 h). Also address minor notes **F2** and **F3** from `ce4fcc18`.

### Verdict notes (`ce4fcc18`) F1–F13 disposition

| Note | Disposition |
|---|---|
| F1 | Fixed: `combi_lower_probe=(combi == "layered")` passed as `read_lower` into `tank_levels` (`coordinator.py:2374-2400`, callers `:4647`, `:5766`). Covered in `tests/features_surface.py` across all 4 answers and probe combinations. |
| F2 | Fixed: (a) `buffer_charged` refusals accumulate in `self._store_below_refused_kwh` (`thermal_model.py:3831,4215`), leaving `self._step_buffer_refused` and space cap tightening (`_tighten_buffer_caps`) unpolluted; (b) `buffer_charged` (`valve_store.py:202-213`) delegates to `tank_charge_rate` so both `buffer_max_temp` and `pump_max_outlet_c` apply with `np.maximum(0.0, ...)` and `max(dt_hours, 1e-6)`; (c) `simulate_trajectory_with_dhw` books `over * dt_hours` into `self._store_below_refused_kwh` instead of dropping it. `outlet_bounded_kw` (`thermal_model.py:2278`) is retained because `simulate_dhw_step` (`thermal_model.py:3279`) calls it to cap DHW heat input at `pump_max_outlet_c` before `store_step`, which only enforces `store.max_temp`. |
| F3 | Fixed: `_with_dhw_power` (`optimizer.py:1954`) uses `store.store_temp_for_tap(p.dhw_min_temp)` (tank minimum) and passes 2D `level_kw` on two-leg steps when `cop_partload_derate` is active. |
| F4 | Fixed: (a) `_with_combi_store` checks `params.dhw_enabled`, `has_store` (`mixing_valve.is_throttling` and combined volume >= `BUFFER_STORE_MIN_VOLUME`), and `not params.dhw_coil_active`; (b) `_combi_preset_fill` writes `uniform=0.7` and `layered`/`tank_in_tank`/`none=0.0`; (c) `combi_charge_below` bounded to `[0.0, 1.0)`; (d) unset `combi_dhw_effectiveness` defaults to `DEFAULT_COMBI_DHW_EFFECTIVENESS` (`0.85`); (e) `topology.py` (including restored `layout_edges(..., combi=p.one_store)`), `assistant.py`, and `config_flow.py` read `combi_store` / `one_store`. Also capped `dhw_hard_max_temp` and `dhw_cycle_temp` at `self.buffer_max_temp` when `self.one_store` (`thermal_model.py:943,958`). |
| F5 | Covered in `tests/features_surface.py`: `buffer_room_temp_entity` shared ambient (`dhw_store_of` uses `p.buffer_room_temp` when `p.one_store`, `thermal_model.py:2213`), `hybrid_source_enabled`, `dhw_disinfection_switch_entity`, `vvc_pump_entity`, and 2/3 zone groups via `store_below_kw`. |
| F6 | Choice made: DHW set-point advisor (`_dhw_setpoint_sweep`, `coordinator.py:4108`) returns `{}` (hidden) when `params.one_store` is set. Covered in `tests/features_surface.py`. |
| F7 | Carried: `R12-OWNER-CIRCULATION-PLANNING` (`tank_between` updates `combi_tank_active` to `one_store` / `combi_store`). |
| F8 | Base moved onto `60032bc8ebd4111caea1bf870c59f3c9be7a737d`. |
| F9 | Partially run below (`mixed / field` and `houses` #12 at 30 min and 2 h); external 194-row `d12_no_worse/combi.json` (`91d79c7303`) is unavailable on this host and `houses` #12 `r3one@0.7` at 30 min was not run. Full 194-row gate, quiet-machine solve timing, and Part 2 screenshots remain carried. |
| F10 | Covered in `tests/features_surface.py`: `_replay_step` and `_valve_drive` unaffected by `combi_charge_below=0.7`. |
| F11 | Covered in `tests/features_surface.py` AST allowlist, including `services.py:866` and `legionella.py:622`. |
| F12 | Carried: `R12-OWNER-EMITTER-CONDUCTANCE` (`evidence_stay` reads `one_store`). |
| F13 | Carried: `R12-OWNER-ASSISTANT-GUIDE` (`setup_history.py` / `one_tank` absent on `60032bc8ebd4111caea1bf870c59f3c9be7a737d`). |

### Closed-loop pre-merge gate (`ce4fcc18`, available plants on this host)

External 194-row `d12_no_worse/combi.json` (`91d79c7303`) is unavailable on this host, so the 194-row table is not reported here. `houses` #12 `r3one@0.7` at 30 min was not run.

#### `mixed / field` (WARM=1, DAYS=1, refill_px=1.05, refill_cop=3.019, pw=1.0, cw=5.0, need_kwh=6.496)

| Interval | Arm | Seed | Bill | End heat (kWh) | End heat credit | Comfort pen. | Comfort pull | 25 Dec single obj | net_30 | Miss (kWh) | Cold (K·h) | CPU (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 120 min | `r3one@0.0` | 0 | 40.190 | -0.119 | -0.041 | 0.000 | 0.133 | 40.364 | 40.244 | 2.096 | 6.496 | 101.57 |
| 120 min | `r3one@0.0` | 1 | 39.540 | -0.528 | -0.184 | 0.000 | 0.386 | 40.109 | 39.778 | 2.420 | 6.496 | 87.16 |
| 120 min | `r3one@0.0` | 2 | 39.822 | -0.310 | -0.108 | 0.000 | 0.344 | 40.274 | 39.962 | 2.411 | 6.496 | 87.34 |
| 120 min | `r3one@0.7` | 0 | 56.636 | 2.157 | 0.750 | 0.000 | 28.662 | 84.548 | 55.662 | 0.205 | 2.904 | 62.24 |
| 120 min | `r3one@0.7` | 1 | 56.674 | 2.243 | 0.780 | 0.000 | 28.819 | 84.712 | 55.661 | 0.205 | 2.904 | 57.95 |
| 120 min | `today1` | 0 | 57.850 | 10.981 | 3.820 | 0.000 | 25.473 | 79.503 | 52.893 | 0.404 | 6.496 | 62.48 |
| 120 min | `today1` | 1 | 57.335 | 9.742 | 3.389 | 0.000 | 27.158 | 81.104 | 52.937 | 0.403 | 6.496 | 58.03 |
| 30 min | `r3one@0.0` | 0 | 52.165 | 6.024 | 2.095 | 0.000 | 9.579 | 59.648 | 49.445 | 0.740 | 6.496 | 333.79 |
| 30 min | `r3one@0.0` | 1 | 52.323 | 6.383 | 2.220 | 0.000 | 9.475 | 59.578 | 49.442 | 0.746 | 6.496 | 324.00 |
| 30 min | `r3one@0.7` | 0 | 59.094 | 8.136 | 2.830 | 0.000 | 29.678 | 85.942 | 55.421 | 0.078 | 0.948 | 259.90 |
| 30 min | `today1` | 0 | 56.878 | 8.693 | 3.024 | 0.000 | 29.234 | 83.088 | 52.954 | 0.400 | 6.496 | 268.43 |

Null-noise spreads (`mixed / field`, max − min `single_obj` across seeds):
- `120 min` `r3one@0.0`: n=3, range 40.109–40.364, spread 0.255
- `120 min` `r3one@0.7`: n=2, range 84.548–84.712, spread 0.164
- `120 min` `today1`: n=2, range 79.503–81.104, spread 1.601
- `30 min` `r3one@0.0`: n=2, range 59.578–59.648, spread 0.070

#### `houses` #12 `about 6 K` (WARM=24, HOURS=48, refill_px=0.9075, refill_cop=2.257, pw=7.0, cw=3.0, need_kwh=4.429)

| Interval | Arm | Seed | Bill | End heat (kWh) | End heat credit | Comfort pen. | Comfort pull | 25 Dec single obj | single_sek | even_32 | Miss (kWh) | Over (K·h) | Cold (K·h) | Starts | CPU (s) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 120 min | `r3one@0.0` | 0 | 73.130 | -0.619 | -0.249 | 0.000 | 6.141 | 519.796 | 74.257 | 73.413 | 0.194 | 0.000 | 370.829 | 14 | 234.91 |
| 120 min | `r3one@0.0` | 1 | 71.816 | -1.217 | -0.489 | 0.000 | 6.249 | 512.387 | 73.198 | 72.371 | 0.190 | 0.000 | 369.363 | 15 | 228.26 |
| 120 min | `r3one@0.7` | 0 | 92.268 | 0.960 | 0.386 | 0.008 | 8.522 | 651.706 | 93.101 | 91.830 | 0.000 | 0.013 | 172.030 | 9 | 218.05 |
| 120 min | `top` | 0 | 86.360 | -0.339 | -0.136 | 0.000 | 9.973 | 615.443 | 87.920 | 86.514 | 0.000 | 0.000 | 64.612 | 22 | 161.02 |
| 30 min | `r3one@0.0` | 0 | 95.081 | -1.344 | -0.540 | 0.000 | 8.027 | 677.377 | 96.768 | 95.694 | 0.000 | 0.000 | 202.271 | 29 | 955.86 |
| 30 min | `r3one@0.0` | 1 | 93.462 | -1.838 | -0.739 | 0.000 | 8.102 | 667.508 | 95.358 | 94.300 | 0.000 | 0.000 | 206.313 | 17 | 908.48 |
| 30 min | `top` | 0 | 87.753 | -0.550 | -0.221 | 0.000 | 9.908 | 625.724 | 89.389 | 88.004 | 0.000 | 0.000 | 67.133 | 25 | 608.52 |

Null-noise spreads (`houses` #12 `about 6 K`, max − min across seeds):
- `120 min` `r3one@0.0`: n=2, obj spread 7.409, SEK spread 1.059
- `30 min` `r3one@0.0`: n=2, obj spread 9.869, SEK spread 1.410

### Golden claims (`tests/golden/claimed_drift.txt`, `claims-for: 11.3.1`)

- `config_flow`: float-free fixture re-recorded (9 leaves: `dhw_combi_tank_enabled`/`dhw_combi_tank_type` replaced by `combi_store` on `building.combi`, `_seed`, and `find_setting` options).
- `coord_all_features`, `coord_dhw`, `coord_grid_fee`, `coord_minimal`, `coord_pv_forecast_sensor`, `coord_two_zone`: 6 static leaves each (retired combi clause removed from `split_method` on the 6 accumulating energy/cost sensors).

### Verification suites

- `tests/features.py`: `ALL 6449 FEATURE CHECKS PASSED` (`rc=0`)
- `tests/features_surface.py`: `ALL 1381 FEATURE CHECKS (surface) PASSED` (`rc=0`, includes all 19 `R12-OWNER-COMBI-LAYERED` checks)
- `tests/features_model.py`: `ALL 731 FEATURE CHECKS (MODEL SEAM) PASSED` (`rc=0`)
- `tests/features_inputs.py`: `ALL 366 FEATURE CHECKS (inputs) PASSED` (`rc=0`)
- `tests/features_plan.py`: `ALL 495 FEATURE CHECKS (PLAN SEAM) PASSED` (`rc=0`, run prior to the 2-line `buffer_max_temp` cap on `dhw_hard_max_temp`/`dhw_cycle_temp` in `thermal_model.py:943,958`)
- `tests/doc_claims.py`: `ALL 484 checks PASSED` (`rc=0`)
- `tests/optimality.py`: `ALL 97 OPTIMALITY CHECKS PASSED` (`rc=0`)
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (5 lowered: `class_excess_loc` `15400 -> 15346`, `inherited_excess_loc` `768 -> 759`, `max_class_loc` `6626 -> 6625`, `methods_over_150` `11 -> 10`, `module_excess_loc` `19720 -> 19604`; 0 raised)
- `dev/audit/harnesses/features_freeze.py`: `tree_refusals == []`; `tests/features_frozen_budgets.json` lowered `lines` `105525 -> 105307` (`spans` and `seam_pins` unchanged; `budget_raise_gate.file_raises` returns `[]` base->head, `2` raises on laundering probe)
- `tests/entities.py`: `3398/3399` passed before lowering `tests/features_frozen_budgets.json` `lines` `105525 -> 105307`; the single failure (`null control (laundering)`) was verified directly after that edit (`has lines: True`, `has spans: True`). Full `tests/entities.py` was not re-run after that 1-line JSON edit.
- `tests/env_drift.py --all 60032bc8eb`: `NO UNCLAIMED DRIFT: 57 scenario(s) checked against 60032bc8eb`; `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes` (`rc=0`; `config_flow` re-recorded + 6 `coord_*` `split_method` drifts claimed; all 50 solver/physics scenarios byte-identical).

### Architecture score

`python3 tools/audit/archscore/score.py --diff 60032bc8eb`: `Architecture score: dS +0.0000 NULL` (`rc=0`).

## Head

7f355e5111fe1f40e06c43b1d713e81fc4824b9c

## Mutation proof

Run via `tools/audit/seat/mutant_run.py --probe --diff 60032bc8eb...HEAD` executing the 19-check `R12-OWNER-COMBI-LAYERED` block of `tests/features_surface.py` directly (`PROBE2_RC=0`):

```
PROOF custom_components/heatpump_optimizer/thermal_model.py:943 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:958 RETURN_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1200 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1208 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1229 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1235 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:2213 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/valve_store.py:212 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:2396 STMT_DEL: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:4108 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/optimizer.py:1954 CONST_SWAP: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit
```

## Null control

Non-combi installs without a combi store compared against `60032bc8ebd4111caea1bf870c59f3c9be7a737d`: `NULL_CONTROL=BYTE_IDENTICAL (16/16)` (`diff -u` empty across 16 lines). In `tests/env_drift.py --all 60032bc8eb`, all 50 solver/physics scenarios are byte-identical to `60032bc8eb`.

## Figures

python3 tools/audit/archscore/score.py --diff 60032bc8eb

## Red checks

none

## Forward-carry

- `custom_components/heatpump_optimizer/assistant.py` (probe check reads stored `combi_store` with one-entity-in-both-slots test; legacy setup history module absent on `60032bc8ebd4111caea1bf870c59f3c9be7a737d`, F13). Carry: R12-OWNER-ASSISTANT-GUIDE
- `custom_components/heatpump_optimizer/topology.py` (emitter conductance stay reads `one_store` once Part 0 lands, F12). Carry: R12-OWNER-EMITTER-CONDUCTANCE
- `custom_components/heatpump_optimizer/pump_arbiter.py` (`tank_between` updates `combi_tank_active` to `one_store` / `combi_store`, F7). Carry: R12-OWNER-CIRCULATION-PLANNING
- `www/heatpump-optimizer-card.js` (Part 2 SVG drawing with light/dark and desktop/mobile screenshots, and full 194-row external combi pre-merge gate with quiet-machine solve timing, F9). Carry: R12-OWNER-COMBI-LAYERED

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
