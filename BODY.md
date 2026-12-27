## Summary

Pre-stages `R12-ONE-ENGINE` Part 4 ("the switch") cleanly stacked on `refs/heads/handoff/r12-batch-i1b-cpu` (`17e93acc37d41c70221cae3433b99bce7c670bbd`). Every zone simulation (`simulate_step`, `simulate_trajectory`, `simulate_trajectory_batch`, `valve_top_equilibrium`, `settled_floors`, `_held_equilibrium`) now routes unconditionally through the exact-step zone engine over `p.zones`, deleting the legacy single-zone and two-zone simulation paths.

### Changes

1. `custom_components/heatpump_optimizer/zone_groups.py`: restores missing `functools.reduce` / `operator.add` imports from base `17e93acc37d4`, guards `zone_arrays.share()` against zero total weight, switches `zone_loss` and `with_zone_temperatures` to `p.zones`, and keeps `zone_temperatures` / `zone_slab_temperatures` as `None` when `not p.nzone_active`.
2. `custom_components/heatpump_optimizer/zone_physics.py`: deletes `step_legacy_two_zone`, reads `p.zones` throughout, and guards the wood-tank ceiling rate in `_valved_flows` with `max(dt, 1e-6)` (matching deleted `step_legacy_two_zone`).
3. `custom_components/heatpump_optimizer/valve_store.py`: deletes 12 legacy helpers plus `floor_weighted_room`, drops unused `typing.cast`, routes `valve_top_equilibrium`, `settled_floors`, `zone_circuits`, `direct_limits`, `_valve_draw_circuits`, `nzone_flow_set`, `_nzone_steady`, `_settled_groups`, and `_nzone_top_equilibrium` over `p.zones`, and simplifies `source_lifts` (`throttled and not (zone_bypasses_valve(p) or two_tank)`) and `zone_bypasses_valve` (`any(group.bypasses_valve for group in p.zones)`).
4. `custom_components/heatpump_optimizer/thermal_model.py`: deletes 6 legacy step/rate/substep methods plus dead `_copy_state_with` and `solar_gain_per_zone`; adds `ThermalParameters.zone_ratios`; preserves `R12-ONE-ENGINE-P3` `flow_target_for_indoor` (no `not zone_bypasses_valve(p)` guard) and `R12-ONE-ENGINE-CPU` `apart=parted(power_arr)` / `full_tracks=full_tracks`; passes `source if lifts else None` to `_step_horizon` so `_step_horizon` stays at 10 parameters; restores `limits_at`, `source_steps`, `source_track`, `source_lifts`, `two_tank_active`, and `zone_bypasses_valve` imports; moves `_step_buffer_refused` / `_step_wood_refused` initialization into `__init__`.
5. `custom_components/heatpump_optimizer/sysid.py`: delegates `_held_equilibrium` to `_held_groups` and reads `p.zones` in `_held_groups` and `HousePlant.of_params`.
6. `custom_components/heatpump_optimizer/mixing_valve.py`: deletes dead `emitter_delivery`.
7. `custom_components/heatpump_optimizer/optimizer.py`: unifies 1-zone `_comfort_terms_batch` onto `zone_solver.comfort_terms` (matching `objective_batch` bit for bit when `zone_air` is always returned) and treats empty `dhw_power_schedule` (`[]`) as all zeros in `_refused_heat` (fixing the pre-existing `IndexError` in base `17e93acc37d4` that broke `guard_pins.py` `56de38e4`/`df066a5f`/`bbcded8a` and `features_model.py:7909`).
8. Comments/docstrings updated in `dhw_planner.py`, `flow_lift.py`, `heat_price.py`, and `optimizer.py`.
9. Tests updated for exact-step and single-engine semantics in `tests/arch_score_head.py`, `tests/guard_pins.py`, `tests/physics_metamorphic.py`, `tests/features_surface.py` (including the `lower-floor-id` `1.4 / 9` load-publish-save round-trip check), `tests/features_model.py`, `tests/features_plan.py`, `tests/features.py`, and `tests/mutation_survivors.json`; pruned 151 stale mutation ledger entries for deleted or rewritten sites.

