# Design: `R12-SEAM-solver-objective`

- **Size / lane / seam**: L, `CORE`, `solver` (~70–100 net production LOC across 2 modules; test/translation churn separate). **Predecessors (`after`)**: `[]`.
- **Refs read**: `origin/main` `8178ae9f36`, `handoff/audit-r12-roster` `c54792d325`, `plan/r12` `dd41518ab8` (`ADR-R12-029`, `ADR-R12-033`), `handoff/r12-finder-cut` `1653a5e63b` (`INTAKE.json`, `REVERIFY.tsv`), finder baseline `20d2f3a9e5`.
- **Sibling handoffs & open designs inspected**: `handoff/r12-seam-solver-publish` `b77631ceeb`, `handoff/r12-seam-plant-shape` `190e4f21ed`, `design/R12-NZONE-PHYSICS` `bec77df6cb` (approved at `design-verdict/R12-NZONE-PHYSICS` `f1b5c90205`).
- **Issues (8 member + 3 roll-up)**: `#4450` (`D17-k2-5`), `#4451` (`D17-k2-6`), `#4570` (`D14-k2-C2`), `#4586` (`D12-k2-3`), `#4590` (`D9-k1-1`), `#4658` (`D2-k3-2`), `#4690` (`D7-k1-36`), `#4713` (`D0-k1-1`, `D0-k2-1`); roll-ups `#3785` (`R11-P4`), `#4766` (`R12-P4`: `#4570`, `#4713`), `#4770` (`R12-N12-objective-shape`: `#4450`, `#4451`).
- **Precondition**: each member finding is conditional on `REVERIFY.tsv` at `8178ae9f36`; a `NOT-REPRODUCED` reading closes that finding with its measured value instead of editing code. No production code is modified on this ref.

## 1. Owning seam

| Concern | Owner (edits here) | Callers / mirrors (read only or text sync) |
|---|---|---|
| Grid-draw combination (`#4690`) | `custom_components/heatpump_optimizer/optimizer.py` (`_shipped_and_received`, `_combined_draw`) | `_build_result`, `objective`, `objective_batch`; `_walk_inputs` and `_optimize_space_only` keep indexing `[2]` |
| Ceiling & setback comfort terms (`#4450`, `#4451`) | `custom_components/heatpump_optimizer/optimizer.py` (`HeatPumpOptimizer._comfort_terms_batch`, `_build_comfort_bounds`) | `_comfort_terms` delegates to `_comfort_terms_batch`; `custom_components/heatpump_optimizer/strings.json` (roster wrote `strings.js`) + `custom_components/heatpump_optimizer/translations/{da,de,en,fi,nb,sv}.json` + `docs/configuration.md` |
| Unactuated valve hold gate (`#4586`) | `custom_components/heatpump_optimizer/thermal_model.py` (`ThermalParameters.valve_write_configured`, parsed in `from_config`) | `optimizer.py` (`HeatPumpOptimizer.optimize` hold-candidate gate reads `self.model.params.valve_write_configured`); mirrors `wood_tank_configured` |
| Refill valuation (`#4658`) | `custom_components/heatpump_optimizer/optimizer.py` (`_refill_price`, `_effective_refill_price`, `_terminal_cost`, `_deferred_energy_cost`) | `_terminal_row_cost` keeps its 5-arg signature and per-row Neumaier `sum` |
| Priced duty-switch re-descents (`#4590`) | `custom_components/heatpump_optimizer/optimizer.py` (`_lowest_arm`, `_relaxed_plans`, `HeatPumpOptimizer._solve_space`) | `coordinator.py` auxiliary solves are **not** in this group's `hot_files` (carried) |
| DHW solve certificate & two-zone seeds (`#4570`, `#4713`) | `tests/optimality.py` (`_CERT_CELLS`, `_cert_inputs`, DHW capture); `optimizer.py` (`_space_only_starts`, `_dhw_space_starts`) only if a candidate family passes all gates | `_CERT_CLAIMS` records any refused gap alongside `#1293`/`#1294` |

`tests/seam_map.json` maps `HeatPumpOptimizerCoordinator` methods (`_command_valve_target: core`, `_maybe_refresh_price_tile: fetch`, `_maybe_run_fuse_advisor: grid`); none of those methods change here, so `tests/seam_map.json` stays byte-identical. `custom_components/heatpump_optimizer/config_flow.py` and `coordinator.py` are out of scope (single-owner rule; carries in §6).

