CONDITION MET 6d1eb7ec38f99b513436f13b63d0e92009309a95

# field-house-final

FINAL was run as f2d7113d32923f7956b41aa1b7b0f9d72a417d03, the tip of handoff-wip/r12-last-hold-speed when claimed. The branch has since moved to 6d1eb7ec38f99b513436f13b63d0e92009309a95; the two differ only in tests/features_model.py and mutation-ledger files (custom_components and the test stubs the lives import are identical), so the verdict names the newer head. v11.3.5 is 84f71d783d, v11.2.0 ab7f45c2ad.
82 lives, all ended with exit 0, no stderr, every plan `optimal`. Four days counted after half a day lived in, a plan every hour, end heat counted.

## Verdict on the rule for "worse"

- **Cost:** FINAL is cheaper than v11.3.5 and v11.2.0 in every combi cell of the table below. No cell is worse.
- **Rooms:** no FINAL life goes under 20 C (lowest 20.26). Its rooms run cooler: field house mean 20.55 to 20.80 C, v11.3.5 21.08 to 21.34, v11.2.0 20.84 to 21.57. So part of the saving is cooler rooms inside the band.
- **Hot water:** strictly, this is not zero. Over four days FINAL misses 0.00 to 0.06 K.h under 45 C at the tap on the field house (0.11 tank in tank, 0.07 uniform); v11.3.5 misses 0.00 to 0.01, above the seed scatter. v11.2.0 misses 0.00 to 1.59 with one probe and 0.00 to 0.27 with two; with two probes at 7 C it misses 0.00 and FINAL 0.01 to 0.05.
  **My judgement, not a measurement:** 0.11 K.h spread over about 1.9 h of tapping is a mean shortfall of about 0.06 K, and the figure measured before (at most 0.10 K.h) was taken as meeting the condition. If any miss above v11.3.5's counts as worse, the verdict is NOT MET on this point alone.
- **Store:** field house at most 50.8 C (limit 70); uniform 56.1 against v11.3.5's 51.0.
- **Starts:** FINAL 26 to 49 on the field house, v11.3.5 46 to 96, v11.2.0 20 to 52. With two probes at -10 C FINAL starts more often than v11.2.0 (30 to 47 against 20 to 27).
- **Longest solve (processor s, four lives side by side on four cores):** FINAL 7.0, v11.2.0 7.3, v11.3.5 28.2.

## The savings sentence in NOTES-v12.md

Typical prices, one probe, two seeds, FINAL against v11.3.5. No figure differs by more than the seed spread, so no new figure is called for.

| house | out C | sentence | measured | seed spread |
|---|---|---|---|---|
| field, layered | -10 | 37 % | 36.3 % | 4.1 % |
| field, layered | 2 | 35 % | 33.0 % | 4.2 % |
| field, layered | 7 | 27 % | 28.3 % | 2.7 % |
| uniform | -10 / 2 / 7 | 20 / 2 / 12 % | 20.2 / 2.4 / 12.0 % | 0.8 / 0.1 / 1.1 % |
| tank in tank | -10 / 2 / 7 | 36 / 31 / 30 % | 35.8 / 32.8 / 30.1 % | 0.3 / 2.7 / 3.0 % |

The sentence names no price shape. At moderate prices the field house saves 19.6 % at -10 C and 22.9 % at 7 C (one probe).

## Null

- The same head twice (field house, -10 and 7 C): every figure identical, timings aside.
- Separate tanks, one seed, FINAL against v11.3.5: not identical. FINAL 1.3 % (-10 C) and 1.6 % (7 C) cheaper, rooms equal, tap 6.87 against 7.83 K.h and 6.58 against 6.58, starts 29 against 39 and 34 against 41. Both versions miss that much water in this set-up.

## How it was run, and what differs from the earlier harness

