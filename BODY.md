Merges `origin/main` (`b4890a49eadbfa4738840c4523cfe221709d0b93`, v11.3.2) into `R12-SEAM-solver-tank-credit` (`a2fccb9bb1d41cb6d1a9a795c7cef213c68cba3c` / `39aa1f390602e6e5540bc6e2ac4917821837a937`), keeping tank-span heat pricing (`heat_price.tank_span_per_cop`, `heat_price.tank_refill_per_cop`), settled two-floor savings reference (`valve_store.settled_floors`), rounded comfort-corner starts (`batchmath.rounded_hinge`), combi cap repair (`dhw_charges.repair_caps`, `known_build`, `descend_quietened`), and the `R12-NZONE-SOLVER` stack alongside `origin/main`'s `R12-OWNER-WHY-NOW` (`slot_drivers.judge_runs`, `PlanScore`), `solve_gate`, `planned_tank`/`tank_shared`, and `coordinator.solve_record`.

Repairs at this head:
- Routed `HeatPumpOptimizer.objective(..., scored=...)` unconditionally through `objective_batch` / `_cost_terms_batch` whenever `self.model.params.nzone_active` is `True`, and added `slot_drivers.group_scores` so N-zone `[K, n + 1]` trajectories and `[K, n]` comfort bounds populate `PlanScore` per `group_id` (`(FLOOR, group_id)` terms and `held[group_id]` tracks) alongside `terminal_cost_batch` instead of falling through to scalar `_space_traj` / scalar `terminal_cost` (`KeyError: 'air:a'`).
- Clamped negative tank deficits in `heat_price.tank_refill_per_cop` (`if max(deficit, 0.0) else 0.0`) so out-of-range negative calls return `0.0` instead of indexing past the integer COP quadrature table (`R12-ONE-ENGINE` carry).
- Updated `_cbs_exchange` in `tests/features_plan.py` with `builds={}` on its `SimpleNamespace` planner stub and a pass-through `known_build` patch for its integer test schedules, updated `_mt_coord.solve_record.SolveRecord` for `origin/main`'s module layout, widened `_nz_why_plans` to `n=32` (`00:00..08:00`) so morning DHW demand exercises both N-zone space and hot-water `run_why` explanations, and set `_why_far`'s outdoor temperature in `tests/features_surface.py` to `-20.0` °C so rounded comfort-corner starts genuinely heat during the dearest hour for `later_floor`.
- Removed resurrected pre-`R12-OWNER-WHY-NOW` dead fields (`comfort_floor.raised_floor` 3-tuple return, `zone_solver.zone_away_drops` and dead `binding_view` kwargs, `slot_drivers` `away_floor_drops`, `SolveLimits.away_floor_drop_c`, and `_Horizon.{comfort_floors,mold_floors,away_floor_drops}`).
- Re-recorded four downward structural ratchet improvements in `tests/structure.py --record` at `b4890a49eadbfa4738840c4523cfe221709d0b93` (`STRUCTURE RATCHET PASSED`, exit `0`) and reconciled `tests/golden/claimed_drift.txt` at `claims-for: 11.3.2` across all 20 scenarios moved by tank-span terminal settlement, settled two-floor reference starts, rounded comfort-corner starts, and combi cap repair (with 11 `may-drift` entries suspended verbatim; `tests/env_drift.py` sensitive and `--all` exit `0`).
- Architecture delta against `b4890a49eadbfa4738840c4523cfe221709d0b93`: `dS +3.7054 (duplication_copies 3 -> 2; computed_attr_access 26 -> 27)`.

## Head

4b6107abd89f38344130d8ae3467fd61bf9bc279

## Mutation proof