## 2. Shape, data flow, and invariants

```mermaid
sequenceDiagram
    participant TM as thermal_model.ThermalParameters
    participant OPT as optimizer.HeatPumpOptimizer
    participant ARM as optimizer._lowest_arm
    participant SP as optimizer._solve_space / _relaxed_plans
    participant SR as optimizer._shipped_and_received
    participant CT as optimizer._comfort_terms_batch / _terminal_cost
    TM->>OPT: from_config() sets mixing_valve_mode + valve_write_configured
    OPT->>OPT: _build_comfort_bounds() emits targets, bounds, setback_mask
    OPT->>ARM: branch=True (priced stops, no pins/repair)
    ARM->>SP: _OFF, _BOTH, _OPERAND, _UNPRICED sharing per-call rp_cache
    SP->>SR: returns (space, dhw, received, combined, drawn)
    SR->>CT: combined -> starts/cap/switch; drawn -> energy; setback_mask -> comfort
    OPT->>OPT: hold-candidate gate checks MODE_SMART_WRITE and valve_write_configured
    OPT->>OPT: _build_result() uses _combined_draw(); _deferred_energy_cost() shares _effective_refill_price()
```

### Per-finding contract

1. **`#4690` (`D7-k1-36`) — Single grid-draw rule**:
   - Add pure helper `_combined_draw(space: np.ndarray, dhw: np.ndarray | None) -> np.ndarray` returning `space if dhw is None else space + dhw`.
   - Extend `_shipped_and_received(opt, space, dhw, avail, descent=None)` (`optimizer.py:339`) to return 5-tuple `(space, dhw, received, combined, drawn)` with `combined = _combined_draw(space, dhw)` and `drawn = combined if received is space else received + (0.0 if dhw is None else dhw)` (exact IEEE op order from `refs/heads/r12pre/find/D7-k1:harnesses/a6/m7_p2_grid_draw.patch`).
   - Update `objective` (`optimizer.py:5636`), `objective_batch` (`optimizer.py:5702`), and `_build_result` (`optimizer.py:4223`, `total_power = _combined_draw(space_power, dhw_power)`).
   - **Invariant**: `objective` and `objective_batch` remain row-for-row bit-identical; `[2]` stays `received`.

2. **`#4450` (`D17-k2-5`) — Symmetric ceiling pricing**:
   - In `_comfort_terms_batch` (`optimizer.py:3825`):
     - Single-zone (`optimizer.py:3877`): `overshoot` changes from `row_sums(overshoot ** 2) * 5.0` to `row_sums(overshoot ** 2) * 10.0 + row_sums(overshoot) * _COMFORT_FLOOR_L1`.
     - Two-zone (`optimizer.py:3856`): `overshoot_u`/`overshoot_l` quadratic multiplier changes `5.0 -> 10.0`, plus `weight * (row_sums(overshoot_u) + row_sums(overshoot_l)) * (_COMFORT_FLOOR_L1 * self._floor_l1_scale)`.
   - Update `strings.json` (`:63`, `:936`), synced `translations/*.json`, and `docs/configuration.md` (`:190`) to clarify that `max_temperature` matches `min_temperature`'s exact penalty (still finite at extreme negative prices with low `comfort_weight`).
   - **Invariant**: when `overshoot == 0`, penalty is bit-identical to baseline (`+0.0`); `_comfort_terms_batch` keeps zero per-row Python loops (`#948`).

3. **`#4451` (`D17-k2-6`) — Edge-aware one-sided pull in setback periods**:
   - In `_build_comfort_bounds` (`optimizer.py:5083`), build `setback_mask: np.ndarray` (bool `[n_steps]`) where step `i` is `True` iff `comfort_targets[i] < day` using `day, night, start, end = self.config._comfort_pair(when)` (covers weekday, weekend, and holiday boundaries uniformly). Thread via optional `_Horizon.setback_mask: np.ndarray | None = None` into `_solve_objectives`.
   - Extend `_comfort_terms_batch` with trailing optional `setback_mask: np.ndarray | None = None` (default `None` preserves existing 7-arg test callers). In both single-zone and two-zone branches, replace `dev` with `np.where(setback_mask, np.minimum(dev, 0.0), dev)` when `setback_mask is not None`.
   - Align `strings.json` (`:137`, `:1287`, `:2127`) and `docs/configuration.md` (`:262`) only if residual sag at `comfort_weight=5` differs from the wording.
   - **Invariant**: when `comfort_temp_night >= comfort_temp_day` (no setback), `setback_mask` is all-`False` (or `None`) and output is bit-identical to baseline; daytime overheat (`setback_mask == False`) keeps the two-sided pull.

