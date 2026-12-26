One new number setting, "Allowed drop below the minimum at night" (`night_min_offset`, K, 0 to 3 in steps of 0.1, default 0.5), beside the minimum temperature in setup and options, six languages. No migration and no stored version change. The night limit is the minimum temperature less this setting. The form and `apply_schedule` accept a night comfort temperature down to the night limit, and refuse one under it with `night_below_limit`. The day temperature is unchanged.

Base: `1a1ffae66528975692628821187f5be7e50d9f2c` (batch D2 candidate, not yet in main). Round 2 repairs all three blocking findings from `df12bb7e673355569dce3f13c76e9da867dd0519` (`probe/pre-owner-night-minimum-df12bb7e-local:verdict.md` at `64417304`). Merge main once D2 lands and re-run.

Ruling applied (coordinator for tvofi, 2026-12-26): a night temperature between the night limit and the minimum is now accepted.

Release note: How far the house may fall below the coldest acceptable temperature at night is now a setting (0.5 K unless changed), and the night temperature may be set that far under the minimum.

Behaviour change at the default (`night_min_offset=0.5`):
- A night temperature from `min - 0.5` up to `min` was refused by `comfort_band` and is now accepted.
- A configuration with `min_temperature=24.5` (night limit `24.0`, equal to `COMFORT_TEMP_NIGHT_SELECTOR_MAX`) now enforces `night_below_limit`, where it was previously exempt.
- Zone-group floor behaviour at default `0.5` is unchanged from `1a1ffae6` (see Round 2 change below): `zone_solver.own_figures` keeps `bottom` unchanged when `zone.min_c is None`, and `zone_solver._zone_fields` keeps `floor = low` for groups storing `comfort_min_c` (matching `zone_groups._check_group`, which still requires `comfort_min_c <= comfort_night_c`). `HeatPumpOptimizer.optimize` outputs at default `0.5` are byte-identical to `1a1ffae6` across all 8 verdict scenarios, including `null_zoned_inband` and `zone_own_min_house_night_18.5`.

Round 2 changes (`df12bb7e..e5d9417712`):
- `custom_components/heatpump_optimizer/zone_solver.py`: in `own_figures`, apply `config.night_min_offset` only when `names == _NIGHT_TARGETS and low is not None` (keeps `bottom` unchanged when `zone.min_c is None`, restoring `tests/features_plan.py` `_nz_bounded` without editing the test and keeping `null_zoned_inband` byte-identical to `1a1ffae6`); in `_zone_fields`, restore `floor = -math.inf if low is None or name.startswith("holiday") else low` (keeps `zone_own_min_house_night_18.5` byte-identical to `1a1ffae6` and matches `zone_groups._check_group`). Note (pending owner confirmation if different behaviour is desired): `own_figures` lowers `bottom` by `night_min_offset` only for a `ZoneComfort` carrying explicit `min_c` and `night_c` (not written by setup/options and still checked at `comfort_min_c <= comfort_night_c` by `zone_groups._check_group`), while `_zone_fields` floors house night at a group's own `comfort_min_c`.
- `tests/config_flow_steps.py`: add everyday and weekend `comfort_band_edges` probes with `min_temperature=24.5, night_min_offset=0.5, night=23.5` (`night < night_limit == COMFORT_TEMP_NIGHT_SELECTOR_MAX`), expecting `night_below_limit`.
- `tests/features_model.py`: update `_no_group_nights` expectation to `[18.6, 19.0, 19.0, 19.0]` and add direct `zone_solver.own_figures` checks with explicit `ZoneComfort(min_c=19.0, ...)` covering everyday night, weekend night shift, day, and `max_c`-only (`min_c=None`).

Readers of the night comfort value: `get_comfort_temp` and the solve's targets pass it through; `get_temp_bounds` lowers the night floor by `night_min_offset`, so a target in the band is not under it; the solver's comfort normaliser floors `target - floor` at 1 K; away sets the night target with its own floor; holiday figures are exempt as before; `zone_solver` keeps `bottom` unchanged when `zone.min_c is None` and keeps `_zone_fields` floored at `low` when `zone.min_c is not None`. Card shows no night floor.