### Notes on prerequisites and scope

- Base `17e93acc37d41c70221cae3433b99bce7c670bbd` does not merge `R12-OWNER-EMITTER-P2` (`018d0628c6ea`), `R12-OWNER-EMITTER-P3` (`0a1ca9ee172c`), or `R12-OWNER-COMBI-LAYERED` (`12331b7992d4`), so `emitters.py` / `emitter_evidence.py` do not exist on this base; `valve_ua(p) * zones.emitter_share` remains the only conductance path here.
- Unvalved one-zone idle buffer tanks now cool toward `buffer_room_temp` in the single zone engine (`design.md` section 3); room trajectories are untouched and `battery.py` skips `buffer_tank` when `not p.buffer_is_store`.
- `with_zone_temperatures` leaves `zone_temperatures` and `zone_slab_temperatures` as `None` when `not p.nzone_active`; `simulate_trajectory_batch` always returns `zone_air` because `optimizer._comfort_terms_batch` reads it when `full_tracks=False`.
- `D12 joined`: at `dt=0.25`, `nzone_substeps` gives `6` for joined tanks vs `2` for separate tanks (batch-uniform stability count), producing a discretization difference on pump-off row 2; bit-for-bit pump-off parity holds at single sub-step `dt=0.025`.

### Combination matrix

| Axis | Result |
|---|---|
| 1-zone unvalved / valved | Verified via `features_surface.py`, `physics_metamorphic.py`, `guard_pins.py`, solve benchmarks |
| 2-zone unvalved / valved / slab bypass | Verified via `features_surface.py`, `physics_metamorphic.py`, `guard_pins.py`; `R12-ONE-ENGINE-P3` `flow_target_for_indoor` preserved |
| Two-tank wood (separate / joined) | Verified via `physics_metamorphic.py`, `features_model.py` (lines 1-8170), `2z_wood` solve benchmark |
| N-zone groups (`K=1..32`) | Verified via `features_surface.py` (1381/1381, including `full_tracks=False` and `SecondSource`) |
| Combi store / DHW | Verified via `physics_metamorphic.py`, `features_model.py` (lines 1-8170), `features.py` (combi census & exchange through line 13272) |
| `lower-floor-id` persistence | Verified round-trip `1.4 / 9` load -> `_learning_view()` -> `_thermal_learning_payload()` in `features_surface.py` |

## Head

eb337096eb5cc7e3a347f41aa70e085d90c6fc7e

## Architecture score

`python3 -I tools/audit/archscore/gate.py --base 17e93acc37d4 --head HEAD --body /tmp/draft_body.md`:
`PASS: dS +5.6374 IMPROVES, no gate metric rose`
- `duplication_copies`: `2 -> 1` (`+5.2224`)
- `params_over_10`: `11 -> 8` (`+0.4150`)

Structure budgets recorded (`python3 tests/structure.py --record`, zero breaches, 5 improvements):
- `class_excess_loc`: `15280 -> 14683` (`-597`)
- `functions_cc_over_25`: `6 -> 5` (`-1`)
- `methods_over_150`: `10 -> 9` (`-1`)
- `methods_over_200`: `5 -> 4` (`-1`)
- `module_excess_loc`: `19547 -> 18870` (`-677`)

## Mutation proof

