Fix review: blocked 45e02aa3495d45016b1629143de6ec5054f490c8 class-open: followed-plant harness re-plans at 3 h (not 30 min / 2 h) with DHW off and unsettled starts, M22 binds on valid narrow-window wood-coil installs at dt=0.25 h and moves the plan, and untouched matrix rows reach M03
pending-ci: gate

Round 1. Own diff read: `9e7ba119bd0eb19b2b76ecc0c2dbc0693f69d901..45e02aa3495d45016b1629143de6ec5054f490c8` (from detached worktrees at base and head). No bus nonce was given. This branch cannot merge before P08 (`9e7ba119bd`, blocked on `setup-worse` and `class-open` at `probe/pre-simplify-p08-9e7ba119-local`).

## Blocking

1. **class-open: followed-plant evidence uses the wrong re-plan interval (3 h), disables hot water, uses unsettled starts, and omits reached D12 rows.**
   - `dev/audit/harnesses/r12_simplify_p09.py` delegates followed runs to `r12_simplify_p08.followed`, which re-plans every 12 steps of 15 min = **3 hours** (`dev/audit/harnesses/r12_simplify_p08.py:84`, `for at in range(0, 96, 12):`), and `r12_simplify_p09.py:49` hard-codes `plan.power_schedule[:12]`. The product's default interval is **30 minutes** (`custom_components/heatpump_optimizer/const.py:1790`, `DEFAULT_OPTIMIZATION_INTERVAL = 30`, 2 steps), and the config form's maximum is **2 hours** (`custom_components/heatpump_optimizer/config_flow.py:1820`, `_number(10, 120, 5, 'min', slider=True)`, 8 steps). Under the owner's binding rule ("Another interval proves nothing"), none of the 39 followed-plant rows in `r12_simplify_p09.py` (nor the 18 two-floor rows) establishes no-setup-worse.
   - `r12_simplify_p08.py:80` forces `p.dhw_enabled = False` inside `followed()`, and `r12_simplify_p09.py:57` sets `hot=False` on every row. Because M03 removes `free_batch` from `_multi_start_minimize` (called by `_descend` on DHW solves as well as space-only solves), no followed plant ran with hot water on, with a combi store, or with a low supply ceiling (`pump_max_outlet_c`).
   - Initial states are fixed (`room=21.0, slab=22.0, upper=21.0, lower=21.0, buffer=35.0, dhw=48.0` in `r12_simplify_p08.py:58-60`) rather than settled. `r12_simplify_p09.py` mutates `opt.config.cycling_cost` and `opt.config.clamp_planned_levels` directly without asserting that the settings took effect (`start_price` is a property so it reads them, and `profiles.house` uses `min_temperature=17.0`, `heat_pump_max_power=6.0`, `dhw_daily_consumption=200.0` rather than the defaults `19.0`, `5.0`, `150.0`; `comfort_weight=5.0` and `price_weight=1.0` match defaults).
   - The combination matrix enters `one-speed pump, actuators, cooling, room sources, sensors, tariffs` as `"as today"` because no removed line reads them. M03 changes `_multi_start_minimize` on every solve including those configurations, and `tests/generality_matrix.py --all` checks only bounds and finite values, not plan/cost parity or followed plants.
   - Independent reviewer probe (single seed, settled start via 24 h steady pre-simulation, settings asserted read, base `9e7ba119bd` vs head `45e02aa349`, lower score is better; built for this review, not committed):
     - At **120 min (2 h)**: `clamped_one_mild_L10` `-96.9267` (3 starts) -> `-97.2261` (2 starts, d `-0.2994`); `one_out35_cold_nodhw_L10` `-117.4223` (4 starts) -> `-117.5340` (4 starts, d `-0.1117`); `floors_winter_cold_L105` `-56.3346` -> `-56.3346` (d `0.0000`).
     - At **30 min (default)**: `clamped_one_mild_L10` `-95.4702` (6 starts) -> `-95.5837` (6 starts, d `-0.1135`); `one_out35_cold_nodhw_L10` `-117.4173` (4 starts) -> `-117.4231` (5 starts, d `-0.0058`).
     These single-draw checks show no regression on those three rows, but do not cover multi-draw noise, DHW-on followed plants, combi, or the other matrix axes.
   Carry: R12-SIMPLIFY-P09

