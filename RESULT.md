# More compressor starts after v12.0.0: what changed, and is it real

Ended on order with the runs that were finished; what is missing is listed last.

**Answer.** The third more starts (359 against 268 in eight days) belongs to one seed of one house. It is not a general rise. One commit does it, a5429adadb1 (#5079, in pull request 5792). That commit also has a real fault, steady over three seeds: the pump breaks off a hot-water charge for a few minutes of heating. Pull request 5814 repairs that fault and is merged.

## Eight-day house, -2.5 °C

Compressor starts, with the minutes of heating inside hot-water steps in brackets.

| seed | v12.0.0 | with a5429adadb1 | with the repair |
|---|---|---|---|
| 3 | 268 (39) | 359 (72) | 271 (38) |
| 5 | 472 (35) | 434 (89) | 431 (33) |
| 7 | 383 (46) | 388 (102) | 426 (42) |
| sum | 1123 (120) | 1181 (263) | 1128 (113) |

Seed 3 under v12.0.0 and the parent of a5429adadb1 gives the same 268 starts; the 39 minutes are the parent's. Energy, kWh: seed 3 106.3 / 105.8 / 106.4, seed 5 135.9 / 137.2 / 137.2, seed 7 134.5 / 134.5 / 134.6.

- Starts: no steady direction. With the repair, seed 7 has 43 more than v12.0.0 and seed 5 has 41 fewer. That the repair lowers the number of starts is not shown.
- Heating inside hot-water steps: about doubled by the commit in every seed, and back to v12.0.0's level with the repair in every seed.
- The house is not an ordinary one: its pump has no hysteresis and its water no heat capacity, so it starts in one-minute pulses.

## Bisect, seed 3

v12.0.0 268, every step before the commit 268, a5429adadb1~1 268, a5429adadb1 359, the later heads 359.

**Cause.** The commit judges every planned run by its whole length, so that hot water planned late still starts. It did so for heating too. A re-plan during a charge that put heating first in the quarter was then followed with 5 minutes of heating left, held for the shortest run of 10 minutes, and the charge began again. The rule for hot water is intended; the effect on heating is a side effect. The shortest runs themselves were kept.

## Ordinary houses, 3 days, compressor starts

"5814" is 4364db068bbd, the head reviewed for pull request 5814. "before 5814" is the release base with the fault.

| house | weather | v12.0.0 | before 5814 | 5814 |
|---|---|---|---|---|
| radiators, flow set-point | cold | 91 | 92 | 86 |
| radiators, flow set-point | mild | 26 | 28 | 28 |
| the same, hysteresis read | cold | 91 | 92 | 90 |
| the same, hysteresis read | mild | 26 | 26 | 26 |
| slab, on/off pump, no hot water | cold | 6 | 6 | 6 |
| slab, on/off pump, no hot water | mild | 4 | 4 | 4 |
| mixing valve, heating curve | cold | 6 | 6 | 6 |
| mixing valve, heating curve | mild | 37 | 34 | 34 |
| radiators, on/off pump | cold | 12 | not run | 12 |
| radiators, on/off pump | mild | 46 | not run | 46 |
| radiators, frequency pump | cold | 97 | not run | 97 |
| slab, flow set-point, hysteresis read | cold | 39 | 49 | 49 |
| slab, flow set-point, hysteresis read | mild | not finished | not run | 18 |

Energy stays within 2 % of v12.0.0 and cost within 2.2 % in every row that has both; the coldest room is at most 0.3 K lower (the slab house in the cold), the lowest tank never more than 0.1 K lower.

The slab house, the one row that stood out, on two more seeds and on main as it will be released (8cc5845e0bf2), cold:

| seed | v12.0.0 | before 5814 | 8cc5845e0bf2 |
|---|---|---|---|
| 3 | 39 | 49 | 50 |
| 4 | 26 | 28 | 24 |
| 5 | 32 | 36 | 32 |
| sum | 97 | 113 | 106 |

Above v12.0.0 in one seed of three. No steady rise.

## Lowest tank in hard frost

14 houses at -16 to -22 °C, with the repair against v12.0.0: the same within 0.3 K in 8, higher in 4, lower in 2. Both lower ones have two zones (5.2 and 2.8 K). Minutes under 30 °C in all 14: 185 in v12.0.0, 124 before the repair, 102 with it. Read as scatter.

## Not answered

- Whether two-zone houses have a small loss in the tank: both lower houses are of that kind, and seven such houses with one run each cannot tell.
- The mixing-valve house with a frequency pump and no hot water, cold and mild: no run ended.
- The frequency-pump radiator house in mild weather: not run. The slab house in mild weather: only 5814 ended.
- A small rise or fall in starts, below about a tenth: three seeds scatter more than that.
- Whether any of this was seen in a real home: everything here is simulated.