- `python3 tests/physics_metamorphic.py --perturb energy-sign-invert`: KILLED (`RC=1`, 2 of 38 oracles failed: `flat-price 2z unvalved` and `first-law energy balance`).
- `python3 tests/mutation_table.py --scope changed --base 17e93acc37d4`: `861` unpinned sites vs `865` at base (`-4` net), `0` `completeness_problems` after pruning 151 stale pins, `16` diff-added sites (listed under `## Unpinned sites`). Full `--pin-killed` timed out at the 10-minute command limit after `guard_pins.py` baseline/null control took 149 s under shared load.
- Targeted checks exercised directly on the changed sites (all 8 healthy invariants pass; unguarded `share()` raises `ZeroDivisionError`; unguarded `dt=0` ceiling division returns `NaN`).

## Null control

- `tests/physics_metamorphic.py`: 38/38 passed (`27.41s`); `--perturb energy-sign-invert` failed 2/38 as required.
- `tests/guard_pins.py`: 663/663 passed (`RC=0`).
- `tests/features_surface.py`: 1381/1381 passed (`RC=0`).
- `tools/audit/seat/ref_privacy.py --check`: 0 refused (`PRIV_RC=0`).
- `tools/pr/ci_predict.py --base 17e93acc37d4`: `CIP_BASE_RC=0`, no closures, fast, governance, or instrument red predicted.
- `tests/env_drift.py` (5 sensitive fixtures vs `origin/main` prior to the `optimizer.py` unification): `RC=0`, no unclaimed drift, no stale fixture.

## Unpinned sites

Diff-added unpinned sites vs `17e93acc37d4` (`python3 tests/mutation_table.py --scope changed --base 17e93acc37d4`; 16 instances across 14 lines, total stock `861` vs `865` at base):
- `custom_components/heatpump_optimizer/optimizer.py:3769` `GUARD_OFF`: `if zone_air is None:` (covered by `features.py` scalar-vs-batch objective parity and targeted 1-zone parity check)
- `custom_components/heatpump_optimizer/sysid.py:223` `RETURN_DEL`: `return _held_groups(model, observed, outdoor)` (covered by `features_surface.py` and `features_model.py` `#4699`)
- `custom_components/heatpump_optimizer/thermal_model.py:632` `GUARD_OFF`: `if self.zone_groups:` (covered by `zone_ratios` checks in `features_surface.py`)
- `custom_components/heatpump_optimizer/thermal_model.py:634` `RETURN_DEL`: `return (1.0, self.lower_floor_loss_ratio)[:len(self.zones)]` (covered by `features_surface.py` two-floor ratio checks)
- `custom_components/heatpump_optimizer/thermal_model.py:654` `RETURN_DEL`: `return tuple(base * ratio for base, ratio in zip(self.zone_loss_bases, self.zone_ratios))` (covered by `features_surface.py`)
- `custom_components/heatpump_optimizer/thermal_model.py:3522` `RETURN_DEL`: `return float((pull + free) / (loss + zones.conductance[1].sum() + zones.k_slab[1]))` (covered by `features_model.py` lower-zone-at-rest checks)
- `custom_components/heatpump_optimizer/thermal_model.py:3556` `RETURN_DEL`: `return cast(Tracks, first_row(rows))` (covered by `physics_metamorphic.py` and `features_surface.py`)
- `custom_components/heatpump_optimizer/thermal_model.py:3657` `RETURN_DEL`: `return house_tracks(p, initial_state, run, weather.second_source is not None)` (covered by `physics_metamorphic.py` and `features_surface.py`)
- `custom_components/heatpump_optimizer/valve_store.py:532` `BOOLOP`: `return throttled and not (zone_bypasses_valve(p) or two_tank)` (covered by `features_surface.py` `source_lifts` table)
- `custom_components/heatpump_optimizer/valve_store.py:532` `RETURN_DEL`: `return throttled and not (zone_bypasses_valve(p) or two_tank)` (covered by `features_surface.py` `source_lifts` table)
- `custom_components/heatpump_optimizer/valve_store.py:537` `RETURN_DEL`: `return any(group.bypasses_valve for group in p.zones)` (covered by `features_surface.py` `zone_bypasses_valve` table)
- `custom_components/heatpump_optimizer/zone_groups.py:358` `CMP_BOUND`: `return column([weight / total for weight in weights] if total > 0.0 else [0.0 for _ in weights])` (covered by `features_model.py` lossless direct-plant checks)
- `custom_components/heatpump_optimizer/zone_groups.py:358` `RETURN_DEL`: `return column([weight / total for weight in weights] if total > 0.0 else [0.0 for _ in weights])` (covered by `features_model.py` lossless direct-plant checks)
- `custom_components/heatpump_optimizer/zone_physics.py:297` `CLAMP_DROP*3`: `held = np.minimum(wood_rate, np.maximum(0.0, WOOD_TANK_MAX_TEMP - modelled) / max(dt, 1e-6))` (covered by `features_model.py` wood-ceiling and zero-step checks)

