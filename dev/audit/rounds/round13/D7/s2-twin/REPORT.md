# Audit Round 13 — D7-s2-twin (`D7.M2`, `D7.M3`, `D7.M4`)

- Baseline SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Scope: `D7-s2` (`[{"files":["**"],"steps":["M2","M3","M4"]}]` over `custom_components/heatpump_optimizer/*.py`, 160 files)
- Model: `neon-high`
- Redispatched items: `C1` (`D7.M2`, examined), `C2` (`D7.M3`, examined), `C3` (`D7.M4`, examined)
- Exposure: none (no earlier round reports, paired finder directory, issues, or PRs inspected)
- Machine: Linux x86_64 4-core container (`thread_factor=1.000`, `swapins=0` on `m2_sysid_plant_ext.py`; counts, ratios, currency, and UA % biases are contention-immune)

## Method

Enumerators live in `dev/audit/rounds/round13/D7/s2-twin/enumerate_d7_s2.py` (`M2`, `M3`, `M4`).
Standalone harnesses (all run from repository root with `PYTHONPATH=tests/hastub`, thread-pinned before `numpy`):

1. `dev/audit/rounds/round13/D7/s2-twin/m2_sysid_plant.py` (`D7.M2`, 28/114 cells) + `dev/audit/rounds/round13/D7/s2-twin/m2_sysid_plant_ext.py` (`D7.M2`, remaining 86/114 cells, flushed per cell to `dev/audit/rounds/round13/D7/s2-twin/m2_ext_results.jsonl`, 0 re-runs of the original 28 cells; total 114/114 cells, `not_reached = []`).
2. `dev/audit/rounds/round13/D7/s2-twin/m3_learner_freeze.py` (`D7.M3`, 690/690 cells: 30 learners × 23 signals, plus direct production-symbol hooks on 5 seams).
3. `dev/audit/rounds/round13/D7/s2-twin/m4_implied_order.py` (`D7.M4`, 64/64 cells: 7 topologies × 6 objective checks, 6 `CoordinatorContext` fields, 4 `_ctx` write sites, 8 `publish` sites, 4 holder checks).

## Findings

All 7 existing findings (`D7-s2-71` through `D7-s2-77`) are preserved verbatim; the remaining 86 `D7.M2` cells uncovered no additional defect beyond `D7-s2-71`.

| ID | Step | Severity | Class | Summary | Evidence -> Perturbation |
|---|---|---|---|---|---|
| `D7-s2-71` | `D7.M2` | high | `bug` / `P5` | `sysid.identify_slab` omits wind and rain from sample/gate, admitting `+15.00%` biased UA fits on all 4 adopting slab cells (`heavy_old` & `typical_slab`, sz & tz) with tighter half-width (`0.0297–0.0743`) than calm null (`0.0332–0.0926`) and weights `0.22–0.69`. | `+15.0000%` (`admit=1`) -> `0.0000%` (`wind_ms=0.0`) |
| `D7-s2-72` | `D7.M4` | high | `bug` / `P2` | `optimizer.py:5238-5259` scalar `objective` drops `Tracks.upper_slab` (index 8) when calling `terminal_cost`, diverging from `objective_batch` on `two_zone_floor_rad` and `two_zone_floor_floor`. | `+26.275325` currency -> `0.000000` (pass `tr[8]`) |
| `D7-s2-73` | `D7.M3` | high | `bug` / `N-confounded-learner` | `valve_store.observe_valve_shift` has no `learning_freeze` or `CONF_OUTDOOR_TEMP_ENTITY` check and runs at `coordinator.py:4402` before `_update_external_heat_detection` (4405) and `self._input_health = reader.health` (4407); all 9 freeze/stale conditions shift `valve_curve_shift_k` to `14.36 K`. | `9` ingested -> `0` (gate on `learning_freeze`) |
| `D7-s2-74` | `D7.M3` | medium | `bug` / `N-confounded-learner` | `_settle_defrost` omits `CONF_OUTDOOR_TEMP_ENTITY` from `power_frozen` (line 7026) and passes `keys=()` on line 7007; stale outdoor `2.0 °C` is ingested by both `DefrostDerate.observe` and `observe_duty`. | `2` ingested -> `0` (add `CONF_OUTDOOR_TEMP_ENTITY`) |
| `D7-s2-75` | `D7.M3` | medium | `bug` / `N-confounded-learner` | `ThermalLearning.track_comfort` omits `CONF_LOWER_FLOOR_TEMP_ENTITY`, so a stale lower sensor masked by `coordinator.py:4286` (upper-floor fallback) still feeds `CurveLearner.observe`. | `1` ingested -> `0` (add `CONF_LOWER_FLOOR_TEMP_ENTITY`) |
| `D7-s2-76` | `D7.M3` | low | `bug` / `N-confounded-learner` | `_dhw_probe_temperature` checks `Sample.PLANT` instead of `Sample.TANK_DRAW`, so `_dhw_accuracy.score_lead_predictions` scores occupied DHW lead promises while `away=True`. | `1` ingested -> `0` (use `Sample.TANK_DRAW`) |
| `D7-s2-77` | `D7.M4` | low | `hygiene` / `N-order-coupling` | `CoordinatorContext` is documented immutable, yet shares mutable `tanks` and `defrost_derate`, `_publish_params` mutates `_thermal_model.params` in place on `async_update_thermal_params`, and `old_ctx.publish` reverts `coord._ctx._thermal_params` to `old_ua`. | `clobbered=1`, `shared_mutable=2`, `old_model_sees_new_params=1` -> `clobbered=0` |

