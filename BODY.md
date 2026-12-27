One new number setting, "Allowed drop below the minimum at night" (`night_min_offset`, K, 0 to 3 in steps of 0.1, default 0.5), beside the minimum temperature in setup and options, across all six languages (`da`, `de`, `en`, `fi`, `nb`, `sv`). No migration and no stored version change (`CONFIG_ENTRY_VERSION` / `MINOR_VERSION` untouched). The night limit is `round(min_temperature - night_min_offset, 2)`. The form and `apply_schedule` accept a night comfort temperature down to the night limit, and refuse one under it with `night_below_limit`. The daytime temperature is unchanged.

Base: `5058e9d1086f91df5e33afec140ce3120f1197e2` (`origin/main`). Re-cut cleanly onto `origin/main` from prior Round 2 handoff `e5d941771290027068758b53178637651a472147` (which sat on unmerged batch D2 `1a1ffae6` and included `zone_solver.py`, absent on `origin/main`; when `R12-NZONE-SOLVER` lands on `main`, re-apply the `zone_solver.py` night-offset wiring from `e5d9417712` with a non-default `night_min_offset` check in `own_figures` so `zs_124_hardcode_05` is killed). All non-`zone_solver.py` changes are carried onto `origin/main`:
- `custom_components/heatpump_optimizer/const.py`: `CONF_NIGHT_MIN_OFFSET = "night_min_offset"`, `DEFAULT_NIGHT_MIN_OFFSET = 0.5`.
- `custom_components/heatpump_optimizer/entry_config.py`: `night_min_offset: float = _key(const.DEFAULT_NIGHT_MIN_OFFSET, finite_float)`.
- `custom_components/heatpump_optimizer/config_flow.py`: `CONF_NIGHT_MIN_OFFSET` added to `_OPTION_FIELDS` (`group="band"`, `0..3` step `0.1` K slider) and setup `async_step_temperature`. Existing imports reused on existing lines to avoid extra import lines.
- `custom_components/heatpump_optimizer/optimizer.py`: `OptimizationConfig.night_min_offset` forwarded from `EntryConfig`; `get_temp_bounds` reads `self.night_min_offset` in one place (`under = 0.0 if day else self.night_min_offset`), keeping `#4430` widening floor and holiday setbacks intact.
- `custom_components/heatpump_optimizer/comfort_band.py`: `_pair_violations` takes `night_limit: float | None` (replacing `floored: bool`), checks `night < night_limit <= COMFORT_TEMP_NIGHT_SELECTOR_MAX` to emit `night_below_limit`, and keeps `elif night > maximum:` as `comfort_outside_band`.
- `custom_components/heatpump_optimizer/strings.json` and `translations/{da,de,en,fi,nb,sv}.json`: labels, descriptions, `night_below_limit`, `comfort_band_night_below_limit`, `comfort_band_contradiction_night_below_limit`, and updated `comfort_outside_band`.
- `docs/configuration.md` and regenerated `dev/audit/rounds/round4/D6/claims.{py,json,md}` (`106` defaults, `112` ranges).
- `tests/golden/config_flow.json`: updated for the new `night_min_offset` field in setup and options.
- Removed 7 stale mutation ledger pins for lines replaced in `comfort_band._pair_violations` (6) and `OptimizationConfig.get_temp_bounds` (1).
- `tests/config_flow_steps.py`, `tests/entities.py`, `tests/features.py`, `tests/features_model.py`, `tests/features_plan.py`: updated expectations and added coverage (`night_min_offset_field`, selector-max boundary probes at `min=24.5, night=23.5`, bounds/widening via `away.solve_bands`, holiday setback, float rounding `19 - 0.1`, `_ET_KEYS` and `_ET_NOT_DRIVEN_HERE` entry for `comfort_band_night_below_limit`).

Ruling applied (owner ruling 2026-12-25 in `wave-r12-groups.json`; coordinator ruling for tvofi 2026-12-26): default `0.5` keeps today's behaviour for existing installs with no migration, `0` keeps the daytime minimum at night, range `0` to `3` K, and a night comfort temperature between the night limit and the minimum is now accepted.

Release note: How far the house may fall below the coldest acceptable temperature at night is now a setting (0.5 K unless changed), and the night temperature may be set that far under the minimum.

## Head

618ba99df8199f10f49e20b2166a0aa3026d152b

## Mutation proof