4. **`#4586` (`D12-k2-3`) — Valve hold requires a configured write entity**:
   - Add `valve_write_configured: bool = False` on `ThermalParameters` (`thermal_model.py:227` area); in `ThermalParameters.from_config` (`thermal_model.py:1079`), set `values["valve_write_configured"] = bool(config.get(const.CONF_MIXING_VALVE_WRITE_ENTITY))` (fail-closed default, matching `wood_tank_configured` at `thermal_model.py:1106`).
   - Do **not** overwrite `values["mixing_valve_mode"]`: keeping `MODE_SMART_WRITE` preserves `setup_slots.slot_driven` (`topology.py:1087`) so Process View still displays the missing `mixing_valve_write_entity` slot, keeps `coordinator.py:8008` truthful, keeps `coordinator.py:7576` logging the missing entity, and avoids offering the manual card action (`www/heatpump-optimizer-card.js:14000`).
   - Gate `optimizer.py:4961` on `self.model.params.mixing_valve_mode == mixing_valve.MODE_SMART_WRITE and self.model.params.valve_write_configured`.
   - **Invariant**: `smart_write` with no write entity adopts 0 hold steps and issues 0 writes; with a write entity it behaves identically to baseline.

5. **`#4658` (`D2-k3-2`) — Deferral-aware refill price**:
   - Keep `_refill_price(prices)` as the deferred floor (`_REFILL_PRICE_QUANTILE = 0.25`). Add pure `_effective_refill_price(prices, p_deferred, p_immediate, margin_k, margin_scale_k)` interpolating linearly between `p_immediate` (at `margin_k <= 0`) and `p_deferred` (at `margin_k >= margin_scale_k`), where `margin_k = max(0.0, room_end - tail_floor)` (`min(upper_end, lower_end) - tail_floor` for two-zone), `tail_floor = temp_min_bounds[-1]`, and `margin_scale_k` is derived from house cooling rate over `_REFILL_PRICE_QUANTILE * n_steps * dt_hours` (no magic constant).
   - Precompute `(p_deferred, p_immediate)` once per `_terminal_cost` build (zero `np.percentile` calls inside `row_cost`). Calibrate `p_immediate` over all 39 `winter_cold` non-flat golden cells in `terminal_credit.py` (compare horizon `p50` vs `mean(prices)` so median slab warm `dT/dV` moves from `~0.69` into `[0.85, 1.15]` without pushing cells materially above `1.25`). Pass the per-plan scalar `refill_price` into `row_cost` / `_terminal_row_cost` (signature preserved, Neumaier `sum` preserved).
   - `_deferred_energy_cost` (`optimizer.py:6377`) calls the same `_effective_refill_price` using `optimized_end` once per settlement so `baseline_end == optimized_end` remains `0.0` and `_terminal_cost` / `_deferred_energy_cost` share one rule.
   - **Invariant**: on `flat_prices` (`p_immediate == p_deferred`) and `wide_band` (`margin_k >= margin_scale_k`; measured `4.90 K` against `winter_single_no_dhw`'s `0.06 K` and `building_preset`'s `0.95 K`), `refill_price` equals `p25` bit-identically.