### M2 base preset summary (28 cells, `m2_sysid_plant.py`)

| Cell | `out` (°C) | `null_5min` bias / hw / admit | `cont_expm` | `wind_5ms` bias / hw / admit / w | `rain_2mm` bias / admit | `2exp` bias | `1st` bias |
|---|---|---|---|---|---|---|---|
| `light_new_sz` | 5.0 | `+0.0000%` / `0.2121` / False | (in ext) | (in ext) | (in ext) | `+0.00%` | `-0.00%` (`ok`) |
| `light_new_tz` | 5.0 | `-0.0000%` / `0.1922` / False | (in ext) | (in ext) | (in ext) | `+0.06%` | `-0.00%` (`ok`) |
| `heavy_old_sz` | -5.0 | `+0.0000%` / `0.0684` / True | `+0.0000%` / `0.0684` / True | `+15.0000%` / `0.0562` / True / `0.410` | `+15.0000%` / True | `+44.43%` | refused |
| `heavy_old_tz` | 0.0 | `+0.0000%` / `0.0332` / True | (in ext) | `+15.0000%` / `0.0297` / True / `0.688` | `+15.0000%` / True | `+153.36%` | refused |
| `typical_slab_sz` | -10.0 | `+0.0000%` / `0.0926` / True | `+0.0000%` / `0.0932` / True | `+15.0000%` / `0.0743` / True / `0.221` | `+15.0000%` / True | `+24.17%` | refused |
| `typical_slab_tz` | 0.0 | `+0.0000%` / `0.0560` / True | (in ext) | `+15.0000%` / `0.0493` / True / `0.483` | `+15.0000%` / True | `+162.04%` | refused |

### M2 extended summary (86 cells, `m2_sysid_plant_ext.py` / `m2_ext_results.jsonl`)

Total: 86 measured, 37 admitted, 49 refused (including 8 `no_slab` on `light_new` and 9 `single_zone_inactive` on `single_zone`, all executed and confirmed `0.0000%`). Exact closure: `28 + 86 = 114`.

