# Big Batch Mutation Run Result (`r12-brc-pins6-4`)

1. **Exact command run and merge base `N`**:
   - Command:
     `PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /home/antigravity/.local/state/hpo/venv-ci/bin/python tests/mutation_table.py --scope changed --base a5b4956115a9a399e00bf0a157b2f22779569653 --pin-killed --shard 4/6 > /tmp/pins6-4.log 2>&1`
   - Target commit: `e2ef6764e8e1b008fd6540c37a1f30e976b0f7f2`
   - Merge base `N`: `a5b4956115a9a399e00bf0a157b2f22779569653`
   - Shard: `4/6`

2. **Exact unpiped `rc`**:
   - `rc=0` (aborted with `MUTATION TABLE INCONCLUSIVE` on `baseline tests/structure.py: rc=1 failed=1 108s` due to `tests/structure.py: module_excess_loc 16696 > 16693 (+3)`; `baseline_refusal` returns `0` for `--scope changed` and `main()` returns `verdicts.stop = 0` without writing any ledger files. Note: the outer `run_command` shell wrapper hit the 10-minute ceiling earlier, and after `MUTATION TABLE INCONCLUSIVE` was printed, `SIGTERM` was sent to the two still-in-flight worker subprocesses `tests/features.py` and `tests/entities.py` so `mutation_table.py` finished its `finally:` worktree cleanup and exited cleanly.)

3. **Last 30 lines of `/tmp/pins6-4.log` (unshortened)**:
```text
  tests/features_actuation.py: baseline and null control deferred until a mutant run of it is red
  tests/features_cycle.py: baseline and null control deferred until a mutant run of it is red
  tests/features_dhw.py: baseline and null control deferred until a mutant run of it is red
  tests/features_inputs.py: baseline and null control deferred until a mutant run of it is red
  tests/features_model.py: baseline and null control deferred until a mutant run of it is red
  tests/features_plan.py: baseline and null control deferred until a mutant run of it is red
  tests/features_surface.py: baseline and null control deferred until a mutant run of it is red
  tests/finite_boundary.py: baseline and null control deferred until a mutant run of it is red
  tests/guard_pins.py: baseline and null control deferred until a mutant run of it is red
  tests/manual_plan.py: baseline and null control deferred until a mutant run of it is red
  tests/optimality.py: baseline and null control deferred until a mutant run of it is red
  tests/plan_view.py: baseline and null control deferred until a mutant run of it is red
  tests/setup_check.py: baseline and null control deferred until a mutant run of it is red
  tests/solar_alignment.py: baseline and null control deferred until a mutant run of it is red
  tests/structure.py: baseline and null control deferred until a mutant run of it is red
  tests/validate.py: baseline and null control deferred until a mutant run of it is red
  tests/wood_advisor.py: baseline and null control deferred until a mutant run of it is red
  baseline tests/env_drift.py: rc=0 failed=0 833s
  null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived every driver
  baseline tests/config_flow_steps.py: rc=0 failed=0 335s
  null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived tests/config_flow_steps.py
  baseline tests/guard_pins.py: rc=0 failed=0 164s
  null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived tests/guard_pins.py
  baseline tests/features_surface.py: rc=0 failed=0 657s
  null control custom_components/heatpump_optimizer/comfort_band.py:82 NULL_COMMENT survived tests/features_surface.py
  baseline tests/structure.py: rc=1 failed=1 108s

MUTATION TABLE INCONCLUSIVE
  - the baseline is already red in tests/structure.py, so no mutant's verdict means anything. Fix the suite first. A script the scoped gate also selected carries this red on `fast`; one it scoped out does not, and is covered by the forced `full` run on `main` rather than by any check on this pull request.
      tests/structure.py: module_excess_loc 16696 > 16693 (+3)
```

4. **Counts**:
   - Pool status: NOT empty (`28` sites in shard `4/6` of `170` new unpinned sites; aborted by `MUTATION TABLE INCONCLUSIVE` before any mutant verdict was recorded)
   - Sites driven (to verdict): `0`
   - Killed: `0`
   - Surviving: `0`
   - Not run (no verdict recorded): `28`

