# Audit Round 13 — D7-s2-twin (`D7.M2`, `D7.M3`, `D7.M4`)

- Baseline SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Scope: `D7-s2` (`[{"files":["**"],"steps":["M2","M3","M4"]}]` over `custom_components/heatpump_optimizer/*.py`, 160 files)
- Redispatched items: `C1` (`D7.M2`, examined), `C2` (`D7.M3`, examined), `C3` (`D7.M4`, examined)
- Exposure: none (no earlier round reports, paired finder directory, issues, or PRs inspected)
- Machine: Linux x86_64 4-core container (shared container; `load1` 7.14–7.94; counts, ratios, currency, and UA % biases are contention-immune)

## Method

Enumerators live in `dev/audit/rounds/round13/D7/s2-twin/enumerate_d7_s2.py` (`M2`, `M3`, `M4`).
Standalone harnesses (all run from repository root with `PYTHONPATH=tests/hastub`, thread-pinned before `numpy`):

1. `dev/audit/rounds/round13/D7/s2-twin/m2_sysid_plant.py` (`D7.M2`, 28/114 enumerated cells; 86 extended mismatch/noise/light_new-weather cells listed in `REPORT.json` `not_reached` and `unfinished`).
2. `dev/audit/rounds/round13/D7/s2-twin/m3_learner_freeze.py` (`D7.M3`, 690/690 cells: 30 learners × 23 signals, plus direct production-symbol hooks on 5 seams).
3. `dev/audit/rounds/round13/D7/s2-twin/m4_implied_order.py` (`D7.M4`, 64/64 cells: 7 topologies × 6 objective checks, 6 `CoordinatorContext` fields, 4 `_ctx` write sites, 8 `publish` sites, 4 holder checks).

## Findings

| ID | Step | Severity | Class | Summary | Evidence -> Perturbation |
|---|---|---|---|---|---|
| `D7-s2-71` | `D7.M2` | high | `bug` / `P5` | `sysid.identify_slab` omits wind and rain from sample/gate, admitting `+15.00%` biased UA fits on all 4 adopting slab cells (`heavy_old` & `typical_slab`, sz & tz) with tighter half-width (`0.0297–0.0743`) than calm null (`0.0332–0.0926`) and weights `0.22–0.69`. | `+15.0000%` (`admit=1`) -> `0.0000%` (`wind_ms=0.0`) |
| `D7-s2-72` | `D7.M4` | high | `bug` / `P2` | `optimizer.py:5238-5259` scalar `objective` drops `Tracks.upper_slab` (index 8) when calling `terminal_cost`, diverging from `objective_batch` on `two_zone_floor_rad` and `two_zone_floor_floor`. | `+26.275325` currency -> `0.000000` (pass `tr[8]`) |
| `D7-s2-73` | `D7.M3` | high | `bug` / `N-confounded-learner` | `valve_store.observe_valve_shift` has no `learning_freeze` or `CONF_OUTDOOR_TEMP_ENTITY` check and runs at `coordinator.py:4402` before `_update_external_heat_detection` (4405) and `self._input_health = reader.health` (4407); all 9 freeze/stale conditions shift `valve_curve_shift_k` to `14.36 K`. | `9` ingested -> `0` (gate on `learning_freeze`) |
| `D7-s2-74` | `D7.M3` | medium | `bug` / `N-confounded-learner` | `_settle_defrost` omits `CONF_OUTDOOR_TEMP_ENTITY` from `power_frozen` (line 7026) and passes `keys=()` on line 7007; stale outdoor `2.0 °C` is ingested by both `DefrostDerate.observe` and `observe_duty`. | `2` ingested -> `0` (add `CONF_OUTDOOR_TEMP_ENTITY`) |
| `D7-s2-75` | `D7.M3` | medium | `bug` / `N-confounded-learner` | `ThermalLearning.track_comfort` omits `CONF_LOWER_FLOOR_TEMP_ENTITY`, so a stale lower sensor masked by `coordinator.py:4286` (upper-floor fallback) still feeds `CurveLearner.observe`. | `1` ingested -> `0` (add `CONF_LOWER_FLOOR_TEMP_ENTITY`) |
| `D7-s2-76` | `D7.M3` | low | `bug` / `N-confounded-learner` | `_dhw_probe_temperature` checks `Sample.PLANT` instead of `Sample.TANK_DRAW`, so `_dhw_accuracy.score_lead_predictions` scores occupied DHW lead promises while `away=True`. | `1` ingested -> `0` (use `Sample.TANK_DRAW`) |
| `D7-s2-77` | `D7.M4` | low | `hygiene` / `N-order-coupling` | `CoordinatorContext` is documented immutable, yet shares mutable `tanks` and `defrost_derate`, `_publish_params` mutates `_thermal_model.params` in place on `async_update_thermal_params`, and `old_ctx.publish` reverts `coord._ctx._thermal_params` to `old_ua`. | `clobbered=1`, `shared_mutable=2`, `old_model_sees_new_params=1` -> `clobbered=0` |