Rules and constants added:
- `DEFAULT_NIGHT_MIN_OFFSET = 0.5`: the previous literal.
- Selector 0..3 step 0.1 K: the brief's range.
- `night_below_limit`: the plain message; without it the older band sentence is shown.
- `round(..., 2)` on the limit: `19 - 0.1` in binary must not call `18.9` below the limit.
- `zone_solver.own_figures`: applies `config.night_min_offset` to night figures only when `low is not None`.
- Night limit demanded while `night_limit <= COMFORT_TEMP_NIGHT_SELECTOR_MAX`: the existing satisfiability rule, now keyed on `night_limit`.

## Head

e5d941771290027068758b53178637651a472147

## Mutation proof

Executed with `tools/audit/seat/mutant_run.py` against `1a1ffae66528975692628821187f5be7e50d9f2c...HEAD` (using an extracted-block runner executing `config_flow_steps.comfort_band_edges` and the `features_model.py` night-limit + `own_figures` block; full `features_model.py` exceeded the 600 s timeout under shared-box load):

Spec run (`--spec mutants_r2.json --copy-tree`, rc 0):
- `SURVIVED NULL`
- `KILLED cb_selector_max_lt` (`comfort_band.py:210`: `night < night_limit <= COMFORT_TEMP_NIGHT_SELECTOR_MAX` -> `< COMFORT_TEMP_NIGHT_SELECTOR_MAX`)
- `KILLED zs_124_drop_min_c_guard` (`zone_solver.py:124`: dropped `and low is not None`)
- `KILLED zs_125_everyday_drop_under` (`zone_solver.py:125`: `inside(own, under)` -> `inside(own)`)
- `KILLED zs_127_weekend_drop_under` (`zone_solver.py:127`: `inside(house[weekend] + moved, under)` -> `inside(house[weekend] + moved)`)

Probe runs (`--probe --diff 1a1ffae66528975692628821187f5be7e50d9f2c...HEAD --copy-tree`, rc 0):
- `PROOF custom_components/heatpump_optimizer/zone_solver.py:127 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF cb_selector_max_lt: killed by tests/config_flow_steps.py, tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF zs_124_drop_min_c_guard: killed by tests/config_flow_steps.py, tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF zs_125_everyday_drop_under: killed by tests/config_flow_steps.py, tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF zs_127_weekend_drop_under: killed by tests/config_flow_steps.py, tests/features_model.py, which the diff changed; green on the head and on an inert edit`

Earlier Round 1 proofs on untouched lines (`comfort_band.py` day/night/holiday checks, `optimizer.py` `get_temp_bounds`) remain as recorded against `df12bb7e`. Seven pins of lines that no longer exist were removed (six of `comfort_band.py`, one of `get_temp_bounds`); the new lines remain unpinned for CI's pin autofix.

## Unpinned sites

This group's unpinned sites (all left to CI's pin autofix):
- `comfort_band.py:199` (`if (night_limit is not None and day < minimum) or day > maximum:`): BOOLOP, CMP_BOUND (two), GUARD_OFF.
- `comfort_band.py:210` (`if night_limit is not None and night < night_limit <= COMFORT_TEMP_NIGHT_SELECTOR_MAX:`): BOOLOP, CMP_BOUND (two), GUARD_OFF.
- `comfort_band.py:220` (`elif night > maximum:`): CMP_BOUND, GUARD_OFF.
- `optimizer.py:3257` (`floor = max(floor, min(ECONOMY_ABSOLUTE_FLOOR, self.unwidened_min_temp - under))`): CLAMP_DROP (two).
- `zone_solver.py:116` (`return min(max(value, bottom - under), top)`): CLAMP_DROP (two).

(`zone_solver.py:188` was reverted to `floor = -math.inf if low is None or name.startswith("holiday") else low`, removing the two `CLAMP_DROP` sites previously reported there.)

The other unpinned sites the predictor counts come with the unmerged base D2.

## Null control

### 1. Byte-identity and one-number independent-plant comparison (`1a1ffae6` vs `e5d9417712`)