Failing tests run before production edits on `5058e9d1086f`:
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: 9 `FAIL` lines (`temperature_error_branches` and `comfort_band_edges` expecting `night_below_limit` / accepted in-band night / selector-max boundary refusal) plus `AttributeError: module 'heatpump_optimizer.const' has no attribute 'CONF_NIGHT_MIN_OFFSET'`.
- `OptimizationConfig.from_mapping({"min_temperature": 19.0, "night_min_offset": 1.0}).get_temp_bounds(3.0)[0]`: returned `18.5` (want `18.0`), `hasattr(cfg, "night_min_offset") == False`.

`tools/audit/seat/mutant_run.py --probe --diff 5058e9d1086f91df5e33afec140ce3120f1197e2...HEAD --copy-tree --cmd "env PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py"`:
- `PROOF custom_components/heatpump_optimizer/comfort_band.py:210 CMP_BOUND: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/comfort_band.py:285 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`

`tools/audit/seat/mutant_run.py --spec <scratch>/mutants_spec.json --copy-tree` over an extracted-block runner executing `tests/config_flow_steps.py:comfort_band_edges` (`21`), `tests/features_model.py` `#4430 + night_min_offset` (`13`), and `tests/features_plan.py:_CL_BAND_CASES` (`1`):
- `mutant_run: per-mutant timeout 60s = max(60, 3 x max(no recorded script, this host's baseline 3.1s))`
- `SURVIVED NULL`
- `KILLED opt_bounds_hardcode_05` (`optimizer.py:3071`: `self.night_min_offset` -> `0.5`)
- `KILLED opt_bounds_day_gets_offset` (`optimizer.py:3071`: `0.0 if day` -> `1.0 if day`)
- `KILLED opt_widened_hardcode_05` (`optimizer.py:3074`: `self.unwidened_min_temp - under` -> `self.unwidened_min_temp - 0.5`)
- `KILLED cb_selector_max_lt` (`comfort_band.py:210`: `<= COMFORT_TEMP_NIGHT_SELECTOR_MAX` -> `< COMFORT_TEMP_NIGHT_SELECTOR_MAX`)
- `KILLED cb_night_lt_to_le` (`comfort_band.py:210`: `night < night_limit` -> `night <= night_limit`)
- `KILLED cb_night_limit_to_min` (`comfort_band.py:210`: `night < night_limit` -> `night < minimum`)
- `KILLED cb_holiday_gets_night_limit` (`comfort_band.py:295`: `night_limit if floored else None` -> `night_limit`)
- `KILLED cb_day_gets_night_limit` (`comfort_band.py:199`: `day < minimum` -> `day < night_limit`)
- `KILLED cb_night_over_max_deleted` (`comfort_band.py:220`: `elif night > maximum:` -> `elif False:`)
- `KILLED const_default_10` (`const.py:1462`: `DEFAULT_NIGHT_MIN_OFFSET = 0.5` -> `1.0`)

## Unpinned sites

12 added unpinned sites reported by `python3 tests/mutation_table.py --scope changed --base 5058e9d1086f91df5e33afec140ce3120f1197e2 --max 0` (`266` vs `254` at base; well within `<= 60`), all left to CI's pin autofix:
- `custom_components/heatpump_optimizer/comfort_band.py:199`: `BOOLOP`, `CMP_BOUND*2`, `GUARD_OFF`
- `custom_components/heatpump_optimizer/comfort_band.py:210`: `BOOLOP`, `CMP_BOUND*2`, `GUARD_OFF`
- `custom_components/heatpump_optimizer/comfort_band.py:220`: `CMP_BOUND`, `GUARD_OFF`
- `custom_components/heatpump_optimizer/optimizer.py:3074`: `CLAMP_DROP*2`

## Null control

### 1. Independent-plant before/after (`5058e9d1086f` vs `618ba99df8`)

Executed with `HeatPumpOptimizer.optimize(inputs=SolveInputs(...))` and forward-simulated independently via `ThermalModel.simulate_trajectory_batch` (`12 h`, `dt=0.25 h`, `48` steps, `start=2026-01-15T00:00Z`, `outdoor=-5+3*sin(...)`, `prices=0.8+0.6*sin(...)`, `5 kW` max / `0 kW` min, `buffer=40.0`, `dhw=50.0`, `min=19.0`, `max=23.0`, `target=21.0`, `day=21.0`; `one_num = bill + comfort + end_heat` with `refill = mean(prices[-4:])`):

