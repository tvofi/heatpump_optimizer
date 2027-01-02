# A step re-planned to hot water alone waits for the next step: a cure, for R13-HOT-WATER-STEP

Code: `handoff-wip/r13-served-split` at 0fba2bd3c4d87c61bbc8ee3e049c2b5846f2b21b, two commits (failing test, then code) on 9bea1fd6b56. Not in the release. Ended on order with the runs that were finished.

## The fault

`served_leg` stores the split of a step planned for both duties at its first pass. If a re-plan inside the step leaves hot water alone, the stored split is still used. Where it gave all 15 minutes to heating, hot water is refused until the next step. v12.0.0 waits in the same way. Seen in a two-zone house at -20 °C: re-plan at 19:07, charge at 19:15, tank from 40.5 to 34.6 °C in those 8 minutes.

## The cure

The stored split is set aside when the step is now hot water alone. A step that stays both, or is left heating alone, keeps it. One shared reader, `_stored_legs`, replaces three copies of the question whether the stored split belongs to this step; without it `tests/structure.py` refuses the change (one more function over 15 branches).

**The first form failed.** It used the stored split only while the step stayed both, so it was set aside for heating alone too. In 800 random houses 5 then differed, each in a step left heating alone: a hot-water charge was cut in two, 28 compressor starts against 25 in those five. The final form differs in none.

## Checks of the final form

- Red without the code, green with it; three mutants of the condition each turn the leg checks red.
- structure, doc_claims, guard_pins, features, features_plan, features_actuation, features_surface, features_cycle and block_duty pass. Architecture score: dS 0.
- The 36 cases of #5079 (`late_plan_closed_loop.py --shortest 0 10 15 --solve 0.017 0.3 5 --phase 2 5 8 13`) are unchanged.
- 800 random houses: the same commands in all. None reaches the cured path, so this shows only that nothing else moves.
- 1500 random re-plan sequences over two hours, shortest run 10 minutes: 484 served differently, all with a both step re-planned to hot water alone, 0 without. No mode left before its 10 minutes. With the shortest run at 0: no difference.

## Its effect

Lowest tank, 48 h at -20 °C, one run each, with an earlier form of the cure and without pull request 5810:

| house | v12.0.0 | 5814's repair | repair and cure |
|---|---|---|---|
| one zone | 29.9 | 29.9 | 32.5 |
| two zones | 34.5 | 29.4 | 32.1 |

Compressor starts in ordinary houses, 3 days, "without" being 4364db068bbd and "with" the same and the cure:

| house | weather | without | with |
|---|---|---|---|
| radiators, flow set-point | cold | 86 | 87 |
| radiators, flow set-point | mild | 28 | 28 |
| the same, hysteresis read | cold | 90 | 86 |
| the same, hysteresis read | mild | 26 | 26 |
| slab, flow set-point, hysteresis read, seed 3 | cold | 49 | 46 |
| the same, seed 4 | cold | 24 | 24 |
| radiators, frequency pump | cold | 97 | 94 |
| radiators, on/off pump | cold | 12 | 12 |
| radiators, on/off pump | mild | 46 | 46 |
| slab, on/off pump, no hot water | cold | 6 | 6 |
| slab, on/off pump, no hot water | mild | 4 | 4 |
| mixing valve, heating curve | cold | 6 | 6 |
| mixing valve, heating curve | mild | 34 | 34 |

One row has more starts (by 1), three have fewer (by 3 or 4), nine are the same.

Mode commands. In the random sequences, which re-plan far more than a home does, the cure raises the mode changes from 7100 to 7801 (10 %), for 6 % more minutes of hot water. The ordinary houses do not show it: over the seven rows whose pump takes a mode, 353 commands without and 352 with (cold: 60 / 68, 72 / 62, slab 58 / 58 and 48 / 48, frequency 55 / 56; mild: 31 / 31, 29 / 29).

## Not answered

- The tank with the final form: the 12 variations of draw and cold were not run with it.
- The mixing-valve house with a frequency pump and no hot water, and the mild weather of the frequency-pump and slab flow houses: no run with the cure ended.