5. **Survivors & Not-run sites**:
   - **Survivors**: none (`0` — pool of evaluated survivors is empty because `MUTATION TABLE INCONCLUSIVE` aborted the run).
   - **Not-run sites (`28` in shard `4/6`, full verbatim line text)**:
     1. `custom_components/heatpump_optimizer/comfort_band.py:178` | function `combi_store_fault` | `RETURN_DEL` | `return "combi_store_max_below_dhw" if short[1] > short[0] else None`
     2. `custom_components/heatpump_optimizer/comfort_band.py:198` | function `combi_store_errors` | `RETURN_DEL` | `return {broken if fault == "combi_needs_store" else short: fault}`
     3. `custom_components/heatpump_optimizer/config_flow.py:610` | function `_combi_store_page_text` | `GUARD_OFF` | `if step not in comfort_band.COMBI_STORE_PAGES:`
     4. `custom_components/heatpump_optimizer/pump_arbiter.py:951` | function `_feedback_bounds` | `GUARD_OFF` | `if (stop_c := _combi_heat_stop_c(inp)) is not None:`
     5. `custom_components/heatpump_optimizer/sysid.py:242` | function `_held_linear_terms` | `RETURN_DEL` | `return base_bal + np.diag(gives), gives, gives`
     6. `custom_components/heatpump_optimizer/sysid.py:282` | function `_held_groups` | `CMP_BOUND` | `slab = np.divide(ua_slab * driver + zones.k_slab * air, ua_slab + zones.k_slab, out=air.copy(), where=zones.is_slab & (ua_slab + zones.k_slab > 0.0))`
     7. `custom_components/heatpump_optimizer/tank_memory.py:128` | function `store_probes` | `RETURN_DEL` | `return StoreProbes(single, False, (single,), (single,), ("buffer",) if read_lower else (single,))`
     8. `custom_components/heatpump_optimizer/thermal_model.py:988` | function `ThermalParameters.dhw_cycle_temp` | `RETURN_DEL` | `return None if target is None else self._one_store_limit(max(self.dhw_tank_setpoint, target + self.dhw_cycle_headroom_c))`
     9. `custom_components/heatpump_optimizer/thermal_model.py:2135` | function `_nzone_pump_heat` | `GUARD_OFF` | `if can_cache:`
     10. `custom_components/heatpump_optimizer/thermal_model.py:2808` | function `ThermalModel._step_pump_heat` | `RETURN_DEL` | `return float(delivered_heat_kw(p, cop, step.electrical_power, factor=factor))`
     11. `custom_components/heatpump_optimizer/valve_store.py:830` | function `_curve_circuits` | `GUARD_OFF` | `if p.nzone_active:`
     12. `custom_components/heatpump_optimizer/valve_store.py:1003` | function `_settled_groups` | `CMP_BOUND` | `open_ua = np.where(water > node, [bent(u, max(w - n, 0.1), c.bend) for u, w, n, c in zip(ua, water, node, circuits)], 0.0)`
     13. `custom_components/heatpump_optimizer/valve_store.py:1117` | function `nzone_valve_delivery` | `GUARD_OFF` | `if T_wood is None and not excess.any():  # a valve that passes nothing asks nothing of the tank`
     14. `custom_components/heatpump_optimizer/zone_physics.py:148` | function `_worst_substep_rate` | `GUARD_OFF` | `if two_tank:`
     15. `custom_components/heatpump_optimizer/zone_physics.py:158` | function `_worst_substep_rate` | `CLAMP_DROP` | `worst = max(tanks, float(np.where(drawn > 0.0, (drawn + own) / zones.c_node, 0.0).max()))`
     16. `custom_components/heatpump_optimizer/zone_physics.py:275` | function `_stood` | `RETURN_DEL` | `return tank - buffer_loss_kw(p, tank) / buffer_capacity(p) * dt`
     17. `custom_components/heatpump_optimizer/zone_physics.py:443` | function `_direct_span` | `CMP_BOUND` | `if peaks is not None and max(peaks) <= 0.0:`
     18. `custom_components/heatpump_optimizer/zone_physics.py:485` | function `_run_span` | `GUARD_OFF` | `if not isinstance(kw, float):`
     19. `custom_components/heatpump_optimizer/zone_physics.py:518` | function `_scatter_span` | `GUARD_OFF` | `if stood is not None:`
     20. `custom_components/heatpump_optimizer/zone_physics.py:611` | function `simulate_nzone` | `GUARD_OFF` | `if not throttled and weather.store_below_kw is None:`
     21. `custom_components/heatpump_optimizer/zone_physics.py:693` | function `uncoupled_dhw_tracks` | `GUARD_OFF` | `if walk.trail is not None:`
     22. `custom_components/heatpump_optimizer/zone_physics.py:774` | function `_PreparedPlant.horizon_ops` | `GUARD_OFF` | `if len(self.horizon_cache) >= 16:`
     23. `custom_components/heatpump_optimizer/zone_physics.py:785` | function `_PreparedPlant.n_substeps` | `GUARD_OFF` | `if two_tank:`
     24. `custom_components/heatpump_optimizer/zone_physics.py:794` | function `_PreparedPlant.step_mats` | `GUARD_OFF` | `if hit is not None:`
     25. `custom_components/heatpump_optimizer/zone_physics.py:842` | function `_state_tuples` | `RETURN_DEL` | `return air_t, slab_t`
     26. `custom_components/heatpump_optimizer/zone_physics.py:847` | function `_held_list` | `GUARD_OFF` | `if rm is None:`
     27. `custom_components/heatpump_optimizer/zone_physics.py:862` | function `_direct_q_list` | `CMP_BOUND` | `if held_limits is not None and pump_kw > held_limits.sure * (held_limits.ceiling_c - max(x_list[pl] for pl in plant.places_t)):`
     28. `custom_components/heatpump_optimizer/zone_physics.py:873` | function `_step_unvalved_prep` | `BOOLOP` | `if step.wind == 0.0 and step.rain == 0.0:`

