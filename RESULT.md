done

# m1-skylakex: valve_storage_low_target on AVX-512

Head 897ad68493c99734f24491af63b52992f74ad281, main 5f85c2f1743fcf3e5db7ce83e10010721040c5d1.

## Answer

- **It reproduces.** On SkylakeX: `DRIFT valve_storage_low_target: 547 leaves`, as in CI run 52753276721. On Haswell it moves 0 leaves. No cross-run variation: the null control differs in 0 of 57 fixtures for main and head under both kernels.
- **Is the head's plan on SkylakeX dearer than main's? Yes, slightly.** predicted_cost + deferred_energy_cost: 68.604245 -> 68.689075 = **+0.084830 (+0.124 %)**. Comfort shortfall also slightly larger: 0.5539 -> 0.5606 degree hours (+0.0067), lowest room temperature 16.5066 -> 16.5026 C. One compressor start fewer (6 -> 5). The shortfall is in degree hours and is not added into the percentage.
- **Scale.** Main against itself across kernels on this fixture: 68.604245 (SkylakeX) vs 68.683662 (Haswell), a gap of 0.116 %. The head's SkylakeX sum is 0.008 % above the Haswell sum (main and head identical there). So the +0.124 % is the size of main's own processor-type spread: on SkylakeX main lands on a cheaper local optimum that the head does not. That reading (basin jitter) is an inference; the measured fact is that the head's SkylakeX plan is dearer than main's SkylakeX plan.
- winter_two_zone_no_dhw also moves on SkylakeX only (467 leaves, may-drift); there the head's sum is 0.039 % cheaper, shortfall +0.0025 degree hours.

## Fixtures moving, per kernel

No other fixture is DRIFT on either kernel. CLAIMED: valve_storage_flat_prices (SkylakeX 795, Haswell 834), valve_storage_small_tank (621, 648). MAY-DRIFT: the rows marked "yes" in the table below, with their counts. winter_two_zone_no_dhw is MAY-DRIFT on SkylakeX and does not move on Haswell.

## Method notes

- `grep -c avx512f /proc/cpuinfo` = 4; threadpoolctl shows the forced architecture for numpy's and scipy's OpenBLAS (logs/kernels.txt).
- OMP/OPENBLAS/MKL_NUM_THREADS=1, as CI pins them; DRIFT_NO_CACHE=1, so no baseline was shared between kernels.
- The values come from separate `env_drift.py --capture` runs (the worker `--all` uses), main and head from their own worktrees. The null control is a second capture of the same tree.
- "Minimum used" is the scenario's OptimizationConfig.min_temp; shortfall sums both zones at 0.25 h steps (scripts/analyze.py).

## Commands and return codes

Per job (scripts/run.sh), K in {SkylakeX, Haswell}, with OPENBLAS_CORETYPE=K:

- drift: `python3 tests/env_drift.py --all 5f85c2f1743fcf3e5db7ce83e10010721040c5d1` in the head worktree
- main, main2, head, head2: `python3 tests/env_drift.py --capture <tree> <capdir>/K-<job>.json --all`
- tables: `python3 scripts/analyze.py <capdir>` in the head worktree, rc 0

drift rc 1 on SkylakeX (the DRIFT above), rc 0 on Haswell; every capture rc 0:

```
job=head2 kernel=SkylakeX rc=0 seconds=513
job=head kernel=SkylakeX rc=0 seconds=520
job=main kernel=SkylakeX rc=0 seconds=911
job=main2 kernel=SkylakeX rc=0 seconds=916
job=drift kernel=SkylakeX rc=1 seconds=1437
job=main kernel=Haswell rc=0 seconds=916
job=head2 kernel=Haswell rc=0 seconds=584
job=head kernel=Haswell rc=0 seconds=595
job=drift kernel=Haswell rc=0 seconds=1505
job=main2 kernel=Haswell rc=0 seconds=819
```

## Null control (same tree, same kernel, captured twice): fixtures differing / leaves

- SkylakeX main: 57 fixtures, 0 differ 
- SkylakeX head: 57 fixtures, 0 differ 
- Haswell main: 57 fixtures, 0 differ 
- Haswell head: 57 fixtures, 0 differ 

## main -> head, leaves moved per fixture per kernel

