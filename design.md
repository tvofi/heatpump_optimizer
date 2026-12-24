# Design: R12-NZONE-SOLVER (Stage A zone groups in the solver)

**Revision 3**, answering `design-verdict/r12-nzone-solver` `6d84dbc382` on `d0490521c1`. Changed: the new table under 4, 4 itself, 6 (one sentence), 10 to 12, stack, sibling table, D12, evidence, decisions, carries. The rest stands as reviewed.

- **Read at:** the solver at `da424242e6` (#4871), which every `optimizer.py` line below cites; `origin/main` `9f4fa043ef`, which every other line cites. Umbrella: `design/r12-nzone-physics-reconcile` `78359e6f99`, approved at `e7a849395c`. ADR-R12-033 and ADR-R12-052 as amended at `d3822d5065`, approved at `bbf392a23d`.
- **No finder harness:** owner ruling 2026-12-21. The synthetic fixtures are named under Evidence.
- **Spike:** `spike.py` beside this note; every "measured" below, unless another source is named, is its output at `da424242e6`, Linux x86-64. It never merges.

## Stack and order

The fixer stacks on two handoffs that do not exist yet, **R12-NZONE-PHYSICS** and **R12-SEAM-solver-tank-credit**, and the body says `stacked on <head>`. Under them lie:

- the repaired schema, `handoff/r12-fix-nzone-schema` `ca6960e5ec` (its review was not published at this revision; `561637d958` alone is blocked);
- R12-SEAM-plant-shape-F, `handoff/r12-fix-plant-shape-f` `238dd63fe8`;
- #4859 (`1959104b71`, newest handoff `c8e0dd05b9`) and #4871 (`da424242e6`). They conflict in `optimizer.py`; whichever merges second resolves it.

Also in the same functions: #4879 changes `_publish_breach_reports` (stack on it if it is still open); #4854 conflicts with #4859 in `optimizer.py`; #4809 changes `OptimizationConfig`, which 4 extends. All three merge before this group starts. Tank-credit changes the tank rows and the held start of 5 and 6, so both are re-read at its merged diff before dispatch.

## Owning seam

`zone_solver.py` (new, pure, under 600 lines) owns the zone arithmetic of the cost, the stored heat and the reference thermostat. `optimizer.py` calls it. `rooms.py` owns the room lift. `zone_physics.py` owns the state step. `away.py` keeps the comfort rules of away, economy and an open window, and applies them per group. `whatif.py` and `price_tiles.py` each gain one line, in 4. `zone_solver.py` imports `zone_groups`, `batchmath` and numpy; it imports neither `optimizer` nor `thermal_model` at runtime. `coordinator.py` is not touched.

## Shape

**1. One zone table for legacy and configured houses.** `zone_table(p) -> tuple[Zone, ...]` reads `p.zone_groups or legacy_zone_groups(p)`. A `Zone` row holds id, air mass, learned UA, cost weight, solar share, internal-gain share, exposure factor, and slab mass and transfer (or None). Legacy rows carry the parameters' own figures, un-normalised, with cost weight 0.5 per floor. Configured rows carry normalised shares, with `area_share` as cost weight. The K = 2 branches then disappear instead of gaining a third arm.

Measured parity of the K-form against production, legacy K = 2 unless stated:

| Function | Cases | Differing bits |
|---|---|---|
| `_comfort_terms_batch`, both terms | 400 rows | 0 |
| `_stored_thermal_energy`, K = 1 and K = 2 | 3,000 each | 0 |
| `_thermostat_demand_two_zone` | 4,000 | 0 |
| `_comfort_terms_batch`, K = 1 penalty | 400 rows | 166 differ |

So the K = 1 comfort branch stays as it is: it multiplies one sum by the weight, the K-form multiplies two. `_thermostat_demand_single` also stays, because it does not clamp at zero. Parity needs plain left-to-right adds in the legacy order (slab, then airs; every undershoot, then every overshoot). Builtin `sum` is compensated and must not replace them, except in `_terminal_row_cost`, where it is already the contract.

**2. Arrays.** Air and slab trajectories are `[B, K, n+1]`; targets, floors, ceilings and bands are `[K, n]`. Sums go through the 2-D `row_sums` as `(B*K, n)`.

- `simulate_trajectory_batch` gains the keys `zones` and `zone_slabs` when `nzone_active`. `room` is the area-weighted mean, as on two floors today; `upper` is zone 0; `lower` is zone 1, or zone 0 at K = 1. The umbrella does not state this return, so it is a carry to PHYSICS.
- The scalar 8-tuple keeps its arity. With groups, `objective` is `objective_batch` on one row, so there is no second path to keep equal. `_build_result` takes its zones from the same one-row call, on both the space-only and the hot-water path.

**3. Comfort cost.** Per zone: the quadratic breach (10.0 under and over) and the pull use the cost weight; the linear breach pays the full `_COMFORT_FLOOR_L1 * _floor_l1_scale`. A small cold room is therefore not diluted, which is the reason `_comfort_terms` gives for two floors. Measured on one zone cut into K equal copies: quadratic 6702.25 at K = 1, 2, 8 and 32; linear 275.6 at K = 1 and 8819.1 at K = 32. The linear term grows with K by design. The split-house test below decides whether the solver tolerates it; if that test fails, stop and report.

**4. Per-group comfort: the group's own figures first, the house's rules second, an override last.**

Every reader and writer of the comfort figures between the options and the solver's arrays. "House" means the group follows through the config with no edit there.

| # | Site | Reads or writes | With groups |
|---|---|---|---|
| W1 | `OptimizationConfig.from_mapping` (`coordinator.py:3809`) | writes every figure from the options | also `zones` |
| W2 | `publish_config`, from the thermostat (`coordinator.py:4354`) | writes the live `target_temp` | before the bands: `zone_bands` is built from it at the next solve |
| W3 | `publish_config`, `comfort_weight` (`coordinator.py:10617`) | no temperature | house |
| W4 | `solve_bands` through `_solve_hubs(banded=True)` (`coordinator.py:6146`) | writes the banded figures: away, then economy and window | also `zone_bands` |
| W5 | `replace(..., holiday_dates=)` in `_solve_hubs` (`coordinator.py:6150`) | writes the calendar | house |
| W6 | `scratch_copies` (`whatif.py:116`, casts at 82) | writes the ask over W1 to W5: targets, bounds, day hours, weight | **the revise point**; below |
| W7 | the same, `comfort_ceiling` on the parameters (`whatif.py:132`) | writes the valve's default ceiling from `max_temp` | one valve, house |
| R1 | `price_tiles.specs` (`price_tiles.py:225`, called at `coordinator.py:10381`) | reads the banded targets, returns them one degree off | also returns `zone_shift_c` |
| R2 | `rooms.resolve` and `floor_limits` (`coordinator.py:6232`, `10977`) through `_comfort_at` (`rooms.py:285`) | target and floor per step | `zone_configs`, both calls; 10 |
| R3 | `_mold_floor_series` (`coordinator.py:6235`), capped at the options' target | writes the absolute floors | capped again per group in `_build_comfort_bounds`; 12 |
| R4 | `capped_mold_floors` (`coordinator.py:10978`), capped at the scratch target | the same for a what-if | the same |
| R5 | `floor_drop_c` (`coordinator.py:6236`), `away_floor_drops` (`slot_drivers.py:43`) | the drop, for attribution | the binding zone's; 9 |
| R6 | `_build_comfort_bounds` (5116, called at 4797 and 6423) | targets and bounds per step | `zone_configs`; the one place they become `[K, n]` |
| R7 | `config.target_temp` at 961, 3999, 4646, 4803, 5770, 6190, 6280, 6424, 6486, 6565 | the one target of demand, caps and reference | `zone_configs`; 5, 6, 7, 11 |
| R8 | `config.min_temp`, `max_temp` at 4211, 4217, 6663, 6664; `target_temp` at 6738 | published setpoints | house: one pump setpoint; per-zone lists stay empty |
| R9 | `job_key` (`whatif.py`) | the pickled job | the new fields are in it, so a kept live side is never reused across groups |

The other entries into W6 carry no comfort figure: the fuse advisor (`coordinator.py:8729`) and the cap tile ask a power cap, `debugger.py:531` asks nothing. Readers of the **unbanded** config (`delivered_floor_c`, `comfort_lookup`, `early_cutoff.py:262`, `coordinator.py` 4187 to 4194, 7985, 8955, 10687 and 10800, the scenario backfill) see neither bands nor overrides and are in the sibling table.

**The rule.** `OptimizationConfig` gains three fields with legacy defaults: `zones: tuple[ZoneComfort, ...] = ()` (id, rooms, the four stored figures or None), `zone_bands: tuple[dict[str, float], ...] = ()` and `zone_shift_c: float = 0.0`.

*Writing.* `own_figures(config, zone, away_target, widen_by)` in `zone_solver.py` returns **only the fields a figure stored by the group decides**. `solve_bands` adds `zone_bands`, one entry per zone, when `zones` is not empty; `_solve_hubs` already splats that dict into `replace`.

| The group stores | Fields in its entry |
|---|---|
| nothing | none: the entry is empty and the group **is** the house |
| a day figure | `comfort_temp_day`, `target_temp`, and the weekend and holiday day figure where the house has one |
| a night figure | the same three for the night |
| a minimum | `min_temp`; `unwidened_min_temp` when a rule widens |
| a maximum | `max_temp` |

Order inside an entry, as reviewed in revision 2: own figure, clipped to the group's bounds; weekend and `target_temp` moved by the group's distance from the house's everyday figure; holiday `min(house holiday, own)`; away `min(own, away target)`; widening `min(floor, max(15, floor - sum(widen_by)))` on a stored minimum. The spike asserts that all 15 cases of revision 2's table come out the same (`spike.py <checkout> comfort`). One exception of revision 2 is gone: a group without figures now equals the house in every mode, also when the away target is above the house's comfort.

Floors through the real `solve_bands` and `get_temp_bounds`, day / night. "Cold" stores minimum 16, "warm" 21, "store" 13; their day targets are 17, 22.5 and 14:

| Case | House | Group |
|---|---|---|
| No mode, cold | 19.0 / 18.5 | 16.0 / 15.5 |
| Economy, cold | 17.5 / 17.0 | 15.0 / 15.0 |
| Economy, house 17, cold | 15.5 / 15.0 | 15.0 / 15.0 |
| Economy and window, cold | 16.5 / 16.0 | 15.0 / 15.0 |
| Economy, store (already under 15) | 17.5 / 17.0 | 13.0 / 12.5 |
| Away at 16: cold; warm; store | 16.0 / 15.5 | 16.0 / 15.5; 16.0 / 15.5; 13.0 / 12.5 |
| Away at 16 and economy, cold | 15.0 / 15.0 | 15.0 / 15.0 |
| Holiday 17 / 16: cold; warm | 17.0 / 16.0 | 16.0 / 15.5; 17.0 / 16.0 |

A bound the group does not store keeps 0.5 K, `raised_floor`'s own gap, from the one it does (item ns-9):

| Group | House | Floor / ceiling |
|---|---|---|
| minimum 24 | maximum 23 | 24 / 24.5 |
| maximum 18 | minimum 19 | 17.5 / 18 |

*Reading.* `zone_configs(config)` returns one `replace`d config per zone, at every read:

1. A field in the entry: the entry's figure, plus `zone_shift_c` on a target. Where no bands were applied, `own_figures(config, zone, None, ())` stands in for the entry.
2. A field the group's figures decide and the entry lacks (a weekend figure the house does not have): None.
3. Any other field: **the config's own value, override included**, clipped to the bounds the group stores. The clip is taken before the shift, `clip(v - zone_shift_c) + zone_shift_c`, so a shifted target is not clipped back. A holiday figure is clipped only at the maximum.

`get_comfort_temp`, `get_temp_bounds`, `raised_floor` and `away_floor_drops` then serve each group unchanged. No figure of the house is frozen in `zone_bands`, so a later writer cannot be missed by a group that follows the house.

**How an override reaches a group.** Two different questions pass through `scratch_copies`:

| Ask | Means | Group without the figure | Group with its own |
|---|---|---|---|
| Card or `simulate_plan`: "day 19" | save this house setting | takes 19 | keeps its own figure, as after a save |
| Degree tile: "one degree lower" | the whole house one degree | takes the house's shifted figure | its figure moves one degree |

A tile cannot say the second with absolute house figures, so `price_tiles.specs` adds `"zone_shift_c": -1.0` or `1.0` to its two degree asks when `zones` is not empty, and `OVERRIDE_CONFIG_CASTS` gains `("zone_shift_c", float)`. `scratch_copies` itself does not change. The service schema has no such key and refuses it, so only the tile can ask it. The key appears in the tile's published `overrides`; `store.py:667` admits any numeric key there, and the card reads only `target_temp`. On a house without groups neither key nor field value changes. `specs` and `solve_bands` read `getattr(config, "zones", ())`, because tests pass both a plain namespace.

Measured through the real `solve_bands`, `price_tiles.specs` and `scratch_copies` (`spike.py <checkout> override`, the same at both commits read). Day target / day floor / night floor; "own" stores 16, 17 and 16.5 (minimum, day, night):

| Ask | House | No figures | Own | Minimum 22 only |
|---|---|---|---|---|
| Plan | 21 / 19 / 18.5 | 21 / 19 / 18.5 | 17 / 16 / 15.5 | 22 / 22 / 21.5 |
| Tile, one degree lower | 20 / 19 / 18.5 | 20 / 19 / 18.5 | 16 / 16 / 15.5 | 21 / 22 / 21.5 |
| Tile, one degree higher | 22 / 19 / 18.5 | 22 / 19 / 18.5 | 18 / 16 / 15.5 | 23 / 22 / 21.5 |
| Not away, minimum 18, day 19 | 19 / 18 / 17.5 | 19 / 18 / 17.5 | 17 / 16 / 15.5 | 22 / 22 / 21.5 |
| Away at 16 | 16 / 16 / 15.5 | 16 / 16 / 15.5 | 16 / 16 / 15.5 | 16 / 16 / 15.5 |
| Away at 16, minimum 18, day 19 | 19 / 18 / 17.5 | 19 / 18 / 17.5 | 16 / 16 / 15.5 | 19 / 16 / 15.5 |

Over 64 groups (every subset of the four figures at four levels), two schedules and six modes:

- 0 of 1,536 tile asks fail to move **every** target of a group by exactly its degree with its floor and ceiling still. Without `zone_shift_c`, 1,308 fail.
- 0 groups without figures differ from the house, over six asks and all modes. No floor stands over its ceiling.
- On a house that is not away, 0 of 896 answers differ from saving the same settings and solving again.

Two consequences, accepted. An ask priced **while away** leaves the group's own figures at the away level, while the house takes the asked figure outright, as today. And moving the house's everyday target moves the weekend figure of a group with its own day figure the other way, because that figure is kept as a distance; saving does the same.

The return annotation of `solve_bands` becomes `dict[str, Any]`, which `_solve_hubs`' `dict[str, float]` variable should accept (mypy not run here; the fixer runs it). `coordinator.py` is not edited.

**5. Stored heat.** `_stored_thermal_energy`, the building rows of `_terminal_cost`, `_settlement_caps`, `slab_settlement_cap`, `_house_ua_kw_per_c` and `_buffer_charge_ceiling` read the table. `hold_demand_kw`, `_buffer_charge_ceiling` and the heat loss in `_analyze_forecast_trajectory` multiply the summed UA by one house target today. With groups their demand is `sum_k UA_k * (target_k - out)`, so a summed UA alone does not cover them. Each air store is capped at its own target and each slab at the temperature that sustains its own zone. Tank rows are unchanged.

**6. Reference thermostat: every demand call takes a `[K]` target.** One K-form of `_thermostat_demand_two_zone`, with exchange `sum_j G[k][j] * (T_j - T_k)`, serves all of them. `_floor_demand_terms` returns one row per zone.

| Call (at `da424242e6`) | Target it passes with groups |
|---|---|
| `_compute_baseline_power`, each step (6494) | the zones' own schedule targets at step i |
| `_thermostat_held_state`, `need` (1120) | the held state's own zone temperatures, one per zone |
| `_held_unreachable`, `made` (1228) | the same vector |
| `_held_zones` (1076) | the temperatures it sets |

The two held calls pass `h.room_temperature` today. That works only while every zone stands at it, so that the pull-back is zero. Passing the held zones' own vector keeps it zero for any targets. Measured on two equal zones at -5 °C, no sun:

| Target of zone 1 against zone 0 | Own vector | Scalar, direct zones | Scalar, slab zones |
|---|---|---|---|
| 0 (null) | 4.68 kW | 4.68 | 4.68 |
| -2 K | 4.50 | 40.68 | 129.00 |
| +1 K | 4.77 | 1.74 | 1.74 |

Two more rules follow from unequal targets, both measured:

- **A held slab includes the exchange.** `_held_zones` sets slab k to `T_k + max(0, U_k (T_k - out) - gains - exchange) / k_slab`. Without the exchange term, the -2 K slab house reads 32.34 kW instead of 4.50.
- **A sag caps, it does not shift.** `_held_bisected` sets zone k to `min(target_k, T)` and bisects T from `min(outdoor, coldest target)` to the warmest target. At the low end all zones are level and need nothing, which the bisection relies on. Without sun and internal gains the need never falls as T rises. With unequal gains it can (item ns-8: in 1,597 of 5,000 random houses, by up to 1.68 kW), so the bisection still ends on a state the step can hold, but not always on the highest one. With a common shift instead, targets 21 and 16 still need 3.00 kW at the low end. Equal targets give today's path exactly.

`_baseline_target`, `_baseline_targets`, `_held_reference`, `_start_gap_cost`, `_settle_horizon` (`reference_targets`) carry `[K, n]`, or `[K]` for one step. `reference_day` keys its dict by the day's targets and `schedule_days` compares two weeks with `==`, so with groups each step is a tuple of K floats and the week a list of them; the slicing `week[k:k + day]` then works as it is (item ns-12).

**7. Settlement.** `_settlement_schedule` books stored heat from all zones. With groups, its one `targets` list (961) becomes `[K, n]`. `comfort_kw` is the sum over zones of zone k's steady need at **its own** target less that at its own delivered midpoint, each floored at 0 before the difference, as today. A plan that holds targets of 21 and 16 exactly then has a shortfall of 0; against the house's one target it would read 0.45 kW (thermal, before the COP). A legacy two-floor house keeps today's slab-floor-only figure, because changing it would move published history. `comfort_kw` is shown beside the saving and never netted from it, so `REFERENCE_BASIS` stays as it is and `ledger.py` needs no edit.

**8. Result.** `OptimizationResult` already has a *method* `zone_trajectories(two_zone)`, called at `coordinator.py` 3220 and 4906. The umbrella's *field* of that name would collide with it. The new field is `zone_temps: dict[str, list[float]]`, keyed by group id in group order and empty on a legacy house. `sensor_trajectory` returns zone 0 when it is filled, so its coordinator callers stay right without an edit.

**9. The binding zone.** Five readers judge one room against one floor: `classify_space_steps`, `mark_room_floor`, `space_drivers`, `_publish_breach_reports` and the pin release in `_safety_release_steps`. With groups they receive `binding_view(h, zones)`: per step, the zone with the least margin over its own floor, and that zone's bounds and lift. Legacy houses pass what they pass today. At a step where the binding zone changes, `space_drivers` compares the old zone's temperature with the new zone's floor; it is attribution only. `away_floor_drops` is called on the binding zone's config, with that zone's own drop: its own minimum less its floor after step 2 of 4.

**10. Room lift.** `resolve` runs once per group, on that group's readings, config from `zone_configs` and zone temperature. A what-if passes its scratch config here too, so the lift's cap under the target follows the ask. The outer `HeldLift` stays the largest one, for publishing, and gains `groups: tuple[HeldLift, ...] = ()`. `floor_limits` returns the confidence margins unchanged and a new `zone_lifts` `[K, n]`, which `SolveLimits` gains; both coordinator calls already splat that dict. A room in no group lifts nothing. A group without quorum lifts nothing and does not block the others. `resolve` takes `zone_temps=None`; with groups and no zone temperatures it answers the existing gate `house_unknown`.

The lift goes live only when CYCLE-SURFACE passes `zone_temps=state.zone_temperatures` and `two_zone=params.two_zone_enabled and not params.nzone_active`. A legacy two-floor house keeps the `two_zone` gate: its list still does not say which floor a room is on.

**11. Multi-zone predicate.** `ThermalParameters.multi_zone` (two floors, or more than one group) replaces the raw flag in the `buffer_modelled` calls, `_space_only_starts`, `_dhw_space_starts`, `_held_at_valve_top` and the standing-loss line of `_thermostat_demand`. `_space_only_starts` also takes one `target` (5769), used only for the share of the reference the wood tank covers (2314). With groups it receives the mean of the groups' targets weighted by UA (item ns-11).

**12. Mold floor.** `min_temp_floors` arrives as one series, already capped at the house's target. In a store room at 14 °C it would hold the room above its own target. Per group the floor is `min(series, cap)`, where the cap is the group's `target_temp` **before** away, so the guard is not disarmed by leaving. `own_figures` returns it as `mold_cap_c` for a group with any stored figure, and `zone_shift_c` moves it with the target, as a tile moves the house's cap. A group without figures keeps the house's series. A group warmer than the house keeps the house's cap too, since the series arrives already cut (item ns-10).

```mermaid
sequenceDiagram
  participant C as coordinator.py
  participant R as rooms.py
  participant O as optimizer.py
  participant P as zone_physics.py
  participant Z as zone_solver.py
  C->>R: readings, zone temperatures
  R-->>C: margins, zone_lifts [K, n]
  C->>O: SolveInputs
  O->>Z: zone_table(p), bounds [K, n]
  loop each gradient batch
    O->>P: power [B, n]
    P-->>O: zones, zone_slabs [B, K, n+1]
    O->>Z: comfort and terminal cost
  end
  O-->>C: result with zone_temps
```

## Round 13 boundary

Ruled 2026-12-24 (ADR-R12-033 as amended): `adjoint_q_gradients`, `allocate_group_heat_qp` and `StepOperators.step_matrices` are not built in this round and are owed to no later group. Whoever first needs one builds it with its caller. What this group keeps for them: the building cost is a function of `(zones, zone_slabs)` only, and power costs are a function of power only.

## Alternatives that lost

- **A third `nzone` arm beside the two legacy arms.** Every rule would then have three copies; the parity table shows one form serves two of them.
- **Averaging the linear breach over K.** At K = 32 a cold room would pay 1/32 of the price. `_comfort_terms` records that half price already let the solver buy the breach back.
- **Absolute group bounds.** Written over the finished config, they undo economy, away and holiday.
- **Finished figures per group in `zone_bands`** (revision 2). An override made after `solve_bands` moved only the house.
- **Recomputing `zone_bands` inside `scratch_copies`.** A banded config no longer holds the figures before away, so the weekend distance cannot be recovered; and every later writer would have to remember the same call.
- **A tile that shifts groups through house figures alone** (own figure plus the house's change). It is right for a tile and wrong for the card: "day 19" would then lower a group that a save leaves alone.
- **Offsets on the finished config** (revision 1). They run past the 15 °C stop and the away target; table in 4.
- **Handing the solver the widening and the away state.** The optimizer would then own a second copy of `solve_bands`' rules.
- **A ninth tuple element from `simulate_trajectory`.** It breaks every fixed-arity unpack, in tests as well.
- **Applying the lift inside the optimizer.** The gates and the held state live in `rooms.py`; a second owner would need them too.

## Sibling sites

`git grep -nE 'two_zone|upper_temp|lower_temp|upper_floor|lower_floor' da424242e6 -- custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/rooms.py`

| Site | Disposition |
|---|---|
| The functions named in 3 to 9 and 11 | covered |
| `hold_demand_kw`, `_analyze_forecast_trajectory`, `_buffer_survival`, `_buffer_charge_ceiling` | covered by the summed demand in 5 |
| `_thermostat_held_state`, `_held_unreachable`, `_held_zones`, `_held_bisected`, `_held_reference` | covered in 6 |
| `_held_at_valve_top` | the PHYSICS `valve_top_equilibrium` returns K zones; its `need_kw` is the held call in 6 |
| `_zone_setpoints`, `_build_result`, `_settlement_schedule`, `zone_trajectories` on a house that stores groups **and** still has `two_zone_enabled` | groups are tested before the two-floor flag; own test |
| `away.solve_bands`, `_setback_fields`; `whatif.scratch_copies`; `price_tiles.specs` | covered in 4 |
| `whatif.capped_mold_floors`, `_mold_floor_series`, `_build_comfort_bounds` | covered in 12; the first two unchanged |
| `whatif.reference_days`, `schedule_days`, `steady_pair`, `job_key` | read the optimizer built on the scratch config; tuples in 6, otherwise unchanged |
| `away.delivered_floor_c`, `floor_drop_c`, `comfort_lookup`; `early_cutoff.py` 262; `coordinator.py` 8968 | one house figure for rails and views: CYCLE-SURFACE |
| `scenario_savings.py` 440 | reads the house's schedule only; unchanged |
| `_deduct_room_heat`, `_replay_end_state`, `_settlement_schedule` room heat | two columns become K; `_replay_end_state` indexes columns 0 and 1 by hand |
| `_zone_setpoints` | returns empty lists with groups; per-group setpoints are Round 13 |
| `rooms.house_c`, `measured_c`, `whole_c`, `advance`, `whole_since` | unchanged: they ask for one house figure, and the caller passes the flag |
| `coordinator.py` `_sim_coldest`, battery view, `_apply_result_payload` | CYCLE-SURFACE |

The demand and target sites come from a second command: `git grep -nE '_thermostat_demand|_floor_demand|_held_|_baseline_target|get_temp_bounds|get_comfort_temp|target_temp' da424242e6 -- custom_components/heatpump_optimizer`. The table in 4 comes from a third: `git grep -nE 'solve_bands|scratch_copies|specs\(|publish_config|_opt_config|floor_limits|mold_floor|\.(target_temp|min_temp|max_temp|comfort_temp_day|holiday_dates|unwidened_min_temp)' 9f4fa043ef -- custom_components/heatpump_optimizer`.

Class checks: `N-leaf-imports-solver` (imports above), `N-unordered-tiebreak` (binding zone ties go to the lowest index), `N-duplicated-rule` (one table), `N-silent-zero` (missing zone temperatures gate the lift by name).

## D12 matrix

"Same" means bit-identical to the base.

| Setup | No groups stored (null control) | Groups stored |
|---|---|---|
| K = 1 | Same | No tank modelled without a valve; one zone, the group's own band |
| K = 2 to 32 | Same (two floors) | Table, bounds and lift per group |
| Buffer: none, small, store | Same | One tank row; its cap uses the summed demand of 5 |
| Valve: none, manual, smart read, smart write, slab direct | Same | Cost reads zones only; the reference's valve top comes from PHYSICS |
| Wood tank absent, present | Same | Wood row unchanged in the settlement, still absent from the objective |
| Hot water off, separate, combi | Same | Both solve paths take zones from the one-row batch call |
| Hybrid source absent, present | Same | `_source_capped` wraps the K-row terminal cost |
| Room heat source absent, present | Same | K columns |
| Room list absent | Same | No lift |
| Room list present, lift off | Same | No lift, gate `disabled` |
| Room list present, lift on | Same; two floors stay gated | Lift per group; ungrouped rooms ignored |
| Group sensor absent, present | Same | Zone temperature comes from the state; none gates the lift |
| Solar and humidity sensors absent, present | Same | Solar by `solar_share`; humidity unchanged |
| Economy, open window | Same | Each group's own floor is widened: the widening stops at 15 °C, and a floor already under 15 °C stays; no lift |
| Away, holiday | Same | The target caps every group: a warmer one comes down to it, a cooler one keeps its own figures; no lift |
| What-if from the card or the service, away or not | Same | A group follows the house where it stores no figure, and keeps the figure it stores |
| Price tiles: one degree | Same, no new key | Every target of every group moves one degree; floors stay |
| Mold guard | Same | Capped at each group's own target |
| Boost | Same | No band change from this group |

## Evidence

| What | Where | Fails today because |
|---|---|---|
| K = 4 with different bands: only the cold group's floor rises; an ungrouped cold room lifts nothing | `tests/features_plan.py` | no `zone_lifts` |
| Group floors equal the case table in 4, every row, and targets the spike's output for it, through the real `solve_bands`; the group without figures equals the house (null) | `tests/features_plan.py` | no `zone_bands` |
| **Degree tiles:** the asks of `price_tiles.specs` on a record from `_solve_hubs(banded=True)`, sent through `scratch_copies`, move the target of **every** group by one degree and no floor: groups with none, some and all figures; plain, economy, away. Null: the house without groups gets today's asks, key for key | `tests/features_plan.py` | no groups; with revision 2's bands, 0 of the groups move |
| **Asks:** the six rows of 4's table through `scratch_copies`; not away, an ask equals the same setting saved | `tests/features_plan.py` | as above |
| The two one-bound groups of 4 keep the floor 0.5 K under the ceiling | `tests/features_plan.py` | no `own_figures` |
| Mold series 18 °C: a group with target 14 is held at 14, also while away; a group without figures at 18 | `tests/features_plan.py` | one series |
| Two groups with targets 21 and 19: the held state draws its steady need, direct and slab, valved and not; the equal-target house is the null | `tests/features_plan.py` | no groups in the reference |
| The same house, **equal gains**, with too small a pump: the held state is the highest one the step can hold, no zone above its own target | `tests/features_plan.py` | as above |
| A plan delivering each group its own target has `comfort_kw` 0 | `tests/features_plan.py` | one target list |
| Groups stored while `two_zone_enabled` is true take the group arm | `tests/features_plan.py` | no group arm |
| Split house: one zone cut into K = 2, 8, 32 equal, equally coupled groups gives the K = 1 plan's cost and temperatures, on a day **on which the floor binds** as well as on one without a breach (where the linear term is 0 and decides nothing); the fixer sets the tolerance from the K = 1 solve's own spread over BLAS kernels | `tests/features_plan.py` | no groups in the solver |
| `zone_temps` keyed in group order; breach report names the worst zone, not zone 0 | `tests/features_surface.py` | no field |
| K-form against the pre-move functions, frozen as literals | `tests/features_plan.py` | null control: green at both ends |

- **Null control:** every value-bearing fixture under `tests/golden/` stays byte-identical and both claim files stay untouched. Perturbation that must redden it: legacy cost weight 0.5 changed to the area ratio.
- **Mutation targets:** the full-price linear term; legacy weight 0.5; the offset added after `solve_bands` (must redden the floors row); an entry that holds every field, as in revision 2 (must redden the tile and ask rows); the `zone_shift_c` cast removed, or the key left out of `specs`; the shift applied before the clip; the group's own field read from the config; the 0.5 K gap; the mold cap taken after away; the `min` of the away cap; `max(15, ...)` per group; the scalar target in each held call; the exchange in the held slab; the house target in `comfort_kw`; the ungrouped-room filter; the least-margin choice; the exchange sign; `multi_zone`'s `> 1`.
- **Cost:** the K = 32, B = 97, n = 96 comfort term took 3.6 ms a call. The fixer reports whole-solve time at K = 1, 2, 4, 8, 16 and 32 under one BLAS thread.
- **Ratchets:** no raise. Moving the bodies out should lower `class_excess_loc` and `module_excess_loc`; the fixer measures both.
- **Registration:** `zone_solver.py` goes into `tests/closures.json` and the module tree of `docs/architecture.md`.

## Carried finding: flat price, one zone, valved

**Half (a), the host-dependent test: already done by #4871.** At `da424242e6` the strict xfail reads `_fixed_charge`, two fixed plans with no solve. It gives the same figures on the two kernels tried: settlement +1.1661, objective +1.0789, both above zero. R12-NZONE-SOLVER owes nothing here.

**Half (b), why hosts differ: reproduced on Linux by changing only the BLAS kernel** (`OPENBLAS_CORETYPE`).

| Kernel | `main` `7fb57fa32c` | #4871 `da424242e6` |
|---|---|---|
| Haswell, SkylakeX | buffer 26.60 to 48.2 °C, saving 1.6533, objective 19.614 | buffer stays 26.60 °C, saving 0, objective 21.127 |
| Prescott, Nehalem | buffer stays 26.60 °C, saving 0, objective 21.127 | the same |

Both plans are places where the descent stops, and rounding in the kernel picks one. The pre-heat scores better only because `_terminal_cost` and `_deferred_energy_cost` value the tank's heat at the COP of its cap temperature. Priced at the COP of the tank's end temperature, the same charge loses money: -0.0677 and -0.1328. #4871 no longer ships the pre-heat on these four kernels, but the over-credit is still in both functions, so another day can still ship it.

## Decisions

- **Settled by ruling:** the three functions above; the tank over-credit is R12-SEAM-solver-tank-credit; the edge to R12-SEAM-money-settlement is replaced by one to that group (ADR-R12-052). If the held start leaves tank-credit, the settlement edge comes back.
- Nothing is open for the orchestrator.

## Carries

- `Carry: R12-NZONE-PHYSICS`: return `zones` and `zone_slabs`, with `room`, `upper` and `lower` as in 2; take K columns of room heat; add `multi_zone`; start from `room_temperature` when `zone_temperatures` is None.
- `Carry: R12-NZONE-CYCLE-SURFACE`: `away.delivered_floor_c` holds one house floor for the pump and power-guard rails; with groups it needs each group's own, through `zone_configs` (review item ns-6). `coordinator.py` 8968 and `early_cutoff.py` 262 read one house figure as well.
- `Carry: R12-NZONE-CYCLE-SURFACE`: the two arguments in 10, with the end-to-end lift test; `_sim_coldest` over `zone_temps`; K columns from `room_source.py`; the room-lift row in `docs/configuration.md`, once the lift is live.
- `Carry: R12-NZONE-CARD-DOCS`: the what-if editor asks for house settings. A group with its own figure does not follow them, and the editor should say so when groups are stored.
- `Carry: R12-NZONE-CYCLE-SURFACE`: read, not run: while away the live plan caps the mold floor at the options' target, but the what-if caps it at the banded target (`coordinator.py:10978`), so a what-if made while away drops part of a floor its own baseline holds. It is so on `main` without groups; re-measure before fixing.
- **Received, no longer matching the code:** the umbrella tells this group to inherit `setback_mask` (#4451) and `tail_floor` / `plan_price_fn` (#4658). Neither is in the signatures at `da424242e6`. Re-read #4871's merged diff before dispatch.
- **Review items:** ns-1 is under Stack; ns-2 in the sibling table; ns-3 in 5; ns-4 in 4; ns-5 under Evidence; ns-6 above; ns-7 under Stack; ns-8 and ns-12 in 6; ns-9 in 4; ns-10 in 12; ns-11 in 11.
- **Text findings on the roster row:** this note changes docstrings in `away.py` (`solve_bands`), `whatif.py` (the module's "SCRATCH COPIES" paragraph), `price_tiles.py` (`specs`), `rooms.py` (`gate`, `house_c`) and `optimizer.py` (`_comfort_terms`, `_settlement_schedule`). The fixer checks each listed finding against those sentences and names any it rewrites.