### M2 preset summary (`m2_sysid_plant.py`)

| Cell | `out` (°C) | `null_5min` bias / hw / admit | `cont_expm` | `wind_5ms` bias / hw / admit / w | `rain_2mm` bias / admit | `2exp` bias | `1st` bias |
|---|---|---|---|---|---|---|---|
| `light_new_sz` | 5.0 | `+0.0000%` / `0.2121` / False | n/a (no slab) | — | — | `+0.00%` | `-0.00%` (`ok`) |
| `light_new_tz` | 5.0 | `-0.0000%` / `0.1922` / False | n/a | — | — | `+0.06%` | `-0.00%` (`ok`) |
| `heavy_old_sz` | -5.0 | `+0.0000%` / `0.0684` / True | `+0.0000%` / `0.0684` / True | `+15.0000%` / `0.0562` / True / `0.410` | `+15.0000%` / True | `+44.43%` | refused |
| `heavy_old_tz` | 0.0 | `+0.0000%` / `0.0332` / True | n/a | `+15.0000%` / `0.0297` / True / `0.688` | `+15.0000%` / True | `+153.36%` | refused |
| `typical_slab_sz` | -10.0 | `+0.0000%` / `0.0926` / True | `+0.0000%` / `0.0932` / True | `+15.0000%` / `0.0743` / True / `0.221` | `+15.0000%` / True | `+24.17%` | refused |
| `typical_slab_tz` | 0.0 | `+0.0000%` / `0.0560` / True | n/a | `+15.0000%` / `0.0493` / True / `0.483` | `+15.0000%` / True | `+162.04%` | refused |

## Non-findings

- `last_buffer_trajectory`: absent in `custom_components/heatpump_optimizer/` at baseline; `HeatPumpOptimizer` shows `0.000000` drift across repeat, reversed, interleaved, and repeated `optimize()` calls, and `model_scratch_mutated_topos=0`.
- `sysid.identify_slab` calm exactness: `null_max_abs_bias_pct=0.0000%` across all 6 preset × topology cells; `cont_expm` gives `+0.0000%` on both single-zone slab presets.
- Two-zone unpriced structural mismatch (`loss_split`, `inter_zone_transfer`, `radiator_power_fraction`) remained within `±5.3%` in exploratory sweeps.
- `AccuracyTracker.record` under unavailable `CONF_POWER_ENTITY`: `CONF_POWER_ENTITY` is in `QUIET_WHEN_PUSHED_KEYS`, unavailable reads produce `actual_power_kw=None` / `actual_cost=None`, and `AccuracyTracker._paired` skips `None`.
- Live `ctx.publish` sites at `coordinator.py:3280` and `6225` are synchronous `@callback`s; scalar fields on `old_ctx` stay unchanged after `async_update_thermal_params` (`old_ctx_keeps_old_ua=1`).
- `draw_range.fold`, `FrequencyMap.observe`, and `EmitterLearner._step_store` are properly gated.

## Unfinished

- `D7.M2`: 86 of 114 extended mismatch/noise/`light_new`-weather cells in `enumerate_d7_s2.py M2` were not executed inside the committed `m2_sysid_plant.py` harness (each LM rollout fit takes ~4 s on the shared container).

## Leads (outside cells)

- `D7-s3` — `coordinator.py:HeatPumpOptimizerCoordinator._update_current_state`: `ctx = getattr(self, "_ctx", self)` at line 4242 spans multiple `await`s and is read at lines 4400, 4437, 4438.
- `D1-s2` — `coordinator.py:HeatPumpOptimizerCoordinator.async_update_thermal_params`: does not call `self._sysid.follow_plant(...)` directly before requesting a refresh at line 4211.
