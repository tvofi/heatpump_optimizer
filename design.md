# Design: `R12-SEAM-solver-objective`

- **Size / lane / seam**: L, `CORE`, `solver` (~90–125 net production LOC across 2 modules; test/translation churn separate). **Predecessors (`after`)**: `[]`. **Revision**: Round 2 of 3 (addresses `design-verdict/R12-SEAM-solver-objective` `eb3f31020d` points 1–8 and notes `dr-1`–`dr-7`).
- **Refs read**: `origin/main` `8178ae9f36`, `handoff/audit-r12-roster` `c54792d325`, `plan/r12` `dd41518ab8` (`ADR-R12-029`, `ADR-R12-033`), `handoff/r12-finder-cut` `1653a5e63b` (`INTAKE.json`, `REVERIFY.tsv`), finder baseline `20d2f3a9e5`.
- **Sibling handoffs & open designs inspected**: `handoff/r12-seam-solver-publish` `b77631ceeb`, `handoff/r12-seam-plant-shape` `190e4f21ed`, `design/R12-NZONE-PHYSICS` `bec77df6cb` (approved at `design-verdict/R12-NZONE-PHYSICS` `f1b5c90205`), `design/r12-eval-regret-installs` `8d3f0fbf31` (no overlap), `design/r12-seam-test-gates` `3a2b0f28d2` (no overlap).
- **Issues (8 member + 3 roll-up)**: `#4450` (`D17-k2-5`), `#4451` (`D17-k2-6`), `#4570` (`D14-k2-C2`), `#4586` (`D12-k2-3`), `#4590` (`D9-k1-1`), `#4658` (`D2-k3-2`), `#4690` (`D7-k1-36`), `#4713` (`D0-k1-1`, `D0-k2-1`); roll-ups `#3785` (`R11-P4`), `#4766` (`R12-P4`: `#4570`, `#4713`), `#4770` (`R12-N12-objective-shape`: `#4450`, `#4451`).
- **Precondition**: each member finding is conditional on `REVERIFY.tsv` at `8178ae9f36`; a `NOT-REPRODUCED` reading closes that finding with its measured value instead of editing code. No production code is modified on this ref.

## 1. Owning seam

| Concern | Owner (edits here) | Callers / mirrors (read only or text sync) |
|---|---|---|
| Grid-draw combination (`#4690`) | `custom_components/heatpump_optimizer/optimizer.py` (`_shipped_and_received`, `_combined_draw`) | `_build_result`, `objective`, `objective_batch`; `_walk_inputs` and `_optimize_space_only` keep indexing `[2]` |
| Ceiling & setback comfort terms (`#4450`, `#4451`) | `custom_components/heatpump_optimizer/optimizer.py` (`HeatPumpOptimizer._build_setback_mask`, `_comfort_terms`, `_comfort_terms_batch`, `_cost_terms_batch`, `_Horizon.setback_mask`) | `_build_comfort_bounds` 4-tuple stays untouched; `objective` / `objective_batch` forward `h.setback_mask`; `custom_components/heatpump_optimizer/strings.json` (roster wrote `strings.js`) + `custom_components/heatpump_optimizer/translations/{da,de,en,fi,nb,sv}.json` + `docs/configuration.md` |
| Unactuated valve hold gate (`#4586`) | `custom_components/heatpump_optimizer/thermal_model.py` (`ThermalParameters.valve_write_configured`, parsed in `from_config`) | `optimizer.py` (`HeatPumpOptimizer.optimize` hold-candidate gate reads `self.model.params.valve_write_configured`); mirrors `wood_tank_configured` |
| Refill valuation (`#4658`) | `custom_components/heatpump_optimizer/optimizer.py` (`_effective_refill_price`, `_terminal_row_cost`, `_source_capped`, `_terminal_cost`, `_terminal_cost_batch`, `_deferred_energy_cost`, `_settle_horizon`, `_start_gap_cost`) | `_terminal_row_cost` keeps its 5-arg signature and Neumaier `sum`; `_refill_price` stays the deferred `p25` floor; `_solve_objectives` and `_settle_horizon` pass `tail_floor` |
| Priced duty-switch re-descents (`#4590`) | `custom_components/heatpump_optimizer/optimizer.py` (`_relaxed_plans`, `HeatPumpOptimizer._solve_space`, `_optimize_with_dhw` local `rp_cache`) | `_lowest_arm`'s 2-arg `through` stays untouched; `coordinator.py` auxiliary solves are **not** in `hot_files` (carried) |
| DHW solve certificate & two-zone seeds (`#4570`, `#4713`) | `tests/optimality.py` (`_CERT_CELLS`, `_cert_inputs`, DHW capture); `optimizer.py` (`_space_only_starts`, `_dhw_space_starts`) only if a candidate family passes all gates | `_CERT_CLAIMS` records any refused gap alongside `#1293`/`#1294` |

`tests/seam_map.json` maps `HeatPumpOptimizerCoordinator` methods (`_command_valve_target: core`, `_maybe_refresh_price_tile: fetch`, `_maybe_run_fuse_advisor: grid`); none change here, so `tests/seam_map.json` stays byte-identical. `custom_components/heatpump_optimizer/config_flow.py` and `coordinator.py` are out of scope (single-owner rule; carries in §6).