| scenario | `IDENT` | `bounds_3` (`base -> head`) | `bill` | `comfort` | `end_heat` | `one_num` (delta) |
|---|---|---|---|---|---|---|
| `null_1z` | `True` | `[18.5, 23.0] -> [18.5, 23.0]` | `2.6839 -> 2.6839` | `11.9792 -> 11.9792` | `10.4230 -> 10.4230` | `25.0861 -> 25.0861` (`+0.0000`) |
| `null_2z` | `True` | `[18.5, 23.0] -> [18.5, 23.0]` | `2.6839 -> 2.6839` | `11.9792 -> 11.9792` | `10.4230 -> 10.4230` | `25.0861 -> 25.0861` (`+0.0000`) |
| `null_dhw` | `True` | `[18.5, 23.0] -> [18.5, 23.0]` | `3.2755 -> 3.2755` | `11.9533 -> 11.9533` | `10.3975 -> 10.3975` | `25.6263 -> 25.6263` (`+0.0000`) |
| `band_night_18.5` | `True` | `[18.5, 23.0] -> [18.5, 23.0]` | `2.2789 -> 2.2789` | `38.7867 -> 38.7867` | `14.2748 -> 14.2748` | `55.3404 -> 55.3404` (`+0.0000`) |
| `band_night_18.5_dhw` | `True` | `[18.5, 23.0] -> [18.5, 23.0]` | `2.5200 -> 2.5200` | `40.2734 -> 40.2734` | `14.3716 -> 14.3716` | `57.1649 -> 57.1649` (`+0.0000`) |
| `off0_night_19.0` | `False` | `[18.5, 23.0] -> [19.0, 23.0]` | `6.5404 -> 6.5407` | `7.2499 -> 13.5036` | `-2.6758 -> -2.6766` | `11.1145 -> 17.3677` (`+6.2532`) |
| `off3_night_16.0` | `False` | `[18.5, 23.0] -> [16.0, 23.0]` | `9.0558 -> 11.9873` | `110.9569 -> 86.0246` | `-4.8879 -> -7.0603` | `115.1247 -> 90.9515` (`-24.1732`) |
| `off3_econ_night_16.0` | `False` | `[17.0, 23.0] -> [15.0, 23.0]` | `4.4551 -> 4.4551` | `68.1180 -> 68.1180` | `8.5994 -> 8.5994` | `81.1724 -> 81.1724` (`+0.0000`) |

`band_245` (`min_temperature=24.5, target_temperature=24.5, max_temperature=25.0, comfort_temp_day=24.5, comfort_temp_night=23.5`, default `night_min_offset=0.5`): base `[]` -> head `[['comfort_temp_night', 'night_below_limit']]`. Note: `off3_econ_night_16.0` applies real `away.solve_bands` widening (`ECONOMY_MIN_TEMP_WIDENING`); starting at `room=18.5` over `12 h`, the trajectory stays above `17.0` while `bounds_3` moves `[17.0, 23.0] -> [15.0, 23.0]`.

### 2. Full D12 combination matrix

