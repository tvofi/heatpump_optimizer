# RCA: R11-N-confounded-learner

- **Class**: `N-confounded-learner` (production)
- **Level**: class (`per_round`, `cross_round`)
- **Date**: 2026-12-15
- **Trigger**: `R10` (`4` instances: `#2223` / `D2-s3-71`) + `R11` (`6` instances: `D12-s3-03`, `D2-s3-09`, `D2-s3-11`, `D7-s2-01`, `_fold_measured_cop`, `_async_learn_lower_floor_loss`, Issue `#3760`)
- **Status**: `done` (`barriered`)

## Mechanism and Cohort

An online estimator absorbs the error of an unmodelled or mis-modelled covariate into the parameter it learns:

1. **R10 (`#2223`, landed `88192f730` in `#2563`)**: fixed `4` sunlit/residual seams (`accuracy.heat_loss_refit`, `fabric_learning.fold_house_heat_loss`, `coordinator._async_learn_lower_floor_loss`, `coordinator._fold_internal_gains`) by value in `tests/features.py`, leaving no enumerator in `tests/`.
2. **R11 sweep + `#3760` (`#3835` + remaining consumer seams at `origin/main`)**:
   - `#3835` closed `heat_energy.unplanned_charge`, `booked_dhw_share`, `served_space_alone`, `span_heat`, `draw_range.observe_ceiling`, `draw_range.fold`, `dhw_learning.async_learn_usage`, `comfort_learning`, `_fold_flow_lift`, `_interval_space_power`, `_async_learn_heat_span`, and `_fold_measured_cop` under metered power.
   - Three live consumer seams remained unguarded against `unplanned_charge` at `origin/main`:
     - `coordinator._interval_measured_heat_kw` passed `heat_energy.space_heat_kw` without checking `unplanned_charge`, so on an unmetered heat-metered install (`UNMETERED_POWER_FREEZE`), `replay_freeze` lifted the freeze to `None` and both `_async_learn_house_heat_loss` and `_async_learn_lower_floor_loss` folded DHW heat into house/lower scale, and `_observe_hybrid_interval` received `6.0 kW` DHW heat (`None` expected).
     - `coordinator._propagated_slab` ignored `unplanned_charge`, feeding DHW power/heat (`25.0265`/`25.040 C` vs `24.680 C` passive cooling) into the unsensed slab replay.
     - `coordinator._record_accuracy` gated `AccuracySample` on `Sample.ROOM_AIR` (`NO_EVIDENCE`), booking unplanned DHW intervals into `accuracy.heat_loss_refit`.
   - `#4290` forward-carry (`Carry: #3760`: `twozone_lower_carry.py --restart-every 24 --cycles 96 --no-oracle-slab --power-entity`, `min_scale=0.8539`) was measured and confirmed to be the Cycle-0 `room + 1.0` slab seed and un-flushed harness restart transient (covered in `tests/features_model.py`), outside the `N-confounded-learner` seam.

## Process Cause (5 Whys)

1. `#2563` fixed the four `R10` sites by value and proposed—but did not ship—a static enumerator in `tests/`, leaving `barrier_refusal` open in `dev/audit/config/bugclasses.json`.
2. `#3835` added `HeatEnergyMeter.unplanned_charge` and tested its direct callers in `tests/features.py`, without an AST enumerator linking every learner, fold, and `space_heat_kw`/`ran_hot_water`/`learner_newton_step` consumer to its guard tokens and probe anchors.
3. Because `coordinator._interval_measured_heat_kw`, `_propagated_slab`, and `_record_accuracy` were outside that checklist, all three kept accepting unplanned DHW charges across `origin/main`.

## Production Fix & Class Barrier

1. **Production (`custom_components/heatpump_optimizer/`)**:
   - Added `HeatEnergyMeter.interval_space_heat_kw`, `HeatEnergyMeter.slab_space_split` (`SlabSplit`), and `HeatEnergyMeter.pending_unplanned_charge` in `custom_components/heatpump_optimizer/heat_energy.py`.
   - Wired `_interval_measured_heat_kw`, `_propagated_slab`, `_accuracy_freeze_allows_sample`, and `_record_accuracy` in `custom_components/heatpump_optimizer/coordinator.py`.
2. **Value probes (`tests/features_model.py`, `R11-N-CONFOUNDED-LEARNER`)**:
   - Verify with null controls (`no_rise`, `planned_dhw`, `planned_share`, `observed_space`, `space_power_null`) that `_interval_measured_heat_kw` returns `None` (`_replay_gate` holds `UNMETERED_POWER_FREEZE`, `0` house/lower samples folded), `_propagated_slab` equals passive cooling (`no_heat_null`), `_observe_hybrid_interval` receives `None`, and `_record_accuracy` skips `AccuracySample` / `heat_loss_refit` while still booking `dhw_energy_kwh`.
3. **Static AST enumerator & registration barrier (`tests/entities.py`, `R11 N-confounded-learner barrier`)**:
   - `_r11_confounded_learner_seams` AST-scans every module in `custom_components/heatpump_optimizer/` for learner/fold/observe/ingest/refit/split-consumer definitions and callers of `{space_heat_kw, ran_hot_water, learner_newton_step, interval_space_heat_kw, slab_space_split, pending_unplanned_charge, unplanned_charge}` (`108` seams at land).
   - `_r11_confounded_learner_refusals` enforces 1-to-1 coverage in `_R11_CL_REGISTRY` (`guarded` vs `non_parameter`), verifies executable AST guard tokens (after stripping docstrings) and test probe anchors in `tests/`, and pins null, cohort, planted-`_fold_gain`, planted-`learner_newton_step`-caller, dropped-guard, and removed-probe controls.

## Scope & Residual Boundary

- Any new learner, fold, or split-attribution consumer added to `custom_components/heatpump_optimizer/` without an explicit registry entry, executable guard tokens, and live test probe fails `tests/entities.py`.
- Static AST tokens verify that declared covariate guards and probe anchors stay wired; discovering a brand-new physical confounder class still depends on domain test probes against planted covariate error.