- Hand-mutant proofs executed at this tree (`tests/features_plan.py` targeted proof checks):
  - `heat_price.py:71` `LINE_REVERT` / `CLAMP_DROP -> deficit` (`if max(deficit, 0.0)` reverted to `if deficit`): failed with `IndexError: list index out of range` on `tank_refill_per_cop(...)(-4.0)` (`rc=1`).
  - `heat_price.py:71` `CLAMP_DROP -> 0.0`: failed positive-deficit span check (`rc=1`).
  - `optimizer.py:5475` `LINE_REVERT` (`if self.model.params.nzone_active:` reverted to `if self.model.params.nzone_active and scored is None:`): failed N-zone `optimize()` (`dhw=False` and `dhw=True`) with `KeyError: 'air:a'` (`rc=1`).
  - `optimizer.py:3879` `GUARD_OFF` (`if scored is not None:` disabled in `_cost_terms_batch`): failed N-zone `optimize()` `PlanScore` evaluation with `IndexError: list index out of range` (`rc=1`).
  - Clean tree on the same checks: `ALL 1 PROOF PASSED` (`rc=0`).
- Finder harnesses verified at this tree (`rc=0`):
  - `6aa5cda790acc6032f4d9f85a6ea26b6cff74852:ev/parity_and_span.py`: `scalar != batch: 0 of 320 | span against a 1000-point quadrature, worst relative error 0.0003226175338354706`, `none`/`smart_read` Carnot off `True`.
  - `6aa5cda790acc6032f4d9f85a6ea26b6cff74852:ev/held_state.py`: `one-floor differs from level state: []`.
  - `f557527445aaeaa7508657f0d137c8c5392f3f02:ev/cells.py.txt`: `20/20` combi cells solved with `0.0` priced miss (`cap55 0.5/1.5` at `28.014–28.646 SEK`).
- Regression & gate suites verified at this tree (`rc=0`):
  - `tests/physics_metamorphic.py`: `ALL 38 PHYSICS METAMORPHIC ORACLES PASSED`.
  - `tests/guard_pins.py`: `ALL 658 GUARD PIN CHECKS PASSED`.
  - `tests/features_plan.py` tank-credit + combi + N-zone + solve-gate/tariff sections (`10941..end`, 151 checks): `151/151` passed.
  - `tests/features_surface.py` `R12-OUTSIDE-REPORT-LEARN-WHY` section (`13515..end`, 22 checks across all 23 house topologies): `ALL 22 FEATURE CHECKS (SURFACE WHY-NOW) PASSED`.
  - `tests/features.py` `_build_comfort_bounds` `R11-OUTSIDE-ROOMS-3B` block: `ALL 3 FEATURES BLOCK PASSED`.
  - `tests/closure.py no-copies`, `tests/structure.py`, `tests/env_drift.py <merge-base>`, `tests/env_drift.py --all`, and `tools/pr/ci_predict.py --base origin/main`: all exit `0`.

## Null control

- `tests/physics_metamorphic.py` flat-price null controls passed (`1z unvalved winter/shoulder`, `1z valved`, `2z unvalved`, `warmer start still held at the end is not debited`), and `ev/held_state.py` confirmed zero drift between one-floor and two-floor level state (`[]`).
- `tests/features_plan.py` null controls passed: one-zone and two-floor houses needing no heat hold the level state bit for bit; a tank below the store threshold keeps the COP of its cap; negative and zero tank deficits return `0.0` bit for bit; at width `0` `rounded_hinge` equals the hard hinge bit for bit; N-zone `group_scores` attributes `0.0` floor breach to an in-band group while attributing floor penalty to the cold group.

## Figures

`none`

## Architecture score

