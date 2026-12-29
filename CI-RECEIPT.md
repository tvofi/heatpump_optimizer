# CI-RECEIPT: r12-xeon-combi-bd31cd4b

- Target: `origin/handoff/r12-batch-r-plus-combi-layered` @ `bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182`
- Baseline: `origin/main` (`GOLDEN_REF=origin/main`)
- Status: PASS
- CPU: Model name: INTEL(R) XEON(R) PLATINUM 8581C CPU @ 2.10GHz
- AVX-512 flags: avx512f avx512dq avx512ifma avx512cd avx512bw avx512vl avx512_bf16 avx512vbmi avx512_vbmi2 avx512_vnni avx512_bitalg avx512_vpopcntdq avx512_fp16

## Check Exit Codes

| Check | Exit Code | Summary |
| --- | ---: | --- |
| `tests/env_drift.py` (`GOLDEN_MODE=drift`) | 0 | NO UNCLAIMED DRIFT (5/5 sensitive scenarios); NO STALE FIXTURE (5/5) |
| `tests/features_surface.py` | 0 | ALL 1392 FEATURE CHECKS (surface) PASSED |
| `tests/features_dhw.py` | 0 | ALL 196 FEATURE CHECKS (DHW SEAM) PASSED |

## Full `tests/env_drift.py` Output