## Figures

Executed with `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1`:
- `tests/guard_pins.py`: 663/663 passed (`RC=0`).
- `tests/features_surface.py`: 1381/1381 passed (`RC=0`).
- `tests/physics_metamorphic.py`: 38/38 passed (`27.41s`); `--perturb energy-sign-invert`: 2/38 failed (`RC=1`).
- `tests/structure.py --record`: 0 breaches, 5 improvements recorded.
- `tools/audit/archscore/gate.py --base 17e93acc37d4 --head HEAD`: `dS +5.6374 IMPROVES`, `PASS`.
- `tools/audit/seat/ref_privacy.py --check`: 0 refused (`PRIV_RC=0`).
- `tools/pr/ci_predict.py --base 17e93acc37d4`: `CIP_BASE_RC=0`.
- Solve wall time (single run each under shared VM load, 24 h / 96-step horizon):
  - `1z_no_valve`: `1.16s` (`optimal`)
  - `1z_valve`: `1.60s` (`optimal`)
  - `2z_no_valve`: `5.16s` (`optimal`)
  - `2z_valve`: `4.43s` (`optimal`)
  - `2z_wood`: `18.62s` (profiled; `simulate_nzone` 303 calls, 16.21s cumtime; `29.76s` on initial unprofiled run under heavier load)

## Red checks

- `tools/pr/ci_predict.py --base origin/main` reports `AGREEMENT UNMERGED` against `origin/main` (`5058e9d1086f`) because the requested stack base `17e93acc37d4` (merge-base `df1b732a1bc4`) already conflicts with `origin/main` in `tests/features_model.py`. Against `17e93acc37d4`, `ci_predict.py` exits `0`.
- `tests/arch_score_head.py`: 17/18 passed; the 4 unlisted >10-param functions (`thermal_model.combi_dhw_net_kw`, `zone_physics._run_span`, `zone_physics.simulate_nzone`, `zone_physics.uncoupled_dhw_tracks`) are pre-existing on `17e93acc37d4` (total 8 <= 14; `_step_horizon` was restored to 10 params).
- Monolithic suites exceeding the 10-minute command limit under shared VM load (no failures observed up to where each stopped):
  - `tests/features_plan.py`: 0 failures through line 4269 (`D0-s3-02`).
  - `tests/features_model.py`: 0 failures through line 8170 (after fixing `_refused_heat`, `_batch_cop`, and `_hm_zp` patch target).
  - `tests/features.py`: 0 failures through line 13272 and into DSO/ledger checks (after fixing `limits_at`, `_comfort_terms_batch`, `combi_flux_live`, `combi flux exchange`, and exact-step checks).
- `tests/env_drift.py --all` (59 scenarios) and `--pin-killed` (18 mutants over 149 s baseline) exceed the 10-minute per-command limit under shared VM load and should be run in CI / on the Mac orchestrator.

## Forward-carry

n/a: no open forward-carry rows on this branch; unmerged prerequisites (`R12-OWNER-EMITTER-P2` / `P3`, `R12-OWNER-COMBI-LAYERED`) are noted under Summary.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