- `harness/` holds life.py, plant.py, houses.py, settings.py and shapes.py of probe/pre-t-review-brc3-engine-22fe976d. Changes: a longest-solve figure; a lock name per job; the 2 C day of the brc4 harness (needed for the sentence); and, for two probes, v11.2.0 and v11.3.5 get the one level their own `tank_levels` takes (the buffer probe, else the hot-water probe).
- FINAL reaches each combi house through `store_as_two_tanks`, the call its entry migration makes; the uniform house also gets the owner's answer. The layered and tank-in-tank houses are left unanswered.
- With one probe FINAL's lower level follows its own previous plan; with two it reads the lower probe.
- Seeds 1 and 2 are a price noise of one in a million. Spread is the widest of any version in the cell, as a share of its mean.
- Set-up figures only; no installation's data.
- Raw lines in `out/lives/`, run order and times in `out/lives.log`.

## Cost per cell (mean of the seeds, a day, end heat counted)

| house | probes | out C | price | FINAL cost a day | v11.3.5 | FINAL against v11.3.5 | v11.2.0 | FINAL against v11.2.0 | seed spread |
|---|---|---|---|---|---|---|---|---|---|
| field | 1 | -10 | moderate | 51.04 | 63.50 | -19.6 % | 59.74 | -14.6 % | 2.8 % |
| field | 1 | -10 | typical | 44.42 | 69.69 | -36.3 % | 66.35 | -33.0 % | 4.1 % |
| field | 1 | 2 | typical | 21.34 | 31.84 | -33.0 % | - | - | 4.2 % |
| field | 1 | 7 | moderate | 15.73 | 20.39 | -22.9 % | 21.16 | -25.6 % | 1.9 % |
| field | 1 | 7 | typical | 15.75 | 21.95 | -28.3 % | 22.89 | -31.2 % | 2.7 % |
| field | 2 | -10 | moderate | 49.54 | 64.09 | -22.7 % | 59.23 | -16.4 % | 0.6 % |
| field | 2 | -10 | typical | 42.90 | 68.99 | -37.8 % | 63.29 | -32.2 % | 2.3 % |
| field | 2 | 7 | moderate | 15.30 | 21.35 | -28.3 % | 21.42 | -28.5 % | 1.8 % |
| field | 2 | 7 | typical | 15.06 | 21.78 | -30.8 % | 23.86 | -36.9 % | 5.7 % |
| field-tank | 1 | -10 | typical | 44.44 | 69.17 | -35.8 % | - | - | 0.3 % |
| field-tank | 1 | 2 | typical | 21.64 | 32.19 | -32.8 % | - | - | 2.7 % |
| field-tank | 1 | 7 | typical | 15.73 | 22.50 | -30.1 % | - | - | 3.0 % |
| field-uniform | 1 | -10 | typical | 56.00 | 70.21 | -20.2 % | - | - | 0.8 % |
| field-uniform | 1 | 2 | typical | 31.65 | 32.44 | -2.4 % | - | - | 0.1 % |
| field-uniform | 1 | 7 | typical | 19.01 | 21.59 | -12.0 % | - | - | 1.1 % |
| no-combi | 1 | -10 | typical | 40.72 | 41.25 | -1.3 % | - | - | 0.0 % |
| no-combi | 1 | 7 | typical | 11.87 | 12.06 | -1.6 % | - | - | 0.0 % |

## Every life

`set`: i1 one probe, i2 two probes, kind and two the other combi kinds and the 2 C cells, sep separate tanks, null the repeat.