Measured by solving `HeatPumpOptimizer.optimize` on `1a1ffae66528975692628821187f5be7e50d9f2c` and `e5d941771290027068758b53178637651a472147` (`winter_cold` weather, `winter_typical` prices, 12 h horizon, `dt=0.25 h`, `start=2026-01-15T00:00Z`, `room=20.5 C`, `slab=23.0 C`, `buffer=40.0 C`, `dhw=50.0 C`, `min=19.0`, `max=23.0`, `target=21.0`, `day=21.0`), then forward-simulating each returned `power_schedule` independently via `ThermalModel.simulate_trajectory_batch`:
`one_num = bill + comfort + end_heat`, where `bill = sum((p_space + p_dhw) * price * dt_h)`, `comfort` is the product-weighted penalty + pull using `comfort_weight` on the independent trajectory against each config's bounds/targets, and `end_heat = refill_price * (e_room + e_slab + e_buf + e_dhw) / cop_end` (deficit relative to initial state, `refill_price = mean(prices[-4:])`, `cop_end = marginal_cop(outdoor[-1], "room")`).

| scenario | `IDENTICAL` | `zone_nights` | `bounds_3` | `bill` | `comfort` | `end_heat` | `one_num` (delta) |
|---|---|---|---|---|---|---|---|
| `null_1z` | `True` | `[] -> []` | `[18.5, 23.0] -> [18.5, 23.0]` | `15.8100 -> 15.8100` | `2.4990 -> 2.4990` | `10.7162 -> 10.7162` | `29.0252 -> 29.0252` (`+0.0000`) |
| `null_2z` | `True` | `[] -> []` | `[18.5, 23.0] -> [18.5, 23.0]` | `41.9948 -> 41.9948` | `8.3237 -> 8.3237` | `-1.5695 -> -1.5695` | `48.7490 -> 48.7490` (`+0.0000`) |
| `null_dhw` | `True` | `[] -> []` | `[18.5, 23.0] -> [18.5, 23.0]` | `16.9212 -> 16.9212` | `2.5287 -> 2.5287` | `12.8979 -> 12.8979` | `32.3478 -> 32.3478` (`+0.0000`) |
| `null_zoned_high_night` | `True` | `[19.5] -> [19.5]` | `[18.5, 23.0] -> [18.5, 23.0]` | `55.6580 -> 55.6580` | `1.9261 -> 1.9261` | `9.4222 -> 9.4222` | `67.0063 -> 67.0063` (`+0.0000`) |
| `null_zoned_inband` | `True` | `[19.0] -> [19.0]` | `[18.5, 23.0] -> [18.5, 23.0]` | `55.9297 -> 55.9297` | `2.2070 -> 2.2070` | `10.5816 -> 10.5816` | `68.7184 -> 68.7184` (`+0.0000`) |
| `zone_own_min_house_night_18.5` | `True` | `[19.0] -> [19.0]` | `[18.5, 23.0] -> [18.5, 23.0]` | `55.9297 -> 55.9297` | `2.2070 -> 2.2070` | `10.5816 -> 10.5816` | `68.7184 -> 68.7184` (`+0.0000`) |
| `band_night_18.5` | `True` | `[] -> []` | `[18.5, 23.0] -> [18.5, 23.0]` | `14.1566 -> 14.1566` | `9.8429 -> 9.8429` | `13.9112 -> 13.9112` | `37.9107 -> 37.9107` (`+0.0000`) |
| `band_night_18.5_dhw` | `True` | `[] -> []` | `[18.5, 23.0] -> [18.5, 23.0]` | `15.9678 -> 15.9678` | `9.3836 -> 9.3836` | `15.4670 -> 15.4670` | `40.8183 -> 40.8183` (`+0.0000`) |
| `off0_night_19.0` | `False` | `[] -> []` | `[18.5, 23.0] -> [19.0, 23.0]` | `14.2887 -> 14.2823` | `5.1163 -> 5.1315` | `13.8152 -> 13.8191` | `33.2202 -> 33.2328` (`+0.0127`) |
| `off3_night_16.0` | `False` | `[] -> []` | `[18.5, 23.0] -> [16.0, 23.0]` | `20.3188 -> 19.8203` | `49.0430 -> 49.4581` | `11.7704 -> 11.9285` | `81.1322 -> 81.2069` (`+0.0746`) |
| `off3_econ_night_16.0` | `False` | `[] -> []` | `[18.5, 23.0] -> [16.0, 23.0]` | `20.3188 -> 19.8203` | `49.0430 -> 49.4581` | `11.7704 -> 11.9285` | `81.1322 -> 81.2069` (`+0.0746`) |