| Case | `n` | Bias range | Admitted | Admitted cell biases |
|---|---|---|---|---|
| `cont_expm` | 4 | `+0.00% .. +0.00%` | 2 | `heavy_old_tz:+0.00%`, `typical_slab_tz:+0.00%` |
| `gains_prior_+0.3kW` | 6 | `+3.47% .. +27.90%` | 4 | `heavy_old_sz:+3.47%`, `heavy_old_tz:+4.57%`, `typical_slab_sz:+5.26%`, `typical_slab_tz:+8.19%` |
| `noise_0.02C` | 6 | `-18.04% .. +1.18%` | 2 | `heavy_old_tz:+1.18%`, `typical_slab_tz:-0.45%` |
| `outdoor_offset_+0.5K` | 6 | `+1.53% .. +3.17%` | 4 | `heavy_old_sz:+1.83%`, `heavy_old_tz:+2.42%`, `typical_slab_sz:+1.53%`, `typical_slab_tz:+2.41%` |
| `quantized_0.1C` | 6 | `-6.30% .. +20.15%` | 2 | `heavy_old_tz:-0.09%`, `typical_slab_tz:-0.41%` |
| `rain_2mm` | 2 | `+15.00% .. +15.00%` | 0 | (both `light_new` refused at `hw=0.1668–0.1671`) |
| `room_drift_+0.02C_h` | 6 | `-13.95% .. -3.99%` | 1 | `heavy_old_tz:-4.09%` (`hw=0.0761`) |
| `room_drift_+0.05C_h` | 6 | `-28.14% .. -10.05%` | 0 | — |
| `slab_mass_x0.7` | 6 | `-15.61% .. +0.00%` | 2 | `heavy_old_tz:-0.08%`, `typical_slab_tz:-0.20%` |
| `slab_mass_x1.3` | 6 | `+0.00% .. +8.61%` | 3 | `heavy_old_sz:+5.69%` (`hw=0.0889`), `heavy_old_tz:+0.05%`, `typical_slab_tz:+0.11%` |
| `slab_transfer_x0.7` | 6 | `-3.89% .. +0.04%` | 3 | `heavy_old_sz:-3.89%` (`hw=0.0861`), `heavy_old_tz:+0.04%`, `typical_slab_tz:+0.02%` |
| `slab_transfer_x1.3` | 6 | `-0.03% .. +3.31%` | 2 | `heavy_old_tz:-0.03%`, `typical_slab_tz:-0.01%` |
| `two_zone_interzone_x2.0` | 6 | `+0.00% .. +2.31%` | 4 | `heavy_old_sz:+0.00%`, `heavy_old_tz:+1.52%`, `typical_slab_sz:+0.00%`, `typical_slab_tz:+2.31%` |
| `two_zone_loss_split_skew` | 6 | `-5.27% .. +0.00%` | 4 | `heavy_old_sz:+0.00%`, `heavy_old_tz:-5.27%`, `typical_slab_sz:+0.00%`, `typical_slab_tz:-3.34%` |
| `two_zone_rad_frac_skew` | 6 | `-7.60% .. +4.60%` | 4 | `heavy_old_sz:+0.00%`, `heavy_old_tz:+4.60%`, `typical_slab_sz:+0.00%`, `typical_slab_tz:+3.32%` |
| `wind_5ms` | 2 | `+15.00% .. +15.00%` | 0 | (both `light_new` refused at `hw=0.1668–0.1671`) |

Note on `gains_prior_+0.3kW`: `SystemIdentification.seed_from_plant()` resets `config.gains_prior_kw` from the plant (`sysid.py:1946`), so `m2_sysid_plant_ext.py` applies the `+0.3 kW` prior offset after seeding. Because `SLAB_INTERCEPT_PRIOR_SD_KW = 0.1 kW`, `+0.3 kW` is a `3.0σ` shift against a `1.96σ` prior interval; `light_new` is refused (`+27.84%..+27.90%`), and the adopting two-zone cells show `|log(ua_fit/ua_true)| / hw` of `1.40x` (`heavy_old_tz`) and `1.51x` (`typical_slab_tz`), matching `3.0 / 1.96 = 1.53x`.

## Non-findings