## 2. Shape, data flow, and invariants

```mermaid
sequenceDiagram
    participant TM as thermal_model.ThermalParameters
    participant OPT as optimizer.HeatPumpOptimizer
    participant ARM as optimizer._lowest_arm
    participant SP as optimizer._solve_space / _relaxed_plans
    participant SR as optimizer._shipped_and_received
    participant CT as optimizer._comfort_terms* / _terminal_cost*
    TM->>OPT: from_config() sets mixing_valve_mode + valve_write_configured
    OPT->>OPT: _build_setback_mask() emits bool[n] or None (leaves _build_comfort_bounds 4-tuple intact)
    OPT->>ARM: branch=True (2-arg through; rp_cache lives in _optimize_with_dhw)
    ARM->>SP: positional rp_cache, exo -> per-descent key (descent, dhw, box, avail, starts, exo, bounds)
    SP->>SR: returns (space, dhw, received, combined, drawn)
    SR->>CT: combined -> starts/cap/switch; drawn -> energy; setback_mask -> _comfort_terms / _cost_terms_batch
    OPT->>CT: tail_floor=temp_min_bounds[-1] -> _terminal_cost / _settle_horizon (_start_gap_cost passes None)
    OPT->>OPT: hold-candidate gate checks MODE_SMART_WRITE and valve_write_configured
```

### Per-finding contract

1. **`#4690` (`D7-k1-36`) — Single grid-draw rule**:
   - Add pure `_combined_draw(space: np.ndarray, dhw: np.ndarray | None) -> np.ndarray` returning `space if dhw is None else space + dhw`.
   - Extend `_shipped_and_received(opt, space, dhw, avail, descent=None)` (`optimizer.py:339`) to return 5-tuple `(space, dhw, received, combined, drawn)` with `combined = _combined_draw(space, dhw)` and `drawn = combined if received is space else received + (0.0 if dhw is None else dhw)` (exact IEEE op order from `refs/heads/r12pre/find/D7-k1:harnesses/a6/m7_p2_grid_draw.patch`).
   - Update `objective` (`optimizer.py:5636`), `objective_batch` (`optimizer.py:5702`), and `_build_result` (`optimizer.py:4223`, `total_power = _combined_draw(space_power, dhw_power)`).
   - **Invariant**: `objective` and `objective_batch` stay row-for-row bit-identical; `[2]` stays `received`.

2. **`#4450` (`D17-k2-5`) — Symmetric ceiling pricing**:
   - In `_comfort_terms_batch` (`optimizer.py:3825`):
     - Single-zone (`optimizer.py:3877`): `overshoot` changes from `row_sums(overshoot ** 2) * 5.0` to `row_sums(overshoot ** 2) * 10.0 + row_sums(overshoot) * _COMFORT_FLOOR_L1`.
     - Two-zone (`optimizer.py:3856`): `overshoot_u`/`overshoot_l` quadratic multiplier changes `5.0 -> 10.0`, plus `weight * (row_sums(overshoot_u) + row_sums(overshoot_l)) * (_COMFORT_FLOOR_L1 * self._floor_l1_scale)`.
   - Update `_comfort_terms` docstring (`optimizer.py:3798-3807`), `strings.json` (`:63`, `:936`), synced `translations/*.json`, and `docs/configuration.md` (`:190`) to reflect symmetric L1 + quadratic ceiling pricing (still finite at extreme negative prices with low `comfort_weight`).
   - **Invariant**: when `overshoot == 0`, penalty is bit-identical to baseline (`+0.0`); `_comfort_terms_batch` keeps zero per-row Python loops (`#948`).