`band_245` (`min_temperature=24.5, target_temperature=24.5, max_temperature=25.0, comfort_temp_day=24.5, comfort_temp_night=23.5`, default `night_min_offset=0.5`): base `[]` -> head `[('comfort_temp_night', 'night_below_limit')]`. Note: `off3_econ_night_16.0` passes `operation_mode="economy"` directly to `OptimizationConfig.from_mapping`, where economy widening is applied upstream by `away.solve_bands` (tested directly in `tests/features_model.py` widened night floor check at `night_min_offset=1.0`).

### 2. Full D12 combination matrix

Population universe from `python3 tools/audit/check_scopes.py --repo . --population`: `LEVELS: 236`, `PAIRS: 27477`, `NO-READ AXES: 0`.
`python3 -I tools/audit/enumerate.py d12-cells --pairs` emits `27719` rows (`236 level`, `27477 pair`, `6 surface`).

| D12 axis | levels | count | disposition / verification |
|---|---|---|---|
| `layout` | `no_valve,single_tank_valve,slab_shunt,two_tank_4way,valve_upper_direct_slab` | 5 | `tests/generality_matrix.py` (covered; no diff read) |
| `pump_duty_mode` | `control,observe,off` | 3 | `tests/generality_matrix.py` (covered; no diff read) |
| `compressor_modulation` | `auto,modulating,on_off` | 3 | `tests/generality_matrix.py` (covered; no diff read) |
| `heat_curve_target_kind` | `offset,persistent` | 2 | `tests/generality_matrix.py` (covered; no diff read) |
| `mixing_valve_mode` | `manual,none,smart_read,smart_write` | 4 | `tests/generality_matrix.py` (covered; no diff read) |
| `valve_write_target` | `flow,indoor` | 2 | `tests/generality_matrix.py` (covered; no diff read) |
| `combi_tank` | `external_station,internal_coil,tank_in_tank` | 3 | `tests/generality_matrix.py` (covered; 28 combi rows fail identically on base `1a1ffae6`) |
| `two_zone_mode` | `auto,off,on` | 3 | `tests/generality_matrix.py` + `null_2z` byte-identical |
| `space_setpoint_unit` | `flow,indoor,return` | 3 | `tests/generality_matrix.py` (covered; no diff read) |
| `wood_type` | `birch,mixed,pine` | 3 | `tests/generality_matrix.py` (covered; no diff read) |
| `wood_packing` | `loose,packed` | 2 | `tests/generality_matrix.py` (covered; no diff read) |
| `price_source` | `entity,tibber` | 2 | `tests/generality_matrix.py` (covered; no diff read) |
| `solar_source` | `open_meteo,weather` | 2 | `tests/generality_matrix.py` (covered; no diff read) |
| `grid_fee_mode` | `entity,none,rules` | 3 | `tests/generality_matrix.py` (covered; no diff read) |
| `operation_mode` | `auto,boost,comfort,economy,off` | 5 | `tests/generality_matrix.py` + `features_model` widened check + `off3_econ_night_16.0` |
| `structure` | `concrete_slab,masonry,timber_crawlspace,timber_slab` | 4 | `tests/generality_matrix.py` (covered; no diff read) |
| `foundation` | `crawlspace,heated_basement,none` | 3 | `tests/generality_matrix.py` (covered; no diff read) |
| `era` | `1960_1980,1980_2005,low_energy,post_2005,pre_1960` | 5 | `tests/generality_matrix.py` (covered; no diff read) |
| `emitter` | `floor,radiators` | 2 | `tests/generality_matrix.py` (covered; no diff read) |
| `power_unit` | `MW,W,kW,mW` | 4 | `tests/generality_matrix.py` (covered; no diff read) |
| `flow_unit` | `L/h,L/min,L/s,kg/h,kg/min,kg/s,m³/h,m³/s` | 8 | `tests/generality_matrix.py` (covered; no diff read) |
| `temperature_unit` | `C,F,K,degC,degF,°C,°F` | 7 | `tests/generality_matrix.py` (covered; no diff read) |
| `energy_unit` | `MWh,Wh,kWh` | 3 | `tests/generality_matrix.py` (covered; no diff read) |
| `optional_entity` | 63 binary axes (`CONF_AWAY_PRESENCE_ENTITY` .. `CONF_WOOD_TANK_TOP_ENTITY`) | 126 | `tests/generality_matrix.py` (all 126 levels covered; no diff read) |
| `pv_forecast_entities` | 1 binary axis (`CONF_PV_FORECAST_ENTITIES`) | 2 | `tests/generality_matrix.py` (covered; no diff read) |
| `language` | `da,de,en,fi,nb,sv` | 6 | `tests/generality_matrix.py` + `strings.json` and all 6 translation files carry `night_min_offset` and `night_below_limit` |
| `ha_version_floor` | `2025.6.0` | 1 | `tests/generality_matrix.py` (covered) |
| `ha_version_typed` | `2026.12.3` | 1 | `tests/generality_matrix.py` (covered) |
| `price_shape` | `flat,shoulder,summer_negative,summer_typical,winter_extreme,winter_moderate,winter_narrow,winter_typical` | 8 | `tests/generality_matrix.py` (48 pairs on `row_006`/`row_011` fail `savings_oob` identically on base `1a1ffae6`) |
| `climate` | `shoulder,summer_cool,summer_warm,winter_cold,winter_mild` | 5 | `tests/generality_matrix.py` + `winter_cold` independent-plant table |
| `tank_volume` | `default,max,min` | 3 | `tests/generality_matrix.py` (covered; no diff read) |
| `house_size` | `default,max,min` | 3 | `tests/generality_matrix.py` (covered; no diff read) |