6. **`#4590` (`D9-k1-1`) — Bound priced duty-switch multi-starts**:
   - Measured entry breakdown at `8178ae9f36` (`two_zone_dhw`, `winter_typical`, `cycling_cost=2.0`, `stop=(0.5, 0.5)`, `off=(300, 300)`): `total msm = 6` (single-host uncalibrated CPU shares):
     1. First `solve_space(warm=False, arm="both", 7 starts)`: priced (`~38%`) + unpriced (`~34%`) — `~73%` of solve CPU.
     2. Warm re-descent `solve_space(warm=True, arm="both", 1 start)`: priced (`~5%`) + unpriced (`~9%`) via `_co_optimize` / `_avoid_priced_switches` (`optimizer.py:506`, `:4367`).
     3. `arm="operand"` warm re-descent (`~5%`) and `arm="unpriced"` warm re-descent (`~9%`): **100% duplicate `(dhw, warm)` calls** because `solve_space`'s `first` cache covers only the initial call (`optimizer.py:6057-6058`).
   - **Phase 1 (exact, zero optimality loss)**: pass a per-`_lowest_arm` memo dict `rp_cache` into `solve_space` / `_relaxed_plans` (checked after `first`), keyed by `(descent_key, dhw.tobytes(), tuple(s.tobytes() for s in starts), headroom.tobytes(), None if exo is None else exo.tobytes())`, so `arm="operand"` and `arm="unpriced"` reuse `_BOTH`'s warm-start descents. Drops `msm_entries` `6 -> 4` on every 6-entry cell with bitwise-identical outputs, keeping `tests/features.py` (`_dsp_twice_n == {2}`) and `tests/features_plan.py` (`R11-SEAM-solver-coopt`) intact.
   - **Phase 2 (only if `h_duty_b1.py` still crosses `B1` in reference-solve units after Phase 1)**: benchmark seeding `_relaxed_plans`'s second (`_UNPRICED`) cold call from `[np.clip(res.x, 0.0, free_room), guess]` instead of all 7 cold starts, gating adoption on preserving `tests/features_plan.py:3625` and `R10-DUTY-SWITCH-PLANNER-PRICE`. If the full 7-start unpriced descent is required to match `R11-SEAM-solver-coopt`'s standalone `_UNPRICED` arm, keep Phase 1 alone and carry auxiliary-solve budget control (`coordinator.py`: `_maybe_refresh_price_tile`, `_maybe_run_fuse_advisor`).

7. **`#4570` (`D14-k2-C2`) — DHW-enabled solve certificate**:
   - Extend `tests/optimality.py` (`_CERT_CELLS` `:666`, `_cert_inputs` `:740`) to support `dhw: bool` (keeping existing 5 space-only cell names unchanged, adding `_CERT_DHW_CELLS` covering `one|winter_narrow|shoulder`, `one|summer_negative|shoulder`, `one|winter_typical|winter_cold`, `one|shoulder|winter_cold`, `two|winter_typical|winter_cold`, `two|winter_moderate|winter_cold`, `two|winter_extreme|winter_cold`). Capture the last `_multi_start_minimize` call inside `HeatPumpOptimizer.optimize` with `dhw_enabled=True` (matching `p4_dhw_cert.py`). Claim any cell requiring refused anchor-ladder (`#1294`) or tighter `ftol` (`#1293`) changes in `_CERT_CLAIMS` with its measured gap.

8. **`#4713` (`D0-k1-1`, `D0-k2-1`) — Two-zone start-set basin diversity (gate-or-claim)**:
   - Do **not** land a single hand-picked rung (`0.75x` headroom or `0.8x` cheapest-first failed neighbours and flat closed-loop null).
   - Benchmark a deterministic multi-level family (shared helper across `_space_only_starts` `:2250` and `_dhw_space_starts` `:2296`, keeping `D9` cost in view against `#4590`) over `python3 tools/audit/enumerate.py d0-grid` + its flat arm in closed loop at `R4`/`R8`/`R16` plus `wood-coil winter_narrow` `dhw_breach_cost` parity.
   - Adopt the family **only** if all three `#4713` gates pass (no flat-null money loss, HW parity on `wood-coil winter_narrow`, and `B1` budget). Otherwise record the measured refusal in `_CERT_CLAIMS` beside `#1293`/`#1294`, guarded by the new DHW two-zone cells in `tests/optimality.py`.

9. **Roll-ups `#3785`, `#4766`, `#4770`**:
   - `#4770` (`R12-N12-objective-shape`) closes with `#4450` + `#4451` and a sweep citing all comfort-bound branches in `_comfort_terms_batch` (no enumerator in `dev/audit/config/class_ratchet.json`).
   - `#4766` (`R12-P4`) closes with `#4570` + `#4713` and `tests/optimality.py` green (`P4` enumerator is `void` in `class_ratchet.json`).
   - `#3785` (`R11-P4`): code fix landed in `#3736`; issue stays open solely for `RCA: owed` (`BULK-1-P4` in `dev/audit/config/bugclasses.json`). Record that explicitly in the PR body before closing per `ADR-R12-029`.