- `last_buffer_trajectory`: absent in `custom_components/heatpump_optimizer/` at baseline; `HeatPumpOptimizer` shows `0.000000` drift across repeat, reversed, interleaved, and repeated `optimize()` calls, and `model_scratch_mutated_topos=0`.
- `sysid.identify_slab` calm exactness: `null_max_abs_bias_pct=0.0000%` across all 6 preset × topology cells; `cont_expm` gives `0.0000%` across all 6 preset × topology cells (2 in `m2_sysid_plant.py` + 4 in `m2_sysid_plant_ext.py`).
- Two-zone structural mismatch (18 cells in `m2_sysid_plant_ext.py`): `loss_split_skew` (35/65), `interzone_x2.0`, and `rad_frac_skew` (-0.15) remained within `±5.3%` on adopting slab two-zone presets (all covered by `hw`), refused on `light_new_tz`, and `0.0000%` on `single_zone`.
- `light_new` `wind_5ms` / `rain_2mm` (4 cells): `+15.0000%` bias, all 4 refused (`hw=0.1668–0.1671 > 0.0953`).
- `outdoor_offset_+0.5K` (6 cells): `+1.5342%..+3.1660%`; all 4 adopting slab cells covered by `hw` (`0.0333–0.0934`), `light_new` refused.
- `gains_prior_+0.3kW` (6 cells, `3.0σ` shift of `SLAB_INTERCEPT_PRIOR_SD_KW = 0.1`): `light_new` refused (`+27.84%..+27.90%`); adopting slab cells `+3.4704%..+8.1896%` (consistent with a `3σ` tail of a `1.96σ` prior interval).
- `room_drift_+0.02C_h` / `+0.05C_h` (12 cells): 11 refused; `heavy_old_tz/+0.02C_h` admitted at `-4.0881%` inside `hw=0.0761` (`hw_noise=0.0418`).
- `quantized_0.1C` and `noise_0.02C` (12 cells, deterministic SHA-256 per-cell seeds): all single-zone cells refused (including `typical_slab_sz/quantized_0.1C=+20.1487%`, `hw=0.1057` and `heavy_old_sz/noise_0.02C=-18.0448%`, `hw=inf`); admitted two-zone cells stayed within `-0.4454%..+1.1802%`. An extra 65-cell quantization phase × outdoor sweep (`out` in `[-5, 3] °C`, `baseline` in `21.00..21.08 °C`) admitted 0 cells with `|bias| >= 5%`.
- `slab_mass_x0.7/x1.3` and `slab_transfer_x0.7/x1.3` (24 cells): `light_new` `no_slab` `0.0000%` (refused); severe single-zone misses refused (`-15.61%`, `-10.85%`, `+8.61%`); all admitted cells covered by `hw`.
- `AccuracyTracker.record` under unavailable `CONF_POWER_ENTITY`: `CONF_POWER_ENTITY` is in `QUIET_WHEN_PUSHED_KEYS`, unavailable reads produce `actual_power_kw=None` / `actual_cost=None`, and `AccuracyTracker._paired` skips `None`.
- Live `ctx.publish` sites at `coordinator.py:3280` and `6225` are synchronous `@callback`s; scalar fields on `old_ctx` stay unchanged after `async_update_thermal_params` (`old_ctx_keeps_old_ua=1`).
- `draw_range.fold`, `FrequencyMap.observe`, and `EmitterLearner._step_store` are properly gated.

## Unfinished

None (`D7.M2` 114/114, `D7.M3` 690/690, `D7.M4` 64/64; `not_reached = []` for all steps).

## Leads (outside cells)

- `D7-s3` — `coordinator.py:HeatPumpOptimizerCoordinator._update_current_state`: `ctx = getattr(self, "_ctx", self)` at line 4242 spans multiple `await`s and is read at lines 4400, 4437, 4438.
- `D1-s2` — `coordinator.py:HeatPumpOptimizerCoordinator.async_update_thermal_params`: does not call `self._sysid.follow_plant(...)` directly before requesting a refresh at line 4211.