3. **`#4451` (`D17-k2-6`) — Edge-aware one-sided pull in setback periods**:
   - Add `HeatPumpOptimizer._build_setback_mask(self, step_hours: np.ndarray, step_times: list[datetime] | None = None) -> np.ndarray | None`, leaving `_build_comfort_bounds` (`optimizer.py:5083-5120`) and its 4-tuple return **untouched** (zero churn at `optimizer.py:4766,6444` or the 21 direct call lines in `tests/features.py`). For each step `i` with `when = times[i] if i < len(times) else None`, compute `day, night, start, end = self.config._comfort_pair(when)` and mark `True` iff `not (start <= hour < end) and night < day` (equivalent to step `i`'s `comfort_targets[i] < day` under its own profile; note a holiday day target below a weekday/weekend target stays `False` during holiday daytime). Return `None` when `not np.any(mask)` (matching `_padded_mask`, `optimizer.py:735-740`).
   - Add `_Horizon.setback_mask: np.ndarray | None = None` (`optimizer.py:3244` area), populated in `optimize` (`optimizer.py:4770` area -> `:4855`).
   - Add trailing optional `setback_mask: np.ndarray | None = None` to `_comfort_terms_batch` (`optimizer.py:3825-3888`) and `_comfort_terms` (`optimizer.py:3782-3823`, forwarded to `_comfort_terms_batch` at `:3817`), plus trailing keyword-only `setback_mask: np.ndarray | None = None` on `_cost_terms_batch` (`optimizer.py:3890-3925`, forwarded at `:3922`). Forward `setback_mask=h.setback_mask` from `objective` (`optimizer.py:5658`) and `objective_batch` (`optimizer.py:5717`). In both single-zone and two-zone branches of `_comfort_terms_batch`, when `setback_mask is not None`, replace `dev` with `np.where(setback_mask, np.minimum(dev, 0.0), dev)`.
   - Align `strings.json` (`:137`, `:1287`, `:2127`) and `docs/configuration.md` (`:262`) only if residual sag at `comfort_weight=5` differs from the wording.
   - **Invariant**: when no profile step has a setback (across weekday, weekend, and holiday `_comfort_pair(when)` profiles), `setback_mask` is `None` and output is bit-identical to baseline; `objective` and `objective_batch` remain row-for-row bit-identical (`tests/features.py:72604`); existing 7-arg test callers and `c_evening_sag.py --one-sided` stay runnable.

4. **`#4586` (`D12-k2-3`) — Valve hold requires a configured write entity**:
   - Add `valve_write_configured: bool = False` on `ThermalParameters` (`thermal_model.py:227` area); in `ThermalParameters.from_config` (`thermal_model.py:1079`), set `values["valve_write_configured"] = bool(config.get(const.CONF_MIXING_VALVE_WRITE_ENTITY))` (fail-closed default, matching `wood_tank_configured` at `thermal_model.py:1106`).
   - Do **not** overwrite `values["mixing_valve_mode"]`: keeping `MODE_SMART_WRITE` preserves `setup_slots.slot_driven` (`topology.py:1087`), `coordinator.py:8008`, `coordinator.py:7576-7577`, and avoids offering the manual card action (`custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:14000`).
   - Gate `optimizer.py:4961` on `self.model.params.mixing_valve_mode == mixing_valve.MODE_SMART_WRITE and self.model.params.valve_write_configured`.
   - **Invariant**: `smart_write` with no write entity adopts 0 hold steps and issues 0 writes; with a write entity it behaves identically to baseline.

5. **`#4658` (`D2-k3-2`) — Deferral-aware refill price**:
   - Keep `_refill_price(prices)` as the deferred `p25` floor (`_REFILL_PRICE_QUANTILE = 0.25`). Add pure `_effective_refill_price(p_deferred: float, p_immediate: float, margin_k: float, margin_scale_k: float) -> float`: if `p_immediate == p_deferred or margin_scale_k <= 0.0 or margin_k >= margin_scale_k`, return `p_deferred`; if `margin_k <= 0.0`, return `p_immediate`; else `p_immediate + (p_deferred - p_immediate) * (margin_k / margin_scale_k)`.
   - Exact `margin_scale_k` formula (reuses existing whole-house helpers):
     - `u_eff = _house_ua_kw_per_c(params, params.house_heat_loss_scale)` (`optimizer.py:3430-3443`: `heat_loss_coefficient * house_heat_loss_scale` single-zone; `(upper_floor_heat_loss + lower_floor_heat_loss * lower_floor_loss_ratio) * house_heat_loss_scale` two-zone).
     - `c_env = params.envelope_thermal_mass` (`thermal_model.py:635-648`: `room_thermal_mass + slab_thermal_mass` single-zone; `upper_floor_thermal_mass + lower_floor_thermal_mass + slab_thermal_mass` two-zone; room mass alone shifts `building_preset` `180 m^2` from `1.14 K` to `6.19 K` exp / `6.96 K` lin because `room=3.6`, `slab=18.0`).
     - `refill_hours = _REFILL_PRICE_QUANTILE * len(prices) * self.config.dt_hours` (matches `_refill_law`, `optimizer.py:3616`); `delta_t = max(0.0, tail_floor - float(np.mean(outdoor_temps)))`; `margin_scale_k = delta_t * (1.0 - math.exp(-u_eff * refill_hours / c_env))`.
     - Measured at `8178ae9f36` (`refill_hours=6.0`, `out_mean=-12.0`): `wide_band` `margin_k=4.92 K >= 1.40 K` (stays at `p25`); `winter_single_no_dhw` `0.06 K < 1.69 K`; `building_preset` `0.96 K < 1.14 K`; `winter_two_zone_no_dhw` `min_end=18.03`, `margin_k=1.03 K < 1.59 K`. `margin_k = max(0.0, room_end - tail_floor)` (`min(upper_end, lower_end)` for two-zone).
   - **Per-plan seam (keeps `_terminal_row_cost` 5-arg and 1-arg `row_cost` compat)**:
     - Keep `_terminal_row_cost(refill_price, cop_end, cop_buffer, stores, refill=None)` 5-arg (`tests/guard_pins.py:7274`, `tests/features.py:74437,96197`), preserving Neumaier `sum`. Extend its returned closure to `row_cost(term_values: Iterable[float], plan_refill_price: float | None = None) -> float`, setting `price = refill_price if plan_refill_price is None else plan_refill_price` and using the exact existing IEEE op order (`price * deficit / max(cop_end, 1e-6)` / `price * refill(...)`).
     - Extend `_source_capped(row_cost, source_price, term_values, plan_refill_price: float | None = None)` (`optimizer.py:3629-3637`) to call `row_cost(values)` when `plan_refill_price is None`, else `row_cost(values, plan_refill_price)`, before `min(..., source_price * sum(values))`.
     - Extend `_terminal_cost_batch(row_cost, term_spec, *, plan_price_fn: Callable[[float], float] | None = None, two_zone: bool = False)` (`optimizer.py:4118-4167`): when `plan_price_fn is None`, call 1-arg `row_cost(rows[b])` (keeps `_f25_count_dict_rows` at `tests/features.py:74412,74464` untouched); when set, extract `room_ends = (np.minimum(traj["upper"][:, -1], traj["lower"][:, -1]) if two_zone else traj["room"][:, -1]).tolist()` once and call `row_cost(rows[b], plan_price_fn(room_ends[b]))`.
   - **Optional `tail_floor` parameter & all 4 production `_deferred_energy_cost` sites**:
     - Add trailing optional `tail_floor: float | None = None` to `_terminal_cost` (`optimizer.py:3978-3986`) and `_deferred_energy_cost` (`optimizer.py:6332-6340`). When `tail_floor is None` or `p_immediate == p_deferred`, both keep `p_deferred = _refill_price(prices)` and `plan_price_fn = None`.
     - Precompute `(p_deferred, p_immediate)` once per call (zero `np.percentile` inside `row_cost`). Calibrate `p_immediate` (`p50` vs `mean(prices)`; note `p50 >= p25` unconditionally) over all 39 `winter_cold` non-flat golden cells in `terminal_credit.py` so median slab warm `dT/dV` moves from `~0.69` into `[0.85, 1.15]` without pushing cells materially above `1.25`.
     - `_solve_objectives` (`optimizer.py:5611`) passes `tail_floor=float(temp_min_bounds[-1]) if len(temp_min_bounds) else None`.
     - Production `_deferred_energy_cost` call sites:
       1. `_settle_horizon` (`optimizer.py:6553`, `house_end`): pass `tail_floor=tail_floor` (`float(h.temp_min_bounds[-1]) if len(h.temp_min_bounds) else None`); reads `optimized_end`.
       2. `_settle_horizon` (`optimizer.py:6556`, `end`, `include_dhw=True`): pass the same `tail_floor=tail_floor`; reads the same `optimized_end`.
       3. Recursive call inside `_deferred_energy_cost` (`optimizer.py:6416`, `include_dhw and source_price is not None`): forward `tail_floor=tail_floor` so `house[0]` and `house[1]` compute the exact same `refill_price` as `cost` in `cost - house[0] + house[1]`.
       4. `_start_gap_cost` (`optimizer.py:6587`, `(held, initial_state)`): pass `tail_floor=None` (uses `p_deferred = p25` because no horizon-end `optimized_end` exists).
   - **Test-caller dispositions**: all 17 `_terminal_cost(` test call lines (`tests/features.py:11088,11157,11210,11245,11932,12015,29683,29742,74445,96141,96205`, `tests/features_plan.py:5411-5413,5586-5587`, `tests/features_model.py:5169`) and all 25 direct `_deferred_energy_cost(` test call lines (`tests/backtest.py:242`, `tests/features_plan.py:5712-5739`, `tests/features.py:14568,14571,29775,29778,29789,44097,49992,49994,50034,96149,96150`) keep `tail_floor=None` (`p25`) unchanged, preserving `credit == -charge` (`tests/features.py:96178`), sign symmetry (`tests/features_plan.py:5712-5739`), and 1-arg `row_cost` wrapping (`tests/features.py:74464`).
   - **Derivative note (`dr-6`)**: making `refill_price` depend on `room_end` introduces `d(refill_price)/d(room_end) * total_deficit` and slope kinks at `margin_k = 0`, `margin_k = margin_scale_k`, and `upper_end == lower_end`; record `terminal_credit.py` ratios for both `room` and `slab`, plus `wide_band`, `flat_prices`, and chosen `p_immediate`.
   - **Invariant**: on `flat_prices` (`p_immediate == p_deferred`), `wide_band` (`margin_k >= margin_scale_k`), and any `tail_floor=None` caller, `refill_price` equals `p25` bit-identically; `baseline_end == optimized_end` remains `0.0`.

6. **`#4590` (`D9-k1-1`) — Bound priced duty-switch multi-starts**:
   - Measured entry breakdown at `8178ae9f36` (`two_zone_dhw`, `winter_typical`, `cycling_cost=2.0`, `stop=(0.5, 0.5)`, `off=(300, 300)`): `total msm = 6` (2 cold descents in `arm="both"` + 2 warm descents in `arm="both"` + 1 warm in `arm="operand"` + 1 warm in `arm="unpriced"`, via `_co_optimize` `:4367` or `_avoid_priced_switches` defined at `:443`, `solve_space` call at `:506`).
   - **Phase 1 (exact, zero optimality loss — per-descent memoization)**:
     - Add trailing optional `rp_cache: dict[tuple[Any, ...], tuple[Any, np.ndarray]] | None = None, exo: np.ndarray | None = None` to `_relaxed_plans` (`optimizer.py:241-245`) and `HeatPumpOptimizer._solve_space` (`optimizer.py:5223-5235`). Keep `_lowest_arm`'s `through(arm, first)` strictly 2-arg (`optimizer.py:2103`, `tests/features_plan.py:3644`).
     - Allocate `rp_cache: dict[tuple[Any, ...], tuple[Any, np.ndarray]] | None = {} if h.branch_descents else None` locally inside `_optimize_with_dhw` (never stored on `self`, zero cross-solve leak). In `solve_space` (`optimizer.py:6037-6046`), forward `rp_cache` and `exo` (`optimizer.py:6036`) **positionally**: pass `(arm, first, rp_cache, exo)` when `rp_cache is not None` (`args[8]` stays `arm`, `args[10]=rp_cache`, `args[11]=exo`), else keep `(arm, first)` when `arm != _BOTH or first is not None` (keeps `tests/features.py:98288`'s `def solve_space(*args):` spy compatible).
     - Inside `_relaxed_plans` (`optimizer.py:258-273`), key **each individual descent** on its own inputs:
       - Priced descent (`descent_key = _RELAXED if _engaged(opt) else None`, `_descent_pair` default at `:224`): `(descent_key, dhw_plan.tobytes(), headroom.tobytes(), None if scope[3] is None else scope[3].tobytes(), tuple(s.tobytes() for s in starts), None if exo is None else exo.tobytes(), tuple(scope[0]))`.
       - Unpriced descent (`descent_key = _UNPRICED if _engaged(opt) else None`): call `free_room, free = rescope(None)` first (preserves `opt._space_avail` side effect and exact `free_room`/`free[0]`/`free[3]`), compute `free_starts = [np.minimum(x, free_room) for x in starts]`, and key on `(descent_key, dhw_plan.tobytes(), free_room.tobytes(), None if free[3] is None else free[3].tobytes(), tuple(s.tobytes() for s in free_starts), None if exo is None else exo.tobytes(), tuple(free[0]))`.
       - Store `(res_obj, clipped_plan)` per key; skip only `_multi_start_minimize` on a hit. Outputs are bitwise-identical in every case.
     - **Hit-count contract** (not "`6 -> 4` on every 6-entry cell"):
       - **`6 -> 4`** only when `space_op == space_un` (so `space_both == space_op == space_un`) **and** all three arms pass identical `(dhw_cand, exo, box, bounds, avail)`.
       - **`6 -> 5`** when `space_op != space_un`: `arm="both"` picks one winner `space_both`, so at most the matching single-arm warm call hits (provided its `(dhw_cand, exo, box, bounds, avail)` matches).
       - **`6 -> 6`** if `_avoid_priced_switches` (`:443,475-506`) or `_co_optimize` (`:4358-4367`) derives distinct `dhw_cand` (or `exo`/`avail`/`box`/`bounds`) on every arm.
   - **Phase 2 (only if `h_duty_b1.py` still crosses `B1` after Phase 1)**: benchmark seeding `_relaxed_plans`'s second (`_UNPRICED`) cold call from `[np.clip(res.x, 0.0, free_room), guess]`, gated on `tests/features_plan.py:3625` and `R10-DUTY-SWITCH-PLANNER-PRICE`. If full 7-start unpriced descent is required, keep Phase 1 alone and carry auxiliary-solve budgeting (`coordinator.py`).

7. **`#4570` (`D14-k2-C2`) — DHW-enabled solve certificate**:
   - Extend `tests/optimality.py` (`_CERT_CELLS` `:666`, `_cert_inputs` `:740`) to support `dhw: bool` (keeping existing 5 space-only cell names unchanged; add `_CERT_DHW_CELLS` covering `one|winter_narrow|shoulder`, `one|summer_negative|shoulder`, `one|winter_typical|winter_cold`, `one|shoulder|winter_cold`, `two|winter_typical|winter_cold`, `two|winter_moderate|winter_cold`, `two|winter_extreme|winter_cold`). Capture the last `_multi_start_minimize` call inside `HeatPumpOptimizer.optimize` with `dhw_enabled=True` (matching `p4_dhw_cert.py`). Claim any cell needing refused anchor-ladder (`#1294`) or tighter `ftol` (`#1293`) changes in `_CERT_CLAIMS` with its measured gap.

8. **`#4713` (`D0-k1-1`, `D0-k2-1`) — Two-zone start-set basin diversity (gate-or-claim)**:
   - Do **not** land a single hand-picked rung (`0.75x` headroom or `0.8x` cheapest-first). Benchmark a deterministic multi-level family (shared helper across `_space_only_starts` `:2250` and `_dhw_space_starts` `:2296`, keeping `D9` cost in view against `#4590`) over `python3 tools/audit/enumerate.py d0-grid` + its flat arm in closed loop at `R4`/`R8`/`R16` plus `wood-coil winter_narrow` `dhw_breach_cost` parity. Adopt **only** if all three `#4713` gates pass (no flat-null money loss, HW parity on `wood-coil winter_narrow`, and `B1` budget); otherwise claim in `_CERT_CLAIMS` beside `#1293`/`#1294`.

9. **Roll-ups `#3785`, `#4766`, `#4770`**:
   - `#4770` (`R12-N12-objective-shape`) closes with `#4450` + `#4451` and a sweep citing all comfort-bound branches in `_comfort_terms_batch`.
   - `#4766` (`R12-P4`) closes with `#4570` + `#4713` and `tests/optimality.py` green (`P4` enumerator is `void` in `dev/audit/config/class_ratchet.json:382-386`).
   - `#3785` (`R11-P4`): **`decision: orchestrator`** — confirm whether `#3785` closes at this merge under `ADR-R12-029` (`class_ratchet.json:382-386`, `void` with cited reason) or remains open until `BULK-1-P4` `RCA: owed` is resolved.

**`R12-NZONE-SOLVER` (`ADR-R12-033`) readiness**: aligned with approved `design/R12-NZONE-PHYSICS` `bec77df6cb`. `_combined_draw`, `_effective_refill_price`, and `_comfort_terms_batch(..., setback_mask=None)` stay pure, HA-free, and vectorized with broadcastable arrays.

## 3. Alternatives rejected

- **`#4690`**: Leave `_build_result` outside `_shipped_and_received` — leaves 1 of 3 combined-draw spellings duplicated (`judge` rescope).
- **`#4450`**: Doc-only edit weakening `max_temperature` — leaves up to `0.62 K` overshoot at negative prices (`0.18 K` at default `comfort_weight=5`).
- **`#4451`**: One-sided pull everywhere (`c_evening_sag.py --one-sided`) — drops pull down on daytime overheat. Extending `_build_comfort_bounds`'s 4-tuple — forces churn at `optimizer.py:4766,6444` and 21 `tests/features.py` call lines where a separate `_build_setback_mask` touches none.
- **`#4586`**: Overwrite `mixing_valve_mode = MODE_MANUAL` — hides `mixing_valve_write_entity` in `setup_slots.slot_driven` (`topology.py:1087`), misreports `"manual"` in `coordinator.py:8008` / card `act: "apply_valve"`, and silences `coordinator.py:7576`.
- **`#4658`**: Fixed `_REFILL_PRICE_QUANTILE` bump (`0.25 -> 0.50` / `1.0`) — breaks `wide_band` and fails `tests/mutation_ledger/killed_by/optimizer.py/@module.CONST.a801cc88.json`. Unit-price `refill_price=1.0` scaled externally — changes `(p * d) / c` into `p * (d / c)` (1-ulp drift vs existing op order); `room_thermal_mass` alone in `margin_scale_k` — ignores slow slab mass (`building_preset` `180 m^2`: `6.19 K` vs `1.14 K`).
- **`#4590`**: Drop `_UNPRICED` descent unconditionally — breaks `tests/features.py` (`_dsp_twice_n == {2}`) and `tests/features_plan.py` (`R11-SEAM-solver-coopt`). Keyword forwarding from `solve_space` — breaks `def solve_space(*args):` at `tests/features.py:98288`. Single key per `_relaxed_plans` call — aliases `_RELAXED` (`headroom`, `avail`, `starts`) against `_UNPRICED` (`free_room`, `avail=None`, clipped `starts`).
- **`#4713`**: Ship `0.75x` headroom or `0.8x` cheapest-first alone — failed neighbours and flat closed-loop nulls. Raw-score polish cut in `_multi_start_minimize` — removed by `#1208`.

## 4. Sibling sites, class checks, and D12 matrix

Verified at `8178ae9f36`:
- `rg -n '_shipped_and_received' custom_components/ tests/` -> 7 source (`optimizer.py:339,2135,2137,5636,5702,5842,5852`) + 9 test lines (`tests/features_plan.py:2761,2762,2764,3103,3106`, `tests/features.py:98999,99000,99008,99012`), all indexing `[0..2]`.
- `rg -n 'overshoot' custom_components/heatpump_optimizer/optimizer.py` -> 6 code (`:3852,3854,3858,3860,3875,3879`) + docstring `:3798`.
- `rg -n '_build_comfort_bounds\(' custom_components/ tests/` -> `optimizer.py:4766,6444` + 21 `tests/features.py` call lines (22 hits less comment `:95566`) — all untouched via `_build_setback_mask`.
- `rg -n '_comfort_terms\(|_comfort_terms_batch\(|_cost_terms_batch\(' custom_components/ tests/` -> `optimizer.py:3782,3817,3825,3890,3922,5658,5717` (all updated/forwarded) + 8 `tests/features.py` lines (`:72207,72208,72417,72420,72604,72608,73673,73674`, untouched).
- `rg -n '_terminal_cost\(|_deferred_energy_cost\(' custom_components/ tests/` -> `_terminal_cost` `optimizer.py:5611` (`tail_floor` passed) + 17 test lines (unchanged); `_deferred_energy_cost` `optimizer.py:6416,6553,6556` (`tail_floor` passed), `:6587` (`tail_floor=None`) + 25 test lines (unchanged).
- `rg -n '_solve_space\(|_relaxed_plans\(|_lowest_arm\(' custom_components/ tests/` -> `optimizer.py:241,2103,5223,5260,6037,6087`; untouched test callers: `tests/features_plan.py:3644,3847`, `tests/features.py:38731,98953,99685` (verify `98953,99685` replay cleanly with `rp_cache`).
- `rg -n 'smart_write|MODE_SMART_WRITE' custom_components/heatpump_optimizer/ --glob '*.py' --glob '*.js'` -> `mixing_valve.py`, `setup_slots.py:272`, `coordinator.py:7572`, `optimizer.py:4961` (covered), `const.py`. `tests/*.py` fixtures needing `mixing_valve_write_entity` or `valve_write_configured=True`: `tests/golden.py:552,585`, `tests/optimality.py:1008`, `tests/features.py:13308`, `tests/plants.py:131`, `tests/features_plan.py:2857,3724,3820,6697,6719,6956`, `tests/guard_pins.py:7394`. Leave unset on missing-entity / non-`optimize` paths (`dr-4`: `tests/features.py:12784,13407,13450,13993,14038,38561,99236`, `tests/entities.py:6611`, `tests/features_plan.py:3973`; `tests/features_plan.py:5501` `_hs_mx` only if expecting a hold candidate).
- `python3 tools/audit/enumerate.py d0-grid` -> 2400; `d9-solves` -> 25; `d12-cells` -> 242; `n_solve_recompute.py` -> `seams=29`, 0 in `optimizer.py`/`thermal_model.py`.
- **Tail traces**: `_shipped_and_received` reads `opt.config.clamp_planned_levels`, `opt._approach`, `opt.model.params.{min,max}_electrical_power`, `_duty_floor(opt)`. `_terminal_row_cost` is pure. `ThermalParameters.from_config` is pure. `rp_cache` is local to `_optimize_with_dhw` (no cross-solve leak); `_lowest_arm` still snapshots/restores `_arm_state(opt)`.

| D12 axis / setup | Behaviour under this design |
|---|---|
| `two_zone_mode` (`off`/`on`) | `#4450`, `#4451`, `#4658` (via `_house_ua_kw_per_c` + `envelope_thermal_mass`) apply in both branches; `#4713` targets two-zone winter days |
| `dhw_enabled` (`false`/`true`) | `#4690` covers both; `#4570` adds DHW cert cells; `#4590` memoizes matching per-descent warm re-descents |
| `mixing_valve_mode=smart_write`, write entity absent / present | Absent: 0 hold steps, `slot_driven` still true. Present: unchanged hold candidate |
| `mixing_valve_mode` (`none`/`manual`/`smart_read`) | Unchanged (`is_throttling` untouched; hold never proposed) |
| `buffer_is_store`, extra heat (`wood_tank_configured` / combi) | `wood_coil` / combi parity checked in `#4713`; `rp_cache` keys on `exo` bytes so combi flux never aliases |
| Optional sensors (`wood_tank_temperature`, `buffer_tank_temp_entity`, `humidity`, `solar_gains`) | Unchanged; `mean_humidity` / no-solar fallbacks in `_terminal_cost` and `_buffer_survival` preserved |
| `clamp_planned_levels` x `duty_switch_stop_probability` | Phase 1 memoizes matching per-descent warm calls in both clamped and unclamped modes; zero stops -> 1 descent |
| `comfort_temp_night < day` vs equal (weekday, weekend, holiday) | Setback steps one-sided above target; equal day/night across all profiles -> **null control** (byte-identical) |
| `price_shape` (`flat`, `summer_negative`, `winter_*`) | `flat`: `#4450`/`#4658` null; `summer_negative`: `#4450` drops overshoot, `#4570` adds DHW cert cell |
| `cop_partload_derate`, `second_source` | `_refill_law` and `_source_capped(..., plan_refill_price)` still wrap `_terminal_row_cost`; recursive `:6416` forwards `tail_floor` |

**Null control**: unconfigured keys (`mixing_valve_mode != smart_write`, equal day/night comfort across all profiles, `overshoot == 0`, `flat_prices`, `tail_floor=None`, zero `duty_switch_stop_probability`) stay byte-identical to `origin/main` `8178ae9f36`.

## 5. Evidence plan, by file

- **Failing-first tests**:
  - `tests/features.py`: `#4690` (5-tuple + `_build_result` grid draw), `#4450` (single/two-zone overshoot slope matches undershoot; update `R9-F2.1 P3` null arm at `:72241-72244`), `#4451` (setback `dev > 0` unpenalized, daytime `dev > 0` penalized, weekday/weekend/holiday no-setback null, `objective` vs `objective_batch` bit-identity with `setback_mask`), `#4586` (`_hold_plan(..., valve_write_configured=False)` yields empty `valve_target_schedule`), `#4658` (`_effective_refill_price` at `margin<=0`, mid, `>=scale`, `scale==0`, `flat_prices`; `margin_scale_k` uses `envelope_thermal_mass`; `_source_capped` + `_terminal_cost_batch` with `plan_price_fn`; `_settle_horizon` passes `tail_floor` while `_start_gap_cost` passes `None`; recursive `:6416` parity; update `_svr_valved` only if signature/spy expectation moves).
  - `tests/features_plan.py`: `#4590` (three cases: `space_op == space_un` matching `(dhw, exo, avail, box, bounds)` -> `6 -> 4`; `space_op != space_un` -> `6 -> 5`; divergent `dhw`/`exo` -> `6 -> 6` with zero false hits; bitwise-identical scores/arms/outputs; keep `R11-SEAM-solver-coopt` `:3625` green).
  - `tests/optimality.py`: `#4570` (`_CERT_DHW_CELLS` active; `_CERT_CLAIMS` measured on Linux + arm64).
- **Finder harnesses** (before/after from named refs): `c_ceiling_pricing.py` and `c_evening_sag.py` (`D17-k2`), `m4_valve.py` from `refs/heads/r12pre/find/D12-k2` `b2dc3eeb28` (`dr-1`: absent from `D12-k1` named in `REVERIFY.tsv`; prints `model_mode` without asserting `"manual"`), `terminal_credit.py` (`D2-k3`; record `room`, `slab`, `wide_band`, `flat_prices`, and chosen `p_immediate`), `h_duty_b1.py [--mode clamp]` (`D9-k1`), `m7_prototype.py` + `m7_p2_grid_draw.patch` (`D7-k1`), `p4_dhw_cert.py` (`D14-k2`), `shipj.py` (`D0-k1`) + `mpc.py --replan 4,8,16` (`D0-k2`).
- **Moving goldens & claims**: expect drift only on `overshoot > 0` (`negative_prices.json`), night setback (`flat_prices.json` if `dev > 0` after `day_end_hour`), or floor-bound ends (`winter_single_no_dhw.json`, `building_preset.json`, `winter_two_zone_no_dhw.json`). Declare every moved fixture in `tests/golden/claimed_drift.txt`. `valve_storage_smart_write.json` and `wood_two_tank_smart_write.json` stay byte-identical once `tests/golden.py:552,585` add `"mixing_valve_write_entity": "number.valve_write"`.
- **Mutation proof targets** (`mutant_run.py --probe --mutant '<file>:<line> LINE_REVERT'`): `_shipped_and_received` `drawn` line, `_comfort_terms_batch` overshoot L1 lines and `setback_mask` `np.where` line, `_comfort_terms` / `_cost_terms_batch` `setback_mask` forwarding lines, `optimizer.py:4961` `valve_write_configured` check, `_effective_refill_price` interpolation line, `_source_capped` `plan_refill_price` forward, and `_relaxed_plans` per-descent `rp_cache` hit branch.
- **Gates**: `python3 tests/structure.py` (no `tests/structure_budgets.json` regression), `python3 tools/audit/archscore/score.py --diff <BASE> HEAD`, `GOLDEN_MODE=drift`, scoped `tests/closure.py select`.

## 6. Hot files, serial position, carries, and splits

- **Hot files**: `custom_components/heatpump_optimizer/optimizer.py`, `custom_components/heatpump_optimizer/thermal_model.py`, `custom_components/heatpump_optimizer/strings.json` (roster typo: `strings.js`), `custom_components/heatpump_optimizer/translations/{da,de,en,fi,nb,sv}.json`, `docs/configuration.md`, `tests/optimality.py`, `tests/golden.py`, `tests/golden/claimed_drift.txt`, `tests/features.py`, `tests/features_plan.py`, `tests/guard_pins.py`, `tests/plants.py`.
- **Serial position**: `after: []`. Downstream dependents: `R12-NZONE-SOLVER`, `R12-CLASS-CLOSE-PRODUCT`.
- **Concurrent overlaps**: `handoff/r12-seam-solver-publish` (`b77631ceeb`: `optimizer.py:4239`, `:5844`, `strings.json:2879-2883`), `handoff/r12-seam-plant-shape` (`190e4f21ed`: `InstallCapability` / `probe_install`), `design/R12-NZONE-PHYSICS` (`bec77df6cb`: `zone_groups` / `nzone_active`), `design/r12-eval-regret-installs` (`8d3f0fbf31`: disjoint), `design/r12-seam-test-gates` (`3a2b0f28d2`: disjoint).
- **Carries owed** (out of scope here):
  - `R12-SEAM-config-validation`: optional refusal/warning in `config_flow.py` when `mixing_valve_mode == "smart_write"` lacks `mixing_valve_write_entity` (`#4586`).
  - `R12-SEAM-cycle` / `R12-SEAM-modes`: evaluate unpriced/budgeted `coordinator.py` auxiliary solves (`_maybe_refresh_price_tile`, `_maybe_run_fuse_advisor`) under learned duty stops, and add `_resolved_runs` (`optimizer.py:653,658`) to `d9-solves` / `msm` accounting (`#4590`).
  - Roster metadata: fix `strings.js` -> `strings.json` typo and confirm `#3785` `decision: orchestrator` (`ADR-R12-029`).
- **p1/p2 split**: none needed (no pinned grader modified in a restoring job).
- **Stop check**: no predecessor seam undecided; no brief item lacks a testable rule. Next step: `design-review.md` Round 2 at this ref's SHA.