**`R12-NZONE-SOLVER` (`ADR-R12-033`) readiness**: aligned with approved `design/R12-NZONE-PHYSICS` `bec77df6cb` (`zone_solver.py` extracts `[B, K, n]` comfort, terminal, stored-energy, and settlement terms after this group). `_combined_draw`, `_effective_refill_price`, and `_comfort_terms_batch(..., setback_mask=None)` stay pure, HA-free, and vectorized with broadcastable arrays.

## 3. Alternatives rejected

- **`#4690`**: Leave `_build_result` outside `_shipped_and_received`. Rejected: leaves 1 of the 3 combined-draw spellings duplicated (`judge` rescope).
- **`#4450`**: Doc-only edit weakening `max_temperature` help text. Rejected: leaves up to `0.62 K` overshoot at negative prices (`0.18 K` at default `comfort_weight=5`) when the documented contract promises floor-equivalent pricing.
- **`#4451`**: Full one-sided pull everywhere (`c_evening_sag.py --one-sided`). Rejected: removes the pull down from daytime pre-heating above `comfort_temp_day`; doc-only rejected because the roster brief requires day comfort held to `day_end_hour`.
- **`#4586`**: Downgrade `values["mixing_valve_mode"] = mixing_valve.MODE_MANUAL` in `ThermalParameters.from_config`. Rejected: hides `mixing_valve_write_entity` in `setup_slots.slot_driven` (`topology.py:1087`), misreports `"manual"` in `coordinator.py:8008` / card `act: "apply_valve"`, and silences `coordinator.py:7576`'s missing-entity log.
- **`#4658`**: Fixed bump `_REFILL_PRICE_QUANTILE` (`0.25 -> 0.50` or `1.0`). Rejected: breaks `wide_band` (already `1.05..1.10` at `0.25`) and fails `tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.a801cc88.json` without calibrating deferral. Discontinuous step function at `room_end == tail_floor` rejected: breaks L-BFGS-B finite-difference smoothness.
- **`#4590`**: Unconditionally drop the `_UNPRICED` descent in `_relaxed_plans`. Rejected: violates `tests/features.py` (`_dsp_twice_n == {2}`) and `tests/features_plan.py` (`R11-SEAM-solver-coopt`).
- **`#4713`**: Ship `0.75x` headroom or `0.8x` cheapest-first alone. Rejected: both missed neighbouring cells and lost to flat nulls in closed loop. Re-adding a raw-score refinement cut in `_multi_start_minimize` rejected: previously removed by `#1208` because polish reversed raw rank.

## 4. Sibling sites, class checks, and D12 matrix

Enumeration commands run at `8178ae9f36` (and dispositions):
- `rg -n '_shipped_and_received' custom_components/ tests/` -> 7 source lines (`optimizer.py:339,2135,2137,5636,5702,5842,5852`) + 9 test lines (`tests/features_plan.py:2761,2762,2764,3103,3106`, `tests/features.py:98999,99000,99008,99012`): all test callers index `[0..2]`, zero 3-tuple unpacks; `objective`/`objective_batch` unpack 5-tuple.
- `rg -n 'overshoot' custom_components/heatpump_optimizer/optimizer.py` -> 7 lines (6 code lines `:3852,3854,3858,3860,3875,3879` + 1 docstring line `:3798`): both branches covered in `_comfort_terms_batch`.
- `rg -n '_REFILL_PRICE_QUANTILE|_refill_price|_refill_law' custom_components/ tests/` -> `optimizer.py:143,3596,3602,3616,3625,4030,4080,6377` (all covered; `_refill_law` stays at `_REFILL_PRICE_QUANTILE` unless fixer proves derate coupling requires aligning refill hours).
- `rg -n 'smart_write|MODE_SMART_WRITE' custom_components/heatpump_optimizer/ --glob '*.py' --glob '*.js'` -> `mixing_valve.py`, `setup_slots.py:272`, `coordinator.py:7572`, `optimizer.py:4961` (covered), `const.py`.
- `rg -n 'smart_write|MODE_SMART_WRITE' tests/*.py` -> fixtures lacking `mixing_valve_write_entity` that must pass `mixing_valve_write_entity` or `valve_write_configured=True`: `tests/golden.py:552,585`, `tests/optimality.py:1008`, `tests/features.py:13308,38561,99236`, `tests/plants.py:131`, `tests/features_plan.py:2857,3724,3820,3973,5501,6697,6719,6956`, `tests/entities.py:6611`, `tests/guard_pins.py:7394`.
- `python3 tools/audit/enumerate.py d0-grid` -> 2400; `d9-solves` -> 25; `d12-cells` -> 242.
- `PYTHONPATH=tests/hastub python3 tools/audit/classes/n_solve_recompute.py` -> `seams=29`, 0 in `optimizer.py`/`thermal_model.py`. `dev/audit/config/class_ratchet.json` -> `P4` is `void` (`#3785`); `N-duplicated-rule`, `N12-feature-ungated`, and `N12-objective-shape` have no enumerator there.
- **Tail traces**: `_shipped_and_received` reads `opt.config.clamp_planned_levels`, `opt._approach`, `opt.model.params.{min,max}_electrical_power`, `_duty_floor(opt)`. `_terminal_row_cost` is pure (`refill_price`, `cop_end`, `cop_buffer`, `stores`, `refill`). `ThermalParameters.from_config` reads `config` only (pure). `_lowest_arm` snapshots/restores `_arm_state(opt)` (`_space_avail`, `_dhw_requirement`, `_combi_dhw_fraction`) — `rp_cache` is local to one `_lowest_arm` invocation, never stored on `self` (no cross-solve leak).