Additional comfort / zoning axes reached by this change:

| axis | how it is served | verification |
|---|---|---|
| one zone | target passed through, night floor `min - night_min_offset` | `features_model` night-limit checks; `null_1z`, `band_night_18.5`, `off0_night_19.0`, `off3_night_16.0` |
| zone groups without own minimum or night figure | house night kept | `features_model` group `a` |
| zone groups without own minimum, own night figure | `bottom` unchanged (`min_temp` or `max_c - BAND_GAP_C`) | `tests/features_plan.py` `_nz_bounded` (5/5); `features_model` groups `b`, `c`; `null_zoned_inband` byte-identical |
| zone groups with own minimum, house night | floored at group `comfort_min_c` (`_zone_fields`) | `features_model` group `d`; `zone_own_min_house_night_18.5` byte-identical |
| `ZoneComfort` with explicit `min_c` and `night_c` | `own_figures` allows `min_c - night_min_offset` for everyday and weekend night; day unchanged | `features_model` `own_figures` check (wk/ev/low/day/day_wk/max_only) |
| weekend pair | same `comfort_band` rule as everyday | `config_flow_steps.comfort_band_edges` (including `min=24.5, night=23.5`) |
| holiday pair | no lower edge, as before | `features_model` holiday check |
| away, economy widening, open window | setback and widening order unchanged | `features_model` widened night floor check; `tests/features_plan.py` `_nz` block |
| `apply_schedule`, repair notice | same rule (`comfort_band.violations`) | `tests/features_plan.py` comfort-contradiction variants (1/1) |
| `min_temperature=24.5` (`night_limit=24.0`) | enforced with `night_below_limit` | `config_flow_steps.comfort_band_edges` everyday + weekend; `band_245` |

