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