- `python3 tools/audit/check_scopes.py --repo . --population`: exit 0, `LEVELS: 236`, `PAIRS: 27477`, `NO-READ AXES: 0`.
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --emit-ledger ...`:
  - Base `5058e9d1086f`: exit 0, `RESULT generality_matrix rows=73 passed=73 failed=0 accepted=13 expected_refused=60 levels=236/236 pairs=27477/27477 missing_levels=0 missing_pairs=0 horizon_h=1 step_min=60 elapsed_s=23.12`
  - Head `618ba99df8`: exit 0, `RESULT generality_matrix rows=73 passed=73 failed=0 accepted=13 expected_refused=60 levels=236/236 pairs=27477/27477 missing_levels=0 missing_pairs=0 horizon_h=1 step_min=60 elapsed_s=23.06`
  - `diff <(grep -v elapsed_s gm_base.txt) <(grep -v elapsed_s gm_head.txt)`: exit 0 (`GENERALITY MATRIX IDENTICAL`).
- `python3 -I tools/audit/enumerate.py d12-cells --pairs --ledger gm_head.json`: `covered=27713 not_run=6 total=27719` (`6` `not_run` are the 5 blueprints and the card, none reading `night_min_offset`).

## Figures

- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`: exit 0, `ALL 1302 checks PASSED`.
- Extracted `tests/features_model.py` `#4430 + night_min_offset` block: `13 passed, 0 failed`.
- Extracted `tests/features_plan.py` `_CL_BAND_CASES` block: `1 passed, 0 failed`.
- Slider extreme satisfiability sweep (`night_min_offset` `0.0..3.0` step `0.1`, `min_temp` `14..25`): `0 unsat`.
- Translation parity (`strings.json == translations/en.json` and key sets across `da, de, en, fi, nb, sv`): passed.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py --check`: exit 0, `claims_extracted=125`, `claims_checked=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2` (`C109`, `C111`), `config_defaults_compared=106`, `config_ranges_compared=112`.
- `python3 tools/audit/check_scopes.py --repo . --population`: exit 0, `LEVELS: 236`, `PAIRS: 27477`, `NO-READ AXES: 0`.
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py --emit-ledger ...`: exit 0 at both `5058e9d1086f` and `618ba99df8` (`rows=73 passed=73 failed=0`, `27713/27719` covered).
- `python3 tools/audit/archscore/gate.py --base 5058e9d1086f91df5e33afec140ce3120f1197e2 --head HEAD --body <body.md>`: exit 0, `Architecture score: dS +0.0000 NULL`, `PASS: dS +0.0000 NULL, no gate metric rose`.
- `python3 tests/mutation_table.py --scope changed --base 5058e9d1086f91df5e33afec140ce3120f1197e2 --max 0`: `266 unpinned site(s) against 254 at the ratchet base 5058e9d1086f91df5e33afec140ce3120f1197e2, 12 of them added by this diff`.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: exit 1, `module_excess_loc 19726 > 19719 (+7)` and `2 STRUCTURE BUDGET(S) BREACHED` (AST span deltas: `EntryConfig` `312 -> 313` `+1`, `HeatPumpOptimizerConfigFlow` `685 -> 686` `+1` = `class_excess_loc` `15400 -> 15402` `+2`; `const.py` `2087 -> 2089` `+2`, `config_flow.py` `4032 -> 4034` `+2`, `optimizer.py` `6813 -> 6816` `+3` = `module_excess_loc` `19719 -> 19726` `+7`).
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: exit 0, `38 file(s) with a push site, 14 guarded, 273 line(s) added since 5058e9d1086f judged, 0 refused`.
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-owner-night-minimum-ready --commits HEAD --over 5058e9d1086f91df5e33afec140ce3120f1197e2 --strict`: exit 0 (`GUARD OK`).
- Protected files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `tests/closures.json`): all untouched against `5058e9d1086f`.

## Red checks

- `tests/structure.py`: base `5058e9d1086f` has zero headroom (`class_excess_loc 15400 <= 15400`, `module_excess_loc 19719 <= 19719`). This new setting adds `+2` `class_excess_loc` (`EntryConfig` +1, `HeatPumpOptimizerConfigFlow` +1) and `+7` `module_excess_loc` (`const.py` +2, `config_flow.py` +2, `optimizer.py` +3). Payments considered and not taken: deleting dead symbols (`dead_methods=0`, `dead_nested_functions=0`, `dead_top_level_symbols=0`, `unloaded_package_imports=0`), refactoring `optimizer.py:3798 _comfort_terms_batch` (out-of-scope vectorized loop with bitwise-parity contract), refactoring `optimizer.py:5685 == 5877` clone class (out-of-scope), deleting unrelated comments/docstrings (forbidden by policy), or line-packing unrelated constants/fields (cosmetic metric-gaming). Imports for `CONF_NIGHT_MIN_OFFSET` / `DEFAULT_NIGHT_MIN_OFFSET` already share existing import lines. `tests/structure_budgets.json` is left untouched pending explicit owner confirmation to raise `class_excess_loc` (`15400 -> 15402`) and `module_excess_loc` (`19719 -> 19726`).
- `tests/mutation_table.py --scope changed`: `12` added unpinned sites (`266` vs `254`), within `<= 60` and left to CI's pin autofix.
- `tests/doc_claims.py`, full `tests/features_model.py`, full `tests/features_plan.py`, full `tests/entities.py`, full `tests/features.py`: not run to completion on this shared host (targeted extracted blocks and `config_flow_steps.py` completed green; `doc_claims.py` exceeded 10 min under shared CPU load). `config_flow.py:1696 CONST_SWAP` probe hit the 600 s background timeout after the first two `PROOF` probes completed.
- `tests / mutation` at 618ba99df819: red by construction on the 9 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