2. **class-open: M22 (`dhw_planner.py:865`) removes the wood-tank coil limit despite binding on form-supported narrow DHW windows at `dt = 0.25 h`, moving the plan, and weakens `tests/features_model.py:7612`.**
   - The body states `"wood tank at the form's smallest, 50 L | 15 solves | equal"` and calls the removed `tests/features_plan.py` check `"the coil credit at a one-hour step no install plans at"`.
   - `config_flow.py` allows `wood_tank_volume` down to `50 L` (line 1772) and `dhw_daily_consumption` up to `1500 L/day` (line 1736), and `dhw_schedule.parse_windows` accepts `"06:00-06:15"`, `"06:00-06:30"`, `"06:00-06:45"`, `"06:00-07:00"`, and `"06:00-08:00"`.
   - With `DHW_WOOD_COIL_EFFECTIVENESS = 0.5`, the single-step binding threshold at `dt = 0.25 h` is `wood_tank_thermal_mass * (setpoint - inlet) / (0.25 * 0.5)` (`20.88 kW` at 50 L, `41.76 kW` at 100 L for 55 C / 10 C inlet; `(setpoint - inlet)` cancels out of the comparison against draw rates). In our form-valid grid at `dt = 0.25 h`, **23 combinations bind**, including ordinary morning windows such as `50 L, 600 L/day, "06:00-07:00"` (`max_raw = 31.32 > 20.88 kW`), `50 L, 1000 L/day, "06:00-08:00"` (`32.62 > 20.88 kW`), `100 L, 1000 L/day, "06:00-07:00"` (`52.20 > 41.76 kW`), and `100 L, 1500 L/day, "06:00-08:00"` (`48.94 > 41.76 kW`). (`audit/r12-special-cases-a1`'s `coil-binds.log` only tested down to 100 L with the wide default windows.)
   - Full `optimize()` comparison (`two_zone=True`, `mixing_valve_mode="manual"`, `buffer_tank_volume=750`, `buffer_max_temperature=70`, `wood_tank_top_entity="sensor.wood_top"`, `dhw_wood_coil_enabled=True`, `dhw_coil_active=True` asserted):
     - Null control `50L_d400_15m_w55` (`max_raw=20.88 kW`, at threshold): base and head both `overcredit=0.000 kW`, `obj=101.4786`, `breach=0.0000`, `min_dhw=24.046`, `dhw_kwh=7.5846`.
     - `50L_d600_15m_w40` (`max_raw=31.32 kW`): base `overcredit=0.000 kW`, `obj=118.4405`, `dhw_kwh=14.6831` -> head `overcredit=3.480 kW`, `obj=117.9119`, `dhw_kwh=14.4543` (`breach=43452.1130`, `min_dhw=17.257` on both).
     - `50L_d1500_30m_w55` (`max_raw=78.30 kW`): base `overcredit=0.000 kW`, `obj=122.7892`, `dhw_kwh=16.6529` -> head `overcredit=28.710 kW`, `obj=122.7896`, `dhw_kwh=16.6539` (`breach=306267.9694`, `min_dhw=10.000` on both).
   - `tests/features_model.py:7612` changed `if _plan != _walk:` to `if (_plan != _walk) if _full else (_plan > _walk):`, which silences planner over-crediting (`_plan < _walk`) whenever the wood tank empties below `dhw_inlet_reference`.
   - Restore the `dhw_coil_debit` call in `dhw_planner.py:865` (2 lines), or prove no-setup-worse (including missed hot water) across these binding narrow-window installs in a followed plant at 30 min and 2 h.
   Carry: R12-SIMPLIFY-P09

## What P08's findings reach

- **P08 finding 1 (`setup-worse`, `floors_winter_cold` / `t_typ_cold` at loss 1.05 and 1.1):** M03 removes `free_batch` from `_multi_start_minimize`, which two-floor solves reach after `_with_continuation` (still running `held=False`). At 120 min with a settled start, `floors_winter_cold_L105` matched base identically (`-56.3346`, `breach=4.7459`, `starts=4`, `min_room=16.891`, d `0.0000`). P09 neither introduces nor repairs P08 finding 1.
  Carry: R12-SIMPLIFY-P08
- **P08 finding 2 (`class-open`, untouched D12 rows entered `"as today"` such as combi store with two floors direct slab, cooling, room sources, optional sensors):** Directly reaches P09 because M03 changes `_multi_start_minimize` on every solve, and P09 repeats `"as today"` for the same rows without followed-plant or plan-parity evidence.
  Carry: R12-SIMPLIFY-P08
- **P08 item 3 (`release-condition`, >30 s on `tank30_mixed3` / `tank30_mixed4`):** Unchanged here, still outside P09.
  Carry: R12-ONE-ENGINE-CPU

## REFUSAL file attribution

All 13 predicted reds in `REFUSAL` belong to the base (`9e7ba119bd`) or earlier commits; **0** are P09's own:

1. `governance / wave-script AGREEMENT UNMERGED: HEAD does not merge into 959b258ff49d` — inherited. Against current `origin/main` (`d8f38327b8`), `git merge-tree --write-tree` reports the exact same 42 conflicting paths at `9e7ba119bd` and `45e02aa349` (after merge drivers resolve `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`, and `tests/closures.json`).
   Carry: dismissed: inherited from base
2. `tests / closures UNDER-SCOPED custom_components/heatpump_optimizer/published_plan.py` (5 scripts: `tests/backtest.py`, `tests/edge.py`, `tests/optimality.py`, `tests/stress.py`, `tests/validate.py`) — inherited. P09 touches neither `published_plan.py` nor any `published_plan` import in `optimizer.py`.
   Carry: dismissed: inherited from base
3. 11 `ledger STALE PIN` lines (`fd_gradient.py`: 1, `pump_schedule.py`: 1, `thermal_model.py`: 9) — inherited. P09 touches none of those three files.
   Carry: dismissed: inherited from base
4. Warning (`483 unpinned site(s) the diff adds` against `ab7f45c2ad69`) — inherited from the stack base. P09's own unpinned added lines are `optimizer.py:1681, 5231, 5234` and `dhw_charges.py:447`.
   Carry: dismissed: inherited warning count

## Notes

3. Note: scope-omission: the judge's P09 entry (`b752a0e032:VERDICT.md:135` and line 89) also assigns one shortfall reading (`dhw_planner.hot_water_gaps` with `SHORTFALL_K`, noting 62 of 216 derated solves book no shortfall under the window floor). P09 neither implements nor defers it in the body.
   Carry: R12-SIMPLIFY-P09
4. Note: release-condition: the judge's P09 release condition (`b752a0e032:VERDICT.md:154`, "a branched solve: at most 37 descents") is not met; `wood_coil` ran 42 `_lbfgsb_run` calls on both base and head (`wood_two_tank` 22, `valve_storage` 16, `winter_two_zone_dhw` 18). Already above 37 at base because of P08's continuation, so not a block on P09's diff.
   Carry: dismissed: inherited from P08 continuation
5. Note: figure: `BODY.md` names `tests/features_cycle.py` and `tests/features_frozen_budgets.json` as conflicting with main; against `origin/main` (`d8f38327b8`), `git merge-tree --write-tree` reports 42 conflicting paths (identical at `9e7ba119bd` and `45e02aa349`, including `optimizer.py` and `dhw_charges.py`).
   Carry: R12-SIMPLIFY-P09
6. Note: mutation-ledger: of the 28 deleted ledger files in `45e02aa349`, 2 old lines still appear verbatim in `optimizer.py` (`if _coopt_due(arm, entry_wood):` now in `_optimize_with_dhw:5827` instead of `arm_through`; generic `return out` from removed `_padded`). Both original function anchors are gone, so deletion was valid.
   Carry: dismissed: original anchors gone
7. Note: m11-null: `_tighten_buffer_caps` (`optimizer.py:5231`) now calls `_padded_nonneg(result.dhw_power_schedule, schedule.size)` without `getattr(..., None) or ...`. On `OptimizationResult`, `dhw_power_schedule` defaults to `list` (never `None` or missing), and lines 5354 and 6586 already read it directly. On synthetic test doubles, `None` raises `IndexError` and a missing attribute raises `AttributeError` (four doubles were updated in `tests/features.py` and `tests/guard_pins.py`).
   Carry: dismissed: dataclass field always list
8. Note: m08-m01-retained: M08 and M01 stay untouched (neither `_committed_ends` nor `_plan_dhw_min_cost` is changed in the diff), matching the body's measured regressions. The orchestrator still holds the M08 bill-vs-hot-water trade decision.
   Carry: R12-SIMPLIFY-P09
9. Note: env-limits: `tests/structure.py` timed out under shared VM CPU load; `tools/pr/ci_predict.py --base 9e7ba119bd` was killed after reaching 70 % RAM (`hub_solve_writes`, matching the body); full `tests/features_surface.py` and `tests/features_model.py` mutant overlays timed out at 180 s under load, so mutation proof ran targeted checks in temp overlays instead.
   Carry: dismissed: environment load limit
10. Note: comms: `seat_comms.sh` was not pushed because dispatch instructions allow pushing only `refs/heads/probe/pre-simplify-p09-45e02aa3-local`.
    Carry: dismissed: single return ref rule

## Checked and sound

- Production diff is `+28 / -125` lines across 6 files (matches body): `dhw_charges.py` (+1/-20), `dhw_planner.py` (+3/-6), `duty_legs.py` (+7/-12), `lockstep.py` (+1/-35), `optimizer.py` (+15/-51), `valve_store.py` (+1/-1). No rule, constant, threshold, or flag is added; no special case introduced.
- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched.
- Removed names (`_Descents`, `run_in_order`, `evaluations_in_order`, `_turned`, `_SERVED_ROUNDS`, `_COP_COLUMNS`, `_cop_column`) have no remaining references in `custom_components/`, `tests/`, or `tools/`. `dhw_coil_debit` remains in `valve_store.py` for `thermal_model.py:4394`, as intended.
- `tests/features_surface.py` passed (`ALL 1320 FEATURE CHECKS (surface) PASSED`).
- `tests/env_drift.py --claims-only 9e7ba119bd0eb19b2b76ecc0c2dbc0693f69d901` passed (`ok`).
- M05b (`duty_legs.py:428`): across 24 scenarios (`winter_single_dhw`, `winter_two_zone_dhw`, `shoulder_two_zone`, `extreme_prices` x derate `0.0, 0.3, 0.5` x leg_min `10, 30`, `serves_duty_legs=True`, `clamp_planned_levels=True`), base `serve_solved` never ran more than 1 round (`[0]`, `[1]`, `[0, 1]`, or `[1, 1]`).
- M11 (`optimizer.py:5231`): `empty`, `zeros`, and `nonzero` match base identically; `short`, `neg`, and `long` no longer crash / clip negative entries.
- Active M22 wide-window check (`wood_tank_volume` 50 L and 100 L, `dhw_daily_consumption` 200/600/1500 L/day, `wood_temp` 15/25/35/55 C, default windows, `dhw_coil_active=True` asserted): 0 single-step diffs and all 6 solves identical between base and head (the binding case is narrow windows above).
- Targeted mutation proof in temporary package overlays (unmutated controls all passed): `duty_legs.py:428 RETURN_DEL` -> `TypeError`; `dhw_planner.py:865 CONST_SWAP` -> `AssertionError`; `optimizer.py:1681 RETURN_DEL` -> `TypeError`.

## Not run

`tests/structure.py` (timed out under load), `tools/pr/ci_predict.py` (killed at 70 % RAM), full `tests/features_model.py` / `tests/features_plan.py` / `tests/guard_pins.py`, `tests/env_drift.py --all`, `tests/optimality.py`, `tests/backtest.py`, `tests/generality_matrix.py --all`, `tools/audit/archscore/`, full gate, full mutation table, and red history. None would lift the two blocks above.