| fixture | SkylakeX | Haswell | may-drift |
|---|---|---|---|
| everything_on | 776 | 738 | yes |
| shoulder_two_zone | 472 | 479 | yes |
| tariff_plus_two_zone | 790 | 734 | yes |
| valve_storage | 498 | 495 | yes |
| valve_storage_flat_prices | 795 | 834 |  |
| valve_storage_low_target | 547 | 0 |  |
| valve_storage_small_tank | 621 | 648 |  |
| valve_storage_smart_write | 422 | 422 | yes |
| valve_upper_direct_slab | 444 | 462 | yes |
| winter_two_zone_dhw | 563 | 589 | yes |
| winter_two_zone_no_dhw | 467 | 0 | yes |
| wood_coil | 753 | 753 | yes |
| wood_two_tank | 578 | 604 | yes |
| wood_two_tank_smart_write | 449 | 654 | yes |

## same tree across kernels (SkylakeX vs Haswell), leaves

- main: away_setback 197, capacity_tariff 581, capacity_tariff_15min 599, confidence_margins 22, cool_rainy_summer 149, everything_on 692, flat_prices 24, fuse_guard 386, horizon_48h 387, mild_windy_rain 4, narrow_band 301, precip_snow 53, shoulder 334, shoulder_two_zone 424, start_below_band 53, tariff_plus_two_zone 779, valve_storage 502, valve_storage_flat_prices 812, valve_storage_low_target 552, valve_storage_small_tank 634, valve_storage_smart_write 412, valve_upper_direct_slab 438, winter_two_zone_dhw 532, winter_two_zone_no_dhw 441, wood_coil 645, wood_two_tank 577, wood_two_tank_smart_write 441
- head: away_setback 197, capacity_tariff 581, capacity_tariff_15min 599, confidence_margins 22, cool_rainy_summer 149, everything_on 749, flat_prices 24, fuse_guard 386, horizon_48h 387, mild_windy_rain 4, narrow_band 301, precip_snow 53, shoulder 334, shoulder_two_zone 392, start_below_band 53, tariff_plus_two_zone 768, valve_storage 494, valve_storage_flat_prices 773, valve_storage_low_target 517, valve_storage_small_tank 652, valve_storage_smart_write 419, valve_upper_direct_slab 455, winter_two_zone_dhw 572, winter_two_zone_no_dhw 455, wood_coil 699, wood_two_tank 593, wood_two_tank_smart_write 690

## values: fixtures moving on one kernel only, plus valve_storage_low_target


### valve_storage_low_target

| field | SkylakeX main | SkylakeX head | Haswell main | Haswell head |
|---|---|---|---|---|
| predicted_cost | 42.065426 | 42.176357 | 42.187104 | 42.187104 |
| deferred_energy_cost | 26.538819 | 26.512718 | 26.496558 | 26.496558 |
| predicted_savings | 59.505327 | 59.420497 | 59.425911 | 59.425911 |
| savings_percentage | 46.448775 | 46.382558 | 46.386784 | 46.386784 |
| baseline_cost | 128.109572 | 128.109572 | 128.109572 | 128.109572 |
| compressor_starts | 6 | 5 | 6 | 6 |
| minimum used (C) | 17.0000 | 17.0000 | 17.0000 | 17.0000 |
| lowest room temp (C) | 16.5066 | 16.5026 | 16.5062 | 16.5062 |
| degree hours under minimum | 0.5539 | 0.5606 | 0.5544 | 0.5544 |
| predicted_cost + deferred_energy_cost | 68.604245 | 68.689075 | 68.683662 | 68.683662 |

SkylakeX: head vs main cost sum +0.084830 (+0.1237 %)

Haswell: head vs main cost sum +0.000000 (+0.0000 %)

### winter_two_zone_no_dhw

| field | SkylakeX main | SkylakeX head | Haswell main | Haswell head |
|---|---|---|---|---|
| predicted_cost | 57.53505 | 57.464738 | 57.531913 | 57.531913 |
| deferred_energy_cost | 11.336181 | 11.379661 | 11.327742 | 11.327742 |
| predicted_savings | 63.81318 | 63.840012 | 63.824756 | 63.824756 |
| savings_percentage | 48.093954 | 48.114176 | 48.102679 | 48.102679 |
| baseline_cost | 132.684411 | 132.684411 | 132.684411 | 132.684411 |
| compressor_starts | 4 | 4 | 4 | 4 |
| minimum used (C) | 17.0000 | 17.0000 | 17.0000 | 17.0000 |
| lowest room temp (C) | 16.5324 | 16.5298 | 16.5329 | 16.5329 |
| degree hours under minimum | 0.3362 | 0.3387 | 0.3357 | 0.3357 |
| predicted_cost + deferred_energy_cost | 68.871231 | 68.844399 | 68.859655 | 68.859655 |

SkylakeX: head vs main cost sum -0.026832 (-0.0390 %)

Haswell: head vs main cost sum +0.000000 (+0.0000 %)
