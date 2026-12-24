# Design: R12-NZONE-SOLVER (Stage A zone groups in the solver)

- **Read at:** `origin/main` `7fb57fa32c`; the solver at `da424242e6` (#4871), which every `optimizer.py` line below cites. Umbrella: `design/r12-nzone-physics-r2` `b41ce49608`, approved at `a1f56321c9`. ADR-R12-033 at `plan/r12` `61dfc5f71a`.
- **No finder harness:** owner ruling 2026-12-21. The synthetic fixtures are named under Evidence.
- **Spike:** `spike.py` beside this note; every "measured" below is its output at `da424242e6`, Linux x86-64. It never merges.

## Stack and order

The fixer stacks on the R12-NZONE-PHYSICS handoff. That does not exist yet; it stacks on `r12-fix-nzone-schema` `561637d958` and on #4859 `1959104b71`. It also needs #4871 `da424242e6`. The body says `stacked on <head>`.

- #4859 and #4871 conflict in `optimizer.py` (`git merge-tree`). Whichever merges second resolves it; this group starts after both.
- #4879 changes `_publish_breach_reports`, which this group also edits: stack on it if it is still open. #4854 and #4809 change other functions of `optimizer.py`; merge order covers them.
- R12-SEAM-modes merged as #4857. No pull request titled R12-SEAM-money-settlement was found; the orchestrator confirms that `after` edge before dispatch.

## Owning seam

`zone_solver.py` (new, pure, under 600 lines) owns the zone arithmetic of the cost, the stored heat and the reference thermostat. `optimizer.py` calls it. `rooms.py` owns the room lift. `zone_physics.py` owns the state step. `zone_solver.py` imports `zone_groups`, `batchmath` and numpy; it imports neither `optimizer` nor `thermal_model` at runtime. `coordinator.py` is not touched.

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

**4. Per-group comfort.** `OptimizationConfig` gains `zones: tuple[ZoneComfort, ...] = ()`, set in `from_mapping`. Each entry holds the group's rooms and its offsets from the *entry's* day, night, minimum and maximum. `zone_configs(config)` returns one `replace`d config per group, with the offset added to the everyday, weekend, holiday and `unwidened_min_temp` figures. `get_comfort_temp`, `get_temp_bounds` and `raised_floor` then serve each group unchanged. Economy, away and holiday already act through the config, so they move every group once. An absolute group figure would undo them. Clip a group's target to its own ceiling: the schema check compares only the figures the group itself stores.

**5. Stored heat.** `_stored_thermal_energy`, the building rows of `_terminal_cost`, `_settlement_caps`, `slab_settlement_cap`, `_house_ua_kw_per_c` and `_buffer_charge_ceiling` read the table. Each air store is capped at its own target and each slab at the temperature that sustains its own zone. Tank rows are unchanged.

**6. Reference thermostat.** One K-form of `_thermostat_demand_two_zone`, with exchange `sum_j G[k][j] * (T_j - T_k)`. `_held_zones` holds zone k at the bisected temperature plus its target offset, so a sag is common to all zones. `_floor_demand_terms` returns one row per zone.

**7. Settlement.** `_settlement_schedule` books stored heat from all zones. With groups, `comfort_kw` is the sum over all zones. A legacy two-floor house keeps today's slab-floor-only figure, because changing it would move published history. `comfort_kw` is shown beside the saving and never netted from it, so `REFERENCE_BASIS` stays as it is and `ledger.py` needs no edit.

**8. Result.** `OptimizationResult` already has a *method* `zone_trajectories(two_zone)`, called at `coordinator.py` 3220 and 4906. The umbrella's *field* of that name would collide with it. The new field is `zone_temps: dict[str, list[float]]`, keyed by group id in group order and empty on a legacy house. `sensor_trajectory` returns zone 0 when it is filled, so its coordinator callers stay right without an edit.

**9. The binding zone.** Five readers judge one room against one floor: `classify_space_steps`, `mark_room_floor`, `space_drivers`, `_publish_breach_reports` and the pin release in `_safety_release_steps`. With groups they receive `binding_view(h, zones)`: per step, the zone with the least margin over its own floor, and that zone's bounds and lift. Legacy houses pass what they pass today. At a step where the binding zone changes, `space_drivers` compares the old zone's temperature with the new zone's floor; it is attribution only.

**10. Room lift.** `resolve` runs once per group, on that group's readings, group config and zone temperature. The outer `HeldLift` stays the largest one, for publishing, and gains `groups: tuple[HeldLift, ...] = ()`. `floor_limits` returns the confidence margins unchanged and a new `zone_lifts` `[K, n]`, which `SolveLimits` gains; both coordinator calls already splat that dict. A room in no group lifts nothing. A group without quorum lifts nothing and does not block the others. `resolve` takes `zone_temps=None`; with groups and no zone temperatures it answers the existing gate `house_unknown`.

The lift goes live only when CYCLE-SURFACE passes `zone_temps=state.zone_temperatures` and `two_zone=params.two_zone_enabled and not params.nzone_active`. A legacy two-floor house keeps the `two_zone` gate: its list still does not say which floor a room is on.

**11. Multi-zone predicate.** `ThermalParameters.multi_zone` (two floors, or more than one group) replaces the raw flag in the `buffer_modelled` calls, `_space_only_starts`, `_dhw_space_starts`, `_held_at_valve_top` and the standing-loss line of `_thermostat_demand`.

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

The building cost is a function of `(zones, zone_slabs)` only, and power costs are a function of power only. So `dJ/dx` is `[n+1, 2K]`, and one backward sweep over `StepOperators` gives `dJ/dQ` as `[n, K]`. Measured on the umbrella's Schur step, without tank or valve: K = 32, n = 96, worst error 4.8e-6 against central differences where the largest gradient entry is 57.7. One sweep took 0.55 ms; a forward-difference gradient of the same cost took 1.7 s, unbatched.

**This departs from the umbrella.** It asks this group to ship `adjoint_q_gradients` and an `allocate_group_heat_qp` that raises. Nothing in Stage A calls either. `tests/structure.py`, run with an uncalled function and an uncalled method planted in `zone_solver.py`, fails `dead_top_level_symbols` and `dead_methods`, and no budget may be raised. Both land in Round 13 with their caller. The spike's part D is the starting code.

## Alternatives that lost

- **A third `nzone` arm beside the two legacy arms.** Every rule would then have three copies; the parity table shows one form serves two of them.
- **Averaging the linear breach over K.** At K = 32 a cold room would pay 1/32 of the price. `_comfort_terms` records that half price already let the solver buy the breach back.
- **Absolute group bounds.** They undo economy, away and holiday, which act by moving the config.
- **A ninth tuple element from `simulate_trajectory`.** It breaks every fixed-arity unpack, in tests as well.
- **Applying the lift inside the optimizer.** The gates and the held state live in `rooms.py`; a second owner would need them too.

## Sibling sites

`git grep -nE 'two_zone|upper_temp|lower_temp|upper_floor|lower_floor' da424242e6 -- custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/rooms.py`

| Site | Disposition |
|---|---|
| The functions named in 3 to 9 and 11 | covered |
| `hold_demand_kw`, `_analyze_forecast_trajectory`, `_buffer_survival` | covered through `_house_ua_kw_per_c` |
| `_deduct_room_heat`, `_replay_end_state`, `_settlement_schedule` room heat | two columns become K; `_replay_end_state` indexes columns 0 and 1 by hand |
| `_zone_setpoints` | returns empty lists with groups; per-group setpoints are Round 13 |
| `rooms.house_c`, `measured_c`, `whole_c`, `advance`, `whole_since` | unchanged: they ask for one house figure, and the caller passes the flag |
| `coordinator.py` `_sim_coldest`, battery view, `_apply_result_payload` | CYCLE-SURFACE |

Class checks: `N-leaf-imports-solver` (imports above), `N-unordered-tiebreak` (binding zone ties go to the lowest index), `N-duplicated-rule` (one table), `N-silent-zero` (missing zone temperatures gate the lift by name).

## D12 matrix

"Same" means bit-identical to the base.

| Setup | No groups stored (null control) | Groups stored |
|---|---|---|
| K = 1 | Same | No tank modelled without a valve; one zone, the group's own band |
| K = 2 to 32 | Same (two floors) | Table, bounds and lift per group |
| Buffer: none, small, store | Same | One tank row; its cap uses the summed UA |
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
| Economy, away, holiday, boost | Same | Every group moves by the house's own change; no lift in economy, away or holiday |

## Evidence

| What | Where | Fails today because |
|---|---|---|
| K = 4 with different bands: only the cold group's floor rises; an ungrouped cold room lifts nothing | `tests/features_plan.py` | no `zone_lifts` |
| Economy lowers a group with its own minimum | `tests/features_plan.py` | no group config |
| Split house: one zone cut into K = 2, 8, 32 equal, equally coupled groups gives the K = 1 plan's cost and temperatures; the fixer sets the tolerance from the K = 1 solve's own spread over BLAS kernels | `tests/features_plan.py` | no groups in the solver |
| `zone_temps` keyed in group order; breach report names the worst zone, not zone 0 | `tests/features_surface.py` | no field |
| K-form against the pre-move functions, frozen as literals | `tests/features_plan.py` | null control: green at both ends |

- **Null control:** every value-bearing fixture under `tests/golden/` stays byte-identical and both claim files stay untouched. Perturbation that must redden it: legacy cost weight 0.5 changed to the area ratio.
- **Mutation targets:** the full-price linear term; legacy weight 0.5; the offset (not absolute) bound; the ungrouped-room filter; the least-margin choice; the exchange sign; `multi_zone`'s `> 1`.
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

- `decision: orchestrator`: the over-credit needs its own fix group. Correcting it changes the plans and goldens of valved houses and the published saving, which needs a new `REFERENCE_BASIS`. This group's null control forbids all three. Suggested shape: one function that prices a tank's gap over the temperatures it spans, called by both sites.
- `decision: orchestrator`: accept moving the adjoint and the allocation entry point to Round 13, as above.

## Carries

- `Carry: R12-NZONE-PHYSICS`: return `zones` and `zone_slabs`, with `room`, `upper` and `lower` as in 2; take K columns of room heat; add `multi_zone`; start from `room_temperature` when `zone_temperatures` is None.
- `Carry: R12-NZONE-PHYSICS`: `StepOperators.step_matrices` has no Stage A caller either and fails `dead_methods`. Keep the operators as data and leave the method out.
- `Carry: R12-NZONE-CYCLE-SURFACE`: the two arguments in 10, with the end-to-end lift test; `_sim_coldest` over `zone_temps`; K columns from `room_source.py`; the room-lift row in `docs/configuration.md`, once the lift is live.
- **Received, no longer matching the code:** the umbrella tells this group to inherit `setback_mask` (#4451) and `tail_floor` / `plan_price_fn` (#4658). Neither is in the signatures at `da424242e6`. Re-read #4871's merged diff before dispatch.
- **Text findings on the roster row:** this note changes docstrings in `rooms.py` (`gate`, `house_c`) and `optimizer.py` (`_comfort_terms`, `_settlement_schedule`). The fixer checks each listed finding against those sentences and names any it rewrites.