- `computed_attr_access` 26 -> 27: `dhw_charges.known_build` reads `[getattr(h, name) for name in (*planner.READS, "power_caps_extra", "dhw_blocked", "off_steps")]` so the hot-water build memoization key stays locked automatically to `DhwPlanner.READS` (`dhw_planner._Horizon`'s declared properties) across combi cap-repair rounds without duplicating its field list.

## Unpinned sites

- `custom_components/heatpump_optimizer/away.py:421 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/away.py:429 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/away.py:432 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:73 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:73 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:74 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:75 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:76 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:76 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/comfort_floor.py:15 CONST`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/comfort_floor.py:44 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/comfort_floor.py:45 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:42 CONST`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:47 CONST`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:360 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:362 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:372 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:373 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:376 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:377 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:380 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:391 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:395 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:395 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:411 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:414 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:421 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:431 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:432 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:434 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:435 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:442 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:442 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/entry_config.py:186 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/entry_config.py:187 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/entry_config.py:474 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:45 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:47 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:49 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP*2`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:61 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:71 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:71 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/ledger.py:92 CONST`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:309 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:311 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:394 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:397 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:402 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:408 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:410 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:411 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:916 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:925 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1011 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1013 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1013 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1013 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1016 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1089 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1112 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1125 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1126 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1126 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1126 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1129 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1136 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1138 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1139 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1143 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1156 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1156 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1320 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1322 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1353 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1370 CONST`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1372 CONST`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1382 CONST`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1753 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1760 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1776 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1784 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1927 CONST`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1978 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1988 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1989 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1991 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2008 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2008 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2008 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2072 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2072 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2072 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2076 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2083 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2087 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2089 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2100 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2867 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2878 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3382 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3382 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3382 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3383 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3544 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3547 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3598 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3634 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3642 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3643 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3655 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3655 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3657 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3671 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3675 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3816 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3816 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3818 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3825 CLAMP_DROP*2`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3879 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3883 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3890 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:4100 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:4149 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:4800 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:4984 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:4986 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5004 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5012 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5086 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5151 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5226 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5226 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5351 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5475 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5574 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5579 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5875 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5892 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6203 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6207 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6214 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6214 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6216 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6218 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6351 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6440 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6444 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6446 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/price_tiles.py:313 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:359 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:361 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:362 CLAMP_DROP*2`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:368 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:368 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:370 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:379 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:380 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:580 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:610 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:619 CMP_BOUND`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:620 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/rooms.py:333 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/rooms.py:335 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/rooms.py:360 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/rooms.py:398 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/rooms.py:402 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/rooms.py:404 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/rooms.py:414 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/rooms.py:416 CLAMP_DROP*3`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/rooms.py:417 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/slot_drivers.py:148 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/slot_drivers.py:165 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:516 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:518 CLAMP_DROP*2`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:520 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:537 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:543 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:547 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:549 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:550 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:556 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:1299 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:1312 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:1315 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:1321 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:33 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:59 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:83 CLAMP_DROP*2`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:83 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:90 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:91 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:92 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:93 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:94 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:116 CLAMP_DROP*2`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:121 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:125 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:127 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:128 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:132 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:133 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:134 BOOLOP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:134 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:137 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:139 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:141 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:150 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:152 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:155 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:161 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:164 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:165 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:169 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:170 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:182 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:186 CLAMP_DROP*2`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:187 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:191 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:196 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:202 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:211 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:220 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:220 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:254 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:280 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:282 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:284 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:290 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:295 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:303 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:337 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:352 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:352 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:356 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:360 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:365 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:370 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:372 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:392 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:396 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:397 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:398 CLAMP_DROP*2`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:399 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:412 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:433 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:436 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:438 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:439 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:463 CLAMP_DROP*2`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:464 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:478 CLAMP_DROP`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:481 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:493 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:497 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:498 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:503 GUARD_OFF`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:506 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:518 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_solver.py:527 RETURN_DEL`: covered by the merged solver, `tests/physics_metamorphic.py`, and `tests/features_plan.py` checks; pinned by `mutation-autofix`

## Red checks

- `tests / mutation`: 261 unpinned site(s) added by the merged diff; each is listed under `## Unpinned sites` for `mutation-autofix`. Cheaper detector: `tools/pr/ci_predict.py --base origin/main` (exit `0`).
- `code-scanning alert 89 (py/redos)`: pre-existing on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex); untouched by this branch. Cheaper detector: none in the Python CI gate; CodeQL `py/redos` scanning `dev/audit/harnesses/mutant_guard.py:193` is the detector.
- `code-scanning alert 90 (py/redos)`: pre-existing on `origin/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex); untouched by this branch. Cheaper detector: none in the Python CI gate; CodeQL `py/redos` scanning `dev/audit/harnesses/mutant_guard.py:193` is the detector.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