```text
==========================================================================
DRIFT BASELINE CACHE MISS (no entry for this key) -- capturing origin/main from scratch
  key       015f4d303e2dd91c17806a50a30f5af1283ca342ec309bf0a19f03ef5e4289a9
  entry     <cache>/heatpump_optimizer/drift-baseline/015f4d303e2dd91c17806a50a30f5af1283ca342ec309bf0a19f03ef5e4289a9.json
    baseline_commit  00de0cd51085
    baseline_tree    f0945571564f
    cache_format     391552c099c1
    driver_sha256    f5025269ef5b
    environment      6a4324b3e431
    interpreter      f6450a9e4931
    mode             294c1d09adfd
    numeric_probe    554d2f4cd907
    numpy_build      706d9da04a53
    packages         214aa171e0fa
    platform         ae044bfb09a5
    sensitive        541346c5f2b4
==========================================================================
  captured 5 scenarios from branch
  captured 5 scenarios from baseline
  cached   the origin/main baseline under key 015f4d303e2dd91c in <cache>/heatpump_optimizer/drift-baseline/015f4d303e2dd91c17806a50a30f5af1283ca342ec309bf0a19f03ef5e4289a9.json

########## committed fixtures: staleness (#347) ##########
  5 fixture(s) compared against this tree's capture; 0 of them float-free and compared exactly.

  values (reported, never failed): 5 fixture(s), 4349 leaf/leaves differ from the committed files in value alone.
  A float-bearing fixture can only be re-recorded honestly in the environment
  that records them all; a dev box would poison it. Nothing here is failed on.
  no committed fixture is stale
  CLAIMED valve_storage_smart_write: 687 leaves moved (baseline_cost down (129.251 -> 128.251): R12-SEAM-solver-tank-credit; predicted_savings down (60.242 -> 60.217), baseline_cost unmoved: R12-SIMPLIFY-P08, one continuation moves every zone's starts)
         valve_storage_smart_write.baseline_cost: 129.250849 vs 128.742349
         valve_storage_smart_write.buffer_temp_trajectory[1]: 32.281225 vs 32.283618
         valve_storage_smart_write.buffer_temp_trajectory[2]: 32.597131 vs 32.599233
  CLAIMED valve_upper_direct_slab: 660 leaves moved (baseline_cost down (126.301 -> 126.207): R12-SEAM-solver-tank-credit; predicted_savings down (59.337 -> 59.275), baseline_cost unmoved: R12-SIMPLIFY-P08, one continuation moves every zone's starts)
         valve_upper_direct_slab.baseline_cost: 126.300702 vs 127.762174
         valve_upper_direct_slab.buffer_temp_trajectory[1]: 31.963402 vs 31.674737
         valve_upper_direct_slab.buffer_temp_trajectory[2]: 31.996782 vs 31.497395
  CLAIMED wood_coil: 861 leaves moved (baseline_cost down (144.082 -> 143.083): R12-SEAM-solver-tank-credit; predicted_savings up (76.580 -> 76.680), baseline_cost unmoved: R12-SIMPLIFY-P08, one continuation moves every zone's starts)
         wood_coil.baseline_cost: 144.082013 vs 143.573512
         wood_coil.buffer_temp_trajectory[1]: 31.986588 vs 32.86398
         wood_coil.buffer_temp_trajectory[2]: 35.39745 vs 36.280551
  CLAIMED wood_two_tank: 777 leaves moved (baseline_cost down (129.251 -> 128.251): R12-SEAM-solver-tank-credit; predicted_savings up (70.572 -> 70.628), baseline_cost unmoved: R12-SIMPLIFY-P08, one continuation moves every zone's starts)
         wood_two_tank.baseline_cost: 129.250849 vs 128.742349
         wood_two_tank.buffer_temp_trajectory[1]: 35.452724 vs 35.438096
         wood_two_tank.buffer_temp_trajectory[2]: 38.836657 vs 38.816908
  CLAIMED wood_two_tank_smart_write: 771 leaves moved (baseline_cost down (129.251 -> 128.251): R12-SEAM-solver-tank-credit; predicted_savings down (70.926 -> 70.919), baseline_cost unmoved: R12-SIMPLIFY-P08, one continuation moves every zone's starts)
         wood_two_tank_smart_write.baseline_cost: 129.250849 vs 128.742349
         wood_two_tank_smart_write.buffer_temp_trajectory[1]: 35.448142 vs 35.442694
         wood_two_tank_smart_write.buffer_temp_trajectory[2]: 38.829511 vs 38.827279
  unjudged claim for away_setback: not captured in this mode
  unjudged claim for building_preset: not captured in this mode
  unjudged claim for capacity_curve: not captured in this mode
  unjudged claim for capacity_tariff: not captured in this mode
  unjudged claim for capacity_tariff_15min: not captured in this mode
  unjudged claim for confidence_margins: not captured in this mode
  unjudged claim for cool_rainy_summer: not captured in this mode
  unjudged claim for coord_all_features: not captured in this mode
  unjudged claim for coord_dhw: not captured in this mode
  unjudged claim for coord_grid_fee: not captured in this mode
  unjudged claim for coord_minimal: not captured in this mode
  unjudged claim for coord_pv_forecast_sensor: not captured in this mode
  unjudged claim for coord_two_zone: not captured in this mode
  unjudged claim for cop_scale_learned: not captured in this mode
  unjudged claim for cycling_cost: not captured in this mode
  unjudged claim for dhw_cold_tank: not captured in this mode
  unjudged claim for dhw_large_tank: not captured in this mode
  unjudged claim for dhw_learned_windows: not captured in this mode
  unjudged claim for dhw_schedule_off: not captured in this mode
  unjudged claim for everything_on: not captured in this mode
  unjudged claim for external_heat_active: not captured in this mode
  unjudged claim for extreme_prices: not captured in this mode
  unjudged claim for flat_prices: not captured in this mode
  unjudged claim for fuse_guard: not captured in this mode
  unjudged claim for horizon_48h: not captured in this mode
  unjudged claim for horizon_6h: not captured in this mode
  unjudged claim for legionella_due: not captured in this mode
  unjudged claim for legionella_due_low_setpoint: not captured in this mode
  unjudged claim for legionella_off: not captured in this mode
  unjudged claim for mild_windy_rain: not captured in this mode
  unjudged claim for narrow_band: not captured in this mode
  unjudged claim for negative_prices: not captured in this mode
  unjudged claim for peak_masked: not captured in this mode
  unjudged claim for precip_snow: not captured in this mode
  unjudged claim for price_risk: not captured in this mode
  unjudged claim for shoulder: not captured in this mode
  unjudged claim for shoulder_two_zone: not captured in this mode
  unjudged claim for start_above_band: not captured in this mode
  unjudged claim for start_below_band: not captured in this mode
  unjudged claim for summer_dhw_only: not captured in this mode
  unjudged claim for tariff_plus_two_zone: not captured in this mode
  unjudged claim for valve_storage: not captured in this mode
  unjudged claim for valve_storage_flat_prices: not captured in this mode
  unjudged claim for valve_storage_low_target: not captured in this mode
  unjudged claim for valve_storage_small_tank: not captured in this mode
  unjudged claim for wide_band: not captured in this mode
  unjudged claim for winter_single_dhw: not captured in this mode
  unjudged claim for winter_single_no_dhw: not captured in this mode
  unjudged claim for winter_two_zone_dhw: not captured in this mode
  unjudged claim for winter_two_zone_no_dhw: not captured in this mode

NOT EVALUATED: 50 claim(s) name scenarios that
this mode does not capture, so they were neither honoured
nor called stale here: away_setback, building_preset, capacity_curve, capacity_tariff, capacity_tariff_15min, confidence_margins, cool_rainy_summer, coord_all_features, coord_dhw, coord_grid_fee, coord_minimal, coord_pv_forecast_sensor, coord_two_zone, cop_scale_learned, cycling_cost, dhw_cold_tank, dhw_large_tank, dhw_learned_windows, dhw_schedule_off, everything_on, external_heat_active, extreme_prices, flat_prices, fuse_guard, horizon_48h, horizon_6h, legionella_due, legionella_due_low_setpoint, legionella_off, mild_windy_rain, narrow_band, negative_prices, peak_masked, precip_snow, price_risk, shoulder, shoulder_two_zone, start_above_band, start_below_band, summer_dhw_only, tariff_plus_two_zone, valve_storage, valve_storage_flat_prices, valve_storage_low_target, valve_storage_small_tank, wide_band, winter_single_dhw, winter_single_no_dhw, winter_two_zone_dhw, winter_two_zone_no_dhw
Only the five sensitive fixtures are captured without
--all; run with --all (as CI does) to judge the rest.

NO UNCLAIMED DRIFT: 5 scenario(s) checked against origin/main
NO STALE FIXTURE: 5 committed fixture(s) still match what this tree computes
```