6. **Scripts NOT run**:
   - Excluded/skipped from `drivers in play` (10 of 45 recorded closures in `tests/closures.json`):
     - `tests/arch_score.py`
     - `tests/card.mjs` (`DRIVER_EXCLUSIONS`: node program)
     - `tests/card_drift.mjs` (`DRIVER_EXCLUSIONS`: node program)
     - `tests/frontend.py`
     - `tests/golden.py` (`DRIVER_EXCLUSIONS`: default mode is `env_drift.py`)
     - `tests/ha_contract.py`
     - `tests/layout.py`
     - `tests/md_tables.mjs`
     - `tests/open_meteo.py`
     - `tests/typing_ruler.py` (skipped: `HPO_TYPING_PYTHON` unset)
   - `drivers in play` (`35`) that did NOT complete a baseline before `MUTATION TABLE INCONCLUSIVE` aborted the run (`30` of `35`; only `tests/env_drift.py`, `tests/config_flow_steps.py`, `tests/guard_pins.py`, `tests/features_surface.py`, and failing `tests/structure.py` ran baselines):
     - `tests/arch_score_head.py`, `tests/assistant.py`, `tests/backtest.py`, `tests/block_duty.py`, `tests/boost_drift_replay.py`, `tests/boost_duration.py`, `tests/class_ratchet.py`, `tests/cycle_lane.py`, `tests/debug_collect.py`, `tests/deployment_shape.py`, `tests/doc_claims.py`, `tests/edge.py`, `tests/entities.py`, `tests/features.py`, `tests/features_actuation.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/finite_boundary.py`, `tests/harness_headers.py`, `tests/manual_plan.py`, `tests/optimality.py`, `tests/plan_view.py`, `tests/setup_check.py`, `tests/solar_alignment.py`, `tests/stress.py`, `tests/validate.py`, `tests/wood_advisor.py`
   - Non-closure test/helper files under `tests/` (not in `tests/closures.json`, not driven):
     - `tests/card_browser.mjs`, `tests/card_rig.mjs`, `tests/case_select.py`, `tests/ci_ratchet.py`, `tests/closure.py`, `tests/comment_ratchet.py`, `tests/coverage_ratchet.py`, `tests/delivery_status.py`, `tests/dom_stub.mjs`, `tests/dst_checks.py`, `tests/gate_lock.py`, `tests/generality_matrix.py`, `tests/ha_floor.py`, `tests/harness.py`, `tests/host_probe.py`, `tests/house_plant.py`, `tests/issue996_count.py`, `tests/lane_skip.py`, `tests/mutation_table.py`, `tests/nightly_ha.py`, `tests/nightly_status.py`, `tests/node_fs_trace.mjs`, `tests/physics_metamorphic.py`, `tests/plant_cells.py`, `tests/plants.py`, `tests/profiles.py`, `tests/replay.py`, `tests/rolling.py`, `tests/setup_outcomes.py`, `tests/setup_qa_render.mjs`, `tests/solve_state.py`, `tests/throwaway_git.py`, `tests/worker_deadlines.py`, `tests/zone_rows.py`