| set | house | probes | out C | price | seed | version | cost a day | kWh a day | K.h tap under 45 | rooms lowest | highest | mean | K.h under 20 day | night under 19.5 | store max C | starts | longest solve s | end heat kWh |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| i1 | field | 1 | -10 | moderate | 1 | FINAL | 51.35 | 42.1 | 0.00 | 20.41 | 21.0 | 20.76 | 0.0 | 0.0 | 50.8 | 30 | 4.27 | 0.48 |
| i1 | field | 1 | -10 | moderate | 1 | v11.3.5 | 63.52 | 46.5 | 0.00 | 21.03 | 21.15 | 21.08 | 0.0 | 0.0 | 50.3 | 96 | 12.21 | -0.54 |
| i1 | field | 1 | -10 | moderate | 1 | v11.2.0 | 60.58 | 42.9 | 1.39 | 20.26 | 21.33 | 20.9 | 0.0 | 0.0 | 49.3 | 32 | 6.4 | 7.98 |
| i1 | field | 1 | -10 | moderate | 2 | FINAL | 50.74 | 42.3 | 0.00 | 20.51 | 20.99 | 20.75 | 0.0 | 0.0 | 50.8 | 26 | 5.3 | 1.08 |
| i1 | field | 1 | -10 | moderate | 2 | v11.3.5 | 63.49 | 46.4 | 0.00 | 21.03 | 21.15 | 21.08 | 0.0 | 0.0 | 50.3 | 96 | 11.22 | -0.35 |
| i1 | field | 1 | -10 | moderate | 2 | v11.2.0 | 58.89 | 42.0 | 1.59 | 19.98 | 21.46 | 20.84 | 0.0 | 0.0 | 52.8 | 31 | 7.27 | -0.19 |
| i1 | field | 1 | -10 | typical | 1 | FINAL | 43.96 | 43.0 | 0.00 | 20.5 | 21.1 | 20.79 | 0.0 | 0.0 | 50.7 | 29 | 5.6 | -2.62 |
| i1 | field | 1 | -10 | typical | 1 | v11.3.5 | 69.69 | 46.6 | 0.00 | 21.03 | 21.16 | 21.09 | 0.0 | 0.0 | 50.3 | 96 | 11.2 | -0.5 |
| i1 | field | 1 | -10 | typical | 1 | v11.2.0 | 64.98 | 42.9 | 0.56 | 20.17 | 21.38 | 20.87 | 0.0 | 0.0 | 50.5 | 33 | 7.09 | 7.74 |
| i1 | field | 1 | -10 | typical | 2 | FINAL | 44.88 | 43.3 | 0.00 | 20.5 | 21.06 | 20.8 | 0.0 | 0.0 | 50.8 | 30 | 5.33 | -0.22 |
| i1 | field | 1 | -10 | typical | 2 | v11.3.5 | 69.68 | 46.6 | 0.00 | 21.03 | 21.15 | 21.09 | 0.0 | 0.0 | 50.4 | 96 | 10.59 | -0.34 |
| i1 | field | 1 | -10 | typical | 2 | v11.2.0 | 67.71 | 42.8 | 0.79 | 20.39 | 21.45 | 21.01 | 0.0 | 0.0 | 49.9 | 27 | 6.83 | 5.67 |
| i1 | field | 1 | 7 | moderate | 1 | FINAL | 15.74 | 12.3 | 0.04 | 20.42 | 20.96 | 20.66 | 0.0 | 0.0 | 50.5 | 45 | 4.38 | 1.62 |
| i1 | field | 1 | 7 | moderate | 1 | v11.3.5 | 20.55 | 14.1 | 0.00 | 20.81 | 21.59 | 21.25 | 0.0 | 0.0 | 50.6 | 64 | 14.48 | -2.11 |
| i1 | field | 1 | 7 | moderate | 1 | v11.2.0 | 20.95 | 14.4 | 0.04 | 20.67 | 21.55 | 21.25 | 0.0 | 0.0 | 49.9 | 52 | 5.92 | -2.08 |
| i1 | field | 1 | 7 | moderate | 2 | FINAL | 15.73 | 12.2 | 0.06 | 20.4 | 20.96 | 20.65 | 0.0 | 0.0 | 49.9 | 43 | 4.87 | 0.33 |
| i1 | field | 1 | 7 | moderate | 2 | v11.3.5 | 20.24 | 14.1 | 0.00 | 20.92 | 21.56 | 21.26 | 0.0 | 0.0 | 50.3 | 67 | 14.59 | -3.6 |
| i1 | field | 1 | 7 | moderate | 2 | v11.2.0 | 21.36 | 14.2 | 0.02 | 20.7 | 21.56 | 21.23 | 0.0 | 0.0 | 50.0 | 48 | 5.43 | -1.61 |
| i1 | field | 1 | 7 | typical | 1 | FINAL | 15.96 | 12.4 | 0.04 | 20.48 | 20.98 | 20.72 | 0.0 | 0.0 | 50.6 | 44 | 3.71 | -0.08 |
| i1 | field | 1 | 7 | typical | 1 | v11.3.5 | 21.98 | 14.5 | 0.00 | 21.01 | 21.52 | 21.29 | 0.0 | 0.0 | 50.1 | 65 | 17.4 | -1.03 |
| i1 | field | 1 | 7 | typical | 1 | v11.2.0 | 22.66 | 14.5 | 0.04 | 20.79 | 21.57 | 21.26 | 0.0 | 0.0 | 49.9 | 49 | 4.76 | -0.24 |
| i1 | field | 1 | 7 | typical | 2 | FINAL | 15.53 | 12.3 | 0.02 | 20.39 | 20.94 | 20.67 | 0.0 | 0.0 | 50.4 | 41 | 4.11 | -0.7 |
| i1 | field | 1 | 7 | typical | 2 | v11.3.5 | 21.93 | 14.8 | 0.00 | 21.07 | 21.5 | 21.31 | 0.0 | 0.0 | 50.0 | 59 | 16.08 | -1.59 |
| i1 | field | 1 | 7 | typical | 2 | v11.2.0 | 23.12 | 14.3 | 0.13 | 20.86 | 21.54 | 21.29 | 0.0 | 0.0 | 49.6 | 52 | 4.73 | -1.53 |
| i2 | field | 2 | -10 | moderate | 1 | FINAL | 49.44 | 40.7 | 0.00 | 20.3 | 20.84 | 20.55 | 0.0 | 0.0 | 50.8 | 47 | 5.14 | -3.23 |
| i2 | field | 2 | -10 | moderate | 1 | v11.3.5 | 64.01 | 47.5 | 0.00 | 21.02 | 21.18 | 21.1 | 0.0 | 0.0 | 54.6 | 69 | 12.18 | -0.55 |
| i2 | field | 2 | -10 | moderate | 1 | v11.2.0 | 59.40 | 43.6 | 0.19 | 20.97 | 22.25 | 21.44 | 0.0 | 0.0 | 55.3 | 22 | 5.77 | -10.56 |
| i2 | field | 2 | -10 | moderate | 2 | FINAL | 49.64 | 41.2 | 0.00 | 20.3 | 20.82 | 20.57 | 0.0 | 0.0 | 50.6 | 45 | 5.01 | 0.47 |
| i2 | field | 2 | -10 | moderate | 2 | v11.3.5 | 64.16 | 48.2 | 0.00 | 21.01 | 21.19 | 21.1 | 0.0 | 0.0 | 55.6 | 56 | 12.77 | 2.73 |
| i2 | field | 2 | -10 | moderate | 2 | v11.2.0 | 59.07 | 43.4 | 0.09 | 20.94 | 22.3 | 21.42 | 0.0 | 0.0 | 55.4 | 22 | 6.47 | -10.79 |
| i2 | field | 2 | -10 | typical | 1 | FINAL | 42.99 | 41.7 | 0.00 | 20.35 | 20.87 | 20.61 | 0.0 | 0.0 | 50.7 | 30 | 4.1 | 1.35 |
| i2 | field | 2 | -10 | typical | 1 | v11.3.5 | 68.52 | 47.7 | 0.00 | 21.01 | 21.18 | 21.1 | 0.0 | 0.0 | 55.1 | 64 | 10.36 | -0.54 |
| i2 | field | 2 | -10 | typical | 1 | v11.2.0 | 64.01 | 44.3 | 0.27 | 20.91 | 22.04 | 21.38 | 0.0 | 0.0 | 55.2 | 27 | 5.56 | 0.96 |
| i2 | field | 2 | -10 | typical | 2 | FINAL | 42.81 | 42.0 | 0.00 | 20.32 | 20.88 | 20.6 | 0.0 | 0.0 | 50.8 | 34 | 5.03 | 2.01 |
| i2 | field | 2 | -10 | typical | 2 | v11.3.5 | 69.47 | 47.7 | 0.00 | 21.01 | 21.18 | 21.1 | 0.0 | 0.0 | 55.6 | 57 | 11.41 | -0.61 |
| i2 | field | 2 | -10 | typical | 2 | v11.2.0 | 62.56 | 44.3 | 0.03 | 21.0 | 22.15 | 21.57 | 0.0 | 0.0 | 55.3 | 20 | 6.02 | -0.54 |
| i2 | field | 2 | 7 | moderate | 1 | FINAL | 15.21 | 12.0 | 0.02 | 20.31 | 20.96 | 20.57 | 0.0 | 0.0 | 49.9 | 43 | 5.98 | 1.72 |
| i2 | field | 2 | 7 | moderate | 1 | v11.3.5 | 21.54 | 16.8 | 0.00 | 21.18 | 21.45 | 21.34 | 0.0 | 0.0 | 56.8 | 46 | 17.16 | 2.35 |
| i2 | field | 2 | 7 | moderate | 1 | v11.2.0 | 21.61 | 17.0 | 0.00 | 21.19 | 21.45 | 21.34 | 0.0 | 0.0 | 54.6 | 44 | 4.75 | 2.78 |
| i2 | field | 2 | 7 | moderate | 2 | FINAL | 15.39 | 12.0 | 0.01 | 20.26 | 20.96 | 20.57 | 0.0 | 0.0 | 50.6 | 42 | 6.98 | 1.33 |
| i2 | field | 2 | 7 | moderate | 2 | v11.3.5 | 21.15 | 16.3 | 0.00 | 21.18 | 21.45 | 21.34 | 0.0 | 0.0 | 55.3 | 50 | 14.01 | 2.34 |
| i2 | field | 2 | 7 | moderate | 2 | v11.2.0 | 21.22 | 16.4 | 0.00 | 21.22 | 21.45 | 21.35 | 0.0 | 0.0 | 53.9 | 52 | 4.56 | 0.67 |
| i2 | field | 2 | 7 | typical | 1 | FINAL | 14.94 | 12.1 | 0.02 | 20.45 | 20.92 | 20.63 | 0.0 | 0.0 | 50.3 | 49 | 4.23 | 0.52 |
| i2 | field | 2 | 7 | typical | 1 | v11.3.5 | 21.15 | 16.4 | 0.00 | 21.16 | 21.46 | 21.34 | 0.0 | 0.0 | 55.5 | 55 | 15.55 | 1.87 |
| i2 | field | 2 | 7 | typical | 1 | v11.2.0 | 23.64 | 16.7 | 0.00 | 21.21 | 21.48 | 21.36 | 0.0 | 0.0 | 57.0 | 46 | 3.66 | 3.01 |
| i2 | field | 2 | 7 | typical | 2 | FINAL | 15.18 | 12.1 | 0.05 | 20.43 | 20.92 | 20.62 | 0.0 | 0.0 | 50.3 | 44 | 4.37 | 0.01 |
| i2 | field | 2 | 7 | typical | 2 | v11.3.5 | 22.41 | 16.4 | 0.00 | 21.17 | 21.45 | 21.34 | 0.0 | 0.0 | 55.3 | 52 | 16.59 | 2.54 |
| i2 | field | 2 | 7 | typical | 2 | v11.2.0 | 24.07 | 16.2 | 0.00 | 21.27 | 21.48 | 21.38 | 0.0 | 0.0 | 56.9 | 50 | 3.58 | 2.19 |
| kind | field-tank | 1 | -10 | typical | 1 | FINAL | 44.44 | 43.4 | 0.02 | 20.52 | 21.04 | 20.79 | 0.0 | 0.0 | 50.8 | 28 | 4.57 | 0.22 |
| kind | field-tank | 1 | -10 | typical | 1 | v11.3.5 | 69.08 | 46.6 | 0.00 | 21.02 | 21.16 | 21.09 | 0.0 | 0.0 | 50.4 | 96 | 13.65 | 0.06 |
| kind | field-tank | 1 | -10 | typical | 2 | FINAL | 44.44 | 43.3 | 0.01 | 20.52 | 21.04 | 20.78 | 0.0 | 0.0 | 50.8 | 30 | 4.47 | -0.03 |
| kind | field-tank | 1 | -10 | typical | 2 | v11.3.5 | 69.26 | 46.6 | 0.00 | 21.01 | 21.16 | 21.08 | 0.0 | 0.0 | 50.4 | 96 | 11.49 | 0.3 |
| kind | field-tank | 1 | 7 | typical | 1 | FINAL | 15.96 | 12.3 | 0.02 | 20.27 | 20.99 | 20.67 | 0.0 | 0.0 | 50.2 | 46 | 3.66 | -0.87 |
| kind | field-tank | 1 | 7 | typical | 1 | v11.3.5 | 22.67 | 13.9 | 0.00 | 20.93 | 21.55 | 21.25 | 0.0 | 0.0 | 50.4 | 71 | 14.74 | -3.05 |
| kind | field-tank | 1 | 7 | typical | 2 | FINAL | 15.50 | 12.0 | 0.03 | 20.33 | 21.03 | 20.62 | 0.0 | 0.0 | 49.9 | 39 | 3.22 | -2.8 |
| kind | field-tank | 1 | 7 | typical | 2 | v11.3.5 | 22.33 | 14.3 | 0.00 | 20.97 | 21.53 | 21.27 | 0.0 | 0.0 | 50.7 | 68 | 15.99 | -1.06 |
| kind | field-uniform | 1 | -10 | typical | 1 | FINAL | 56.23 | 46.6 | 0.07 | 20.86 | 21.19 | 21.06 | 0.0 | 0.0 | 56.0 | 36 | 4.94 | -1.04 |
| kind | field-uniform | 1 | -10 | typical | 1 | v11.3.5 | 70.24 | 47.9 | 0.00 | 21.02 | 21.19 | 21.1 | 0.0 | 0.0 | 51.0 | 86 | 10.32 | 0.04 |
| kind | field-uniform | 1 | -10 | typical | 2 | FINAL | 55.76 | 46.6 | 0.05 | 20.86 | 21.19 | 21.06 | 0.0 | 0.0 | 56.1 | 32 | 5.13 | -0.83 |
| kind | field-uniform | 1 | -10 | typical | 2 | v11.3.5 | 70.17 | 47.9 | 0.00 | 21.02 | 21.19 | 21.1 | 0.0 | 0.0 | 51.0 | 87 | 10.62 | 0.05 |
| kind | field-uniform | 1 | 7 | typical | 1 | FINAL | 19.01 | 17.0 | 0.00 | 21.16 | 21.47 | 21.34 | 0.0 | 0.0 | 54.1 | 35 | 3.65 | -1.02 |
| kind | field-uniform | 1 | 7 | typical | 1 | v11.3.5 | 21.72 | 16.0 | 0.00 | 21.19 | 21.45 | 21.35 | 0.0 | 0.0 | 50.4 | 60 | 14.61 | 1.27 |
| kind | field-uniform | 1 | 7 | typical | 2 | FINAL | 19.01 | 17.0 | 0.00 | 21.16 | 21.47 | 21.34 | 0.0 | 0.0 | 54.1 | 33 | 3.04 | -0.96 |
| kind | field-uniform | 1 | 7 | typical | 2 | v11.3.5 | 21.47 | 16.0 | 0.00 | 21.19 | 21.44 | 21.35 | 0.0 | 0.0 | 50.2 | 67 | 17.12 | 1.89 |
| null | field | 1 | -10 | typical | 1 | FINAL again | 43.96 | 43.0 | 0.00 | 20.5 | 21.1 | 20.79 | 0.0 | 0.0 | 50.7 | 29 | 4.68 | -2.62 |
| null | field | 1 | 7 | typical | 1 | FINAL again | 15.96 | 12.4 | 0.04 | 20.48 | 20.98 | 20.72 | 0.0 | 0.0 | 50.6 | 44 | 3.2 | -0.08 |
| sep | no-combi | 1 | -10 | typical | 1 | FINAL | 40.72 | 41.1 | 6.87 | 20.34 | 20.86 | 20.59 | 0.0 | 0.0 | 42.4 | 29 | 4.61 | -0.21 |
| sep | no-combi | 1 | -10 | typical | 1 | v11.3.5 | 41.25 | 41.0 | 7.83 | 20.35 | 20.82 | 20.58 | 0.0 | 0.0 | 42.0 | 39 | 4.04 | -0.25 |
| sep | no-combi | 1 | 7 | typical | 1 | FINAL | 11.87 | 11.4 | 6.58 | 20.21 | 20.85 | 20.48 | 0.0 | 0.0 | 38.6 | 34 | 3.77 | 1.29 |
| sep | no-combi | 1 | 7 | typical | 1 | v11.3.5 | 12.06 | 11.4 | 6.58 | 20.16 | 20.85 | 20.46 | 0.0 | 0.0 | 38.5 | 41 | 2.94 | 1.08 |
| two | field | 1 | 2 | typical | 1 | FINAL | 21.24 | 19.0 | 0.00 | 20.45 | 20.8 | 20.65 | 0.0 | 0.0 | 48.5 | 47 | 4.99 | 0.37 |
| two | field | 1 | 2 | typical | 1 | v11.3.5 | 32.51 | 21.8 | 0.00 | 20.97 | 21.44 | 21.23 | 0.0 | 0.0 | 50.0 | 68 | 16.7 | -3.0 |
| two | field | 1 | 2 | typical | 2 | FINAL | 21.44 | 19.2 | 0.00 | 20.35 | 20.87 | 20.62 | 0.0 | 0.0 | 50.7 | 36 | 5.5 | 1.36 |
| two | field | 1 | 2 | typical | 2 | v11.3.5 | 31.17 | 21.7 | 0.00 | 21.02 | 21.42 | 21.23 | 0.0 | 0.0 | 50.5 | 59 | 26.6 | -3.98 |
| two | field-tank | 1 | 2 | typical | 1 | FINAL | 21.93 | 18.9 | 0.10 | 20.41 | 20.82 | 20.63 | 0.0 | 0.0 | 49.7 | 40 | 4.72 | -0.25 |
| two | field-tank | 1 | 2 | typical | 1 | v11.3.5 | 31.81 | 21.7 | 0.00 | 20.91 | 21.45 | 21.21 | 0.0 | 0.0 | 50.8 | 69 | 22.59 | -0.42 |
| two | field-tank | 1 | 2 | typical | 2 | FINAL | 21.34 | 18.8 | 0.11 | 20.3 | 20.82 | 20.6 | 0.0 | 0.0 | 50.9 | 33 | 6.59 | -1.55 |
| two | field-tank | 1 | 2 | typical | 2 | v11.3.5 | 32.57 | 22.0 | 0.00 | 20.97 | 21.44 | 21.23 | 0.0 | 0.0 | 50.2 | 71 | 28.19 | -0.1 |
| two | field-uniform | 1 | 2 | typical | 1 | FINAL | 31.65 | 24.5 | 0.00 | 21.06 | 21.41 | 21.26 | 0.0 | 0.0 | 51.8 | 46 | 4.56 | 0.32 |
| two | field-uniform | 1 | 2 | typical | 1 | v11.3.5 | 32.45 | 23.3 | 0.00 | 21.12 | 21.39 | 21.28 | 0.0 | 0.0 | 50.2 | 63 | 22.01 | 1.19 |
| two | field-uniform | 1 | 2 | typical | 2 | FINAL | 31.65 | 24.5 | 0.00 | 21.06 | 21.41 | 21.26 | 0.0 | 0.0 | 51.8 | 46 | 4.55 | 0.32 |
| two | field-uniform | 1 | 2 | typical | 2 | v11.3.5 | 32.44 | 23.5 | 0.01 | 21.14 | 21.38 | 21.28 | 0.0 | 0.0 | 50.3 | 67 | 22.72 | 1.69 |
