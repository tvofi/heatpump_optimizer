# setpoint-climb (#5064), 9e06b7bb8d: blocks found, and the hold-only version

Not a verdict: that is given for the next head. Base is 2c64fe34. "Hold only" is 9e06b7bb with `ArbiterState.steps_under`
returning False: no step under the water because of the draw; the last value is still kept as the water passes it.
Simulated plants, no real pump.

## Blocks on 9e06b7bb

1. Repeated stops, with the start hysteresis read: a power meter 1-5 min late, or a pump whose lowest draw is 0.3-0.45 kW over
   the plan. 9-19 starts in 3 h against 0. With the late meter `low_stop` stays empty: the stop is never recorded.
2. #3380's house, start hysteresis not read, 0.5 and 1 K steps: 22-46 starts in 3 days against 3-13.

## Three hours (plan 1.5 kWh unless stated)

Starts / kWh / set-point at 0, 30, 60, 120, 180 min (highest).

| case | base | 9e06b7bb | hold only |
|---|---|---|---|
| reporting house, sensor exact | 0 / 5.69 / 45 flat (45) | 0 / 2.63 / 45 41 39 35 30 (44) | 0 / 5.69 / 45 flat (45) |
| reporting house, sensor +0.8 K | 0 / 8.36 / 45 54 55 55 55 (55) | 0 / 2.79 / 45 44 39 35 29 (45) | 0 / 6.14 / 45 46 46 46 46 (46) |
| climb case, sensor +0.5 K | 0 / 7.68 / 45 55 55 55 55 (55) | 0 / 2.70 / 45 43 41 37 32 (45) | 0 / 5.21 / 45 flat (45) |
| same, cold start at 33 | 0 / 8.78 / 33 43 49 55 55 (55) | 0 / 2.94 / 33 31 31 31 31 (33) | 0 / 3.43 / 33 flat (33) |
| same, plan 2 kW (6 kWh) | 0 / 10.07 / 47 54 55 55 55 (55) | 0 / 6.89 / 47 47 46 43 41 (49) | 0 / 8.34 / 47 48 48 48 48 (49) |
| same, meter false 0 kW for 6 min | 0 / 7.68 / 45 55 55 55 55 (55) | 0 / 7.17 / 45 46 53 53 53 (53) | 0 / 7.18 / 45 48 53 53 53 (54) |
| same, false 0 kW for 1 min | 0 / 7.68 / (55) | 0 / 2.81 / (46) | 0 / 5.95 / 45 48 48 48 48 (48) |
| block: meter late 1 min | 0 / 4.19 / 45 flat (45) | 17 / 2.87 / (46) | 0 / 4.19 / 45 flat (45) |
| block: meter late 2 min | 0 / 4.19 / 45 flat (45) | 18 / 2.54 / (45) | 0 / 4.19 / 45 flat (45) |
| block: meter late 5 min | 0 / 4.19 / 45 flat (45) | 12 / 2.02 / (45) | 0 / 4.19 / 45 flat (45) |
| block: late 5 min, 2 K step | 0 / 4.44 / 46 flat (46) | 9 / 2.21 / (46) | 0 / 4.44 / 46 flat (46) |
| block: lowest draw 0.3 kW over | 0 / 4.19 / 45 flat (45) | 9 / 2.48 / (45) | 0 / 4.19 / 45 flat (45) |
| block: lowest draw 0.45 kW over | 0 / 4.19 / 45 flat (45) | 19 / 2.50 / (47) | 0 / 4.19 / 45 flat (45) |

## #3380's house, three days, start hysteresis not read

Starts / kWh / highest. 9e06b7bb and hold only give the same file byte for byte.

| step, weather | plan kWh | base | hold only = 9e06b7bb |
|---|---|---|---|
| 0.1 K cold | 87.6 | 6 / 85.54 / 40 | 6 / 85.54 / 40 |
| 0.1 K mild | 32.98 | 12 / 36.04 / 33.8 | 12 / 36.04 / 33.8 |
| 0.5 K cold | 87.6 | 3 / 96.32 / 40 | 23 / 85.45 / 40 |
| 0.5 K mild | 32.98 | 9 / 48.39 / 40 | 32 / 38.41 / 34.5 |
| 1 K cold | 87.6 | 6 / 108.44 / 40 | 25 / 88.79 / 40 |
| 1 K mild | 32.98 | 9 / 50.61 / 36 | 37 / 45.46 / 35 |

With events (restart, hot water, unavailable entity), 0.5 and 1 K: 22-46 starts against 7-13, also the same in both.

Other rows, hold only against base: variants 0 of 162 over 1.1 x energy, 0 with more starts; bar 0 of 45 over 1.1 x,
2 with more starts, 191.8 to 101.5 kWh in all (9e06b7bb: 96.6).

## What hold only repairs and leaves

- Repairs the climb: the set-point settles within 1 K of where it began (2 K at most on the way), against 8-22 K of climb. A false 0 kW apart.
- Repairs block 1: these rows equal the base.
- Leaves the draw over the plan: 3.4-6.1 kWh on a plan of 1.5. Without a climb (exact sensor) it changes nothing.
- Leaves block 2 in full. There the kept value itself stops the pump: it may stand up to 1 K under the water when the
  hysteresis is not read, and this pump stops at 0.5 K. The step under the water is not the cause.
- False 0 kW for 6 min: 7.18 against the base's 7.68. The climb comes from the base's own start rule (round up, follow the
  water) acting on a stop that did not happen. Not worse than the base, but most of the repair is lost for that run.

Harness: `holdonly.py <tree> <tree with plants.py>`; `hoprobe.py <tree> /dev/null` counts kept and stepped values on the #3380 house (save `house3380_cloud.py` as `house3380.py` beside it).