| D12 axis / setup | Behaviour under this design |
|---|---|
| `two_zone_mode` (`off`/`on`) | `#4450`, `#4451`, `#4658` apply identically in both branches; `#4713` targets two-zone winter days |
| `dhw_enabled` (`false`/`true`) | `#4690` covers both; `#4570` adds DHW cert cells; `#4590` memoizes warm re-descents in DHW solves |
| `mixing_valve_mode=smart_write`, write entity absent / present | Absent: 0 hold steps, `slot_driven` still true. Present: unchanged hold candidate |
| `mixing_valve_mode` (`none`/`manual`/`smart_read`) | Unchanged (`is_throttling` untouched; hold never proposed) |
| `buffer_is_store` (`false`/`true`), extra heat (`wood_tank_configured` / combi) | `wood_coil` / combi parity checked in `#4713`; `rp_cache` keys on `exo` bytes so combi flux never aliases |
| Optional sensors (`wood_tank_temperature`, `buffer_tank_temp_entity`, `humidity`, `solar_gains`) | Present/absent unchanged; `mean_humidity`/no-solar fallbacks in `_terminal_cost` and `_buffer_survival` preserved |
| `clamp_planned_levels` x `duty_switch_stop_probability` | Phase 1 memoizes duplicate warm re-descents in both clamped and unclamped modes; zero stops -> 1 descent |
| `comfort_temp_night < day` vs equal (weekday, weekend, holiday) | Setback steps one-sided above target; equal day/night -> **null control** (byte-identical) |
| `price_shape` (`flat`, `summer_negative`, `winter_*`) | `flat`: `#4450`/`#4658` null; `summer_negative`: `#4450` drops overshoot, `#4570` adds DHW cert cell |
| `cop_partload_derate`, `second_source` | `_refill_law` and `_source_capped` still wrap `_terminal_row_cost` |

**Null control**: unconfigured keys (`mixing_valve_mode != smart_write`, equal day/night comfort, `overshoot == 0`, `flat_prices`, zero `duty_switch_stop_probability`) remain byte-identical to `origin/main` `8178ae9f36`.

## 5. Evidence plan, by file

- **Failing-first tests**:
  - `tests/features.py`: `#4690` (`_shipped_and_received` 5-tuple + `_build_result` grid draw), `#4450` (single/two-zone overshoot slope matches undershoot; update `R9-F2.1 P3` null arm at `:72241-72244`), `#4451` (setback step `dev > 0` unpenalized, daytime `dev > 0` penalized, no-setback null), `#4586` (`_hold_plan(..., valve_write_configured=False)` yields empty `valve_target_schedule`), `#4658` (`_effective_refill_price` at `margin=0`, mid, `>=scale`, and `flat_prices`; update `_svr_valved` at `:96197`).
  - `tests/features_plan.py`: `#4590` (`_lowest_arm` `rp_cache` cuts `msm_entries` `6 -> 4` with identical scores/arms; keep `R11-SEAM-solver-coopt` green).
  - `tests/optimality.py`: `#4570` (`_CERT_DHW_CELLS` active; `_CERT_CLAIMS` entries measured on Linux + arm64).