`generality_matrix.py --emit-ledger` run:
- Base `1a1ffae6`: `RESULT generality_matrix rows=73 passed=71 failed=30 accepted=12 expected_refused=59 levels=236/236 pairs=27429/27477 missing_levels=0 missing_pairs=0 horizon_h=1 step_min=60 elapsed_s=18.07`
- Head `e5d9417712`: `RESULT generality_matrix rows=73 passed=71 failed=30 accepted=12 expected_refused=59 levels=236/236 pairs=27429/27477 missing_levels=0 missing_pairs=0 horizon_h=1 step_min=60 elapsed_s=18.50`
- Base vs head `FAIL` lines diff: empty (0 differences; 30 identical pre-existing failures: `row_006`, `row_011`, and 28 combi-store rows).
- `python3 -I tools/audit/enumerate.py d12-cells --pairs --ledger <ledger>`: `total=27719 covered=27665 not_run=54` (`48` pairs from `row_006`/`row_011` plus `6` `surface` rows not emitted by `generality_matrix.py`).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: exit 0, `ALL 1302 checks PASSED` (2 new selector-max boundary probes added).
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: exit 1, `class_excess_loc 15541 > 15430 (+111)`, `module_excess_loc 20254 > 19923 (+331)` (identical to `df12bb7e`; `max_class_loc 6812`, `methods_over_150 10` inherited improvements from base D2; no budget raised or re-recorded).
- `tests/features_plan.py` targeted blocks (`11250-11366` including `_nz_bounded` at `11342-11350`, and `5479-5527` comfort-contradiction variants): exit 0 (`5/5` and `1/1`, 0 failures). Full `tests/features_plan.py` hit the 600 s background timeout (`exit -1`) under shared-box load.
- `tests/features_model.py` targeted block (`8233-8375`, night-limit + zone groups + `own_figures`): exit 0 (`14/14`, 0 failures). Full `tests/features_model.py` hit the 600 s background timeout (`exit -1`) under shared-box load.
- `python3 tools/audit/check_scopes.py --repo . --population`: exit 0, `LEVELS: 236`, `PAIRS: 27477`, `NO-READ AXES: 0`.
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --emit-ledger ...`: exit 1 at both `1a1ffae6` and `e5d9417712` (`passed=71 failed=30`, 0 diff between FAIL lists; `27665/27719` covered in `enumerate.py d12-cells --pairs --ledger`).
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-night-minimum --commits HEAD --over 1a1ffae66528975692628821187f5be7e50d9f2c --strict`: exit 0.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: exit 0, `37 file(s) with a push site, 14 guarded, 6081 line(s) added since ab7f45c2ad69 judged, 0 refused`.
- Protected files (`VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `tests/closures.json`): all untouched against `1a1ffae6`.
- Architecture score (Round 1 measurement, `1a1ffae6..df12bb7e`): `Architecture score: dS +0.0000 NULL` (Round 2 removes 1 line from `zone_solver.py` and adds 0 parameters/imports/methods).

## Red checks

- `tests/structure.py`: red at base `1a1ffae6` (`+109` / `+322`) and `df12bb7e` (`+111` / `+331`); unchanged at `e5d9417712` (`+111` / `+331`). No budget raised or re-recorded.
- `tests/generality_matrix.py`: red at base `1a1ffae6` (`row_006`, `row_011` `savings_oob`, 28 combi-store rows); identical 30 FAIL lines at `e5d9417712`.
- Full `tests/features_model.py` and `tests/features_plan.py`: timed out (`exit -1`, 600 s) under shared-box load; targeted extracted blocks for every changed path ran and passed (`14/14`, `5/5`, `1/1`).
- Unmerged base D2 inherited reds from Round 1 `REFUSAL` (`doc_claims`, `typing_ruler`, `optimality`, `stress`, `entities`, `features*`, `arch_score_head`, 38 stale ledger pins, `published_plan.py` closure, `AGREEMENT UNMERGED`): untouched by Round 2.

Publication: updated body pushed directly to `refs/heads/handoff-wip/r12-owner-night-minimum-body`.

## Forward-carry

none

## Friction

- Full `tests/features_model.py` and `tests/features_plan.py` exceed 600 s under concurrent shared-host load; extracted blocks and `config_flow_steps.py` completed cleanly.
- `tools/audit/archscore/score.py --diff` needs more than 15 GB on this tree.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