- **Finder harnesses** (overlay from named `refs/heads/r12pre/find/*` refs, run before and after): `c_ceiling_pricing.py` and `c_evening_sag.py` (`D17-k2`), `m4_valve.py` (`D12-k2`), `terminal_credit.py` (`D2-k3`), `h_duty_b1.py [--mode clamp]` (`D9-k1`), `m7_prototype.py` + `m7_p2_grid_draw.patch` (`D7-k1`), `p4_dhw_cert.py` (`D14-k2`), `shipj.py` (`D0-k1`) + `mpc.py --replan 4,8,16` (`D0-k2`).
- **Moving goldens & claims**: expect drift only on scenarios hitting `overshoot > 0` (`negative_prices.json`), night setback (`flat_prices.json` if `dev > 0` after `day_end_hour`), or floor-bound ends (`winter_single_no_dhw.json`, `building_preset.json`, etc.). Declare every moved fixture with direction in `tests/golden/claimed_drift.txt`. `valve_storage_smart_write.json` and `wood_two_tank_smart_write.json` must remain byte-identical once `tests/golden.py:552,585` add `"mixing_valve_write_entity": "number.valve_write"`.
- **Mutation proof targets** (`mutant_run.py --probe --mutant '<file>:<line> LINE_REVERT'`): `_shipped_and_received` `drawn` line, `_comfort_terms_batch` overshoot L1 lines and `setback_mask` `np.where` line, `optimizer.py:4961` `valve_write_configured` check, `_effective_refill_price` interpolation line, and `_lowest_arm` `rp_cache` hit branch. Remove/re-record `tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.a801cc88.json` only if `_REFILL_PRICE_QUANTILE` changes.
- **Gates**: `python3 tests/structure.py` (no `tests/structure_budgets.json` regression; `duplication_copies` expected down), `python3 tools/audit/archscore/score.py --diff <BASE> HEAD`, `GOLDEN_MODE=drift`, scoped `tests/closure.py select`.

## 6. Hot files, serial position, carries, and splits

- **Hot files**: `custom_components/heatpump_optimizer/optimizer.py`, `custom_components/heatpump_optimizer/thermal_model.py`, `custom_components/heatpump_optimizer/strings.json` (roster typo: `strings.js`), `custom_components/heatpump_optimizer/translations/{da,de,en,fi,nb,sv}.json`, `docs/configuration.md`, `tests/optimality.py`, `tests/golden.py`, `tests/golden/claimed_drift.txt`, `tests/features.py`, `tests/features_plan.py`, `tests/guard_pins.py`, `tests/plants.py`, `tests/entities.py`.
- **Serial position**: `after: []`. Downstream dependents: `R12-NZONE-SOLVER`, `R12-CLASS-CLOSE-PRODUCT`.
- **Concurrent overlaps**:
  - `handoff/r12-seam-solver-publish` (`b77631ceeb`) edits `optimizer.py:4239` (16 lines below `:4223` `total_power`) and `optimizer.py:5844` (indexes `_shipped_and_received(...)[2]`, compatible with 5-tuple). Merge cleanly.
  - `handoff/r12-seam-plant-shape` (`190e4f21ed`) edits `InstallCapability` / `_install_estimates` in `thermal_model.py` (disjoint from `mixing_valve_mode` at `:1079`).
  - `design/R12-NZONE-PHYSICS` (`bec77df6cb`, approved at `f1b5c90205`) adds `zone_groups` / `nzone_active` in `thermal_model.py` (disjoint from `valve_write_configured`).
- **Carries owed** (do not edit out-of-scope files here):
  - `R12-SEAM-config-validation`: optional refusal (or validation warning) in `config_flow.py` when `mixing_valve_mode == "smart_write"` has no `mixing_valve_write_entity` (`#4586`).
  - `R12-SEAM-cycle` / `R12-SEAM-modes`: evaluate running `coordinator.py` auxiliary solves (`_maybe_refresh_price_tile`, `_maybe_run_fuse_advisor`) unpriced or budgeted under learned duty stops, and add `_resolved_runs` (`optimizer.py:653,658`) to `d9-solves` / `msm` accounting (`#4590`).
  - Roster metadata: fix `strings.js` -> `strings.json` typo and confirm `#3785` `RCA: owed` closure path (`ADR-R12-029`).
- **p1/p2 split**: none needed (no pinned grader modified in a restoring job).
- **Stop check**: no predecessor seam is undecided; no brief item lacks a testable rule. Next step: `design-review.md` at this ref's SHA before dispatching the fixer.
