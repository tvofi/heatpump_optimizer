Part 2 of R12-ONE-ENGINE (design 819eae91eb, review 5de7b8d89d): zone groups step exactly for heat and weather held over the step. One- and two-zone plans do not move; plans of stored groups do.

Between two valve decisions the air and the slabs are linear with constant input, so the step has a closed form. `phi` and `gain`, built by one symmetric eigenvalue solve per horizon step, replace `s_inv`, `alpha`, `beta` and `k_slab_eff`. Four groups without a valve are now within 1e-9 K of 10 s steps over a day; the old step was 0.03 K off.

It stands on part 1 (1ddb1da33f, review: merge) and R12-SIMPLIFY-P08, and cannot merge before them.

**Two choices beyond the design's spike.** The matrix has a row per air and per slab that exists, not two per group (review note 2). The matrices are kept per weather: a solve of 32 groups asked for 382 and needed 2. Without that, 32 groups solve in 1.5 times the old time; with it 1.2 to 1.35.

**Rules and constants added.** No rule, gate or threshold. Two bounds and one size:

- 0 under `phi` and `gain`: an entry below it is rounding. Without it the check of 32 rooms in a row finds negative coefficients.
- The smallest float under a decay: a group with no loss and no neighbour has rate 0, where the formula is 0/0. Without it that house stops the solve.
- Four kept answers: a solve uses two. Without them the matrices are built at every simulation.

**Name left as it is.** `step_implicit_nzone` keeps its name, because part 4 makes it `simulate_step`.

**Merge condition for the orchestrator.** The design review says part 2 waits for R12-ONE-ENGINE-CPU if 32 groups pass 30 s. Behind a valve they do on this box, and they already did with the old step (table below).

## Combination matrix

One number per house: the product's own objective of the plan (bill, comfort at the product's weights, starts, end heat), played in a plant of 30 s steps that moves by the OLD step. Five solves per arm at prices moved by a millionth are the null. The houses are the 25 installs of `tests/plant_cells.py` that between them meet every option level of its population, each given 1 to 4 zone groups and a settled start of five days.

19 equal, 6 better, 0 worse. Summed: 6974.4 to 6960.0; the bill 1432.3 to 1429.0; cold 0.615 to 0.625 K.h.

| House | Groups | Valve | Old | New less old | Spread old / new | Plan off by, K, old / new | |
|---|---|---|---|---|---|---|---|
| d12-installs F | 4 | manual | 86.766 | -11.5052 | 19.0260 / 11.3694 | 0.141 / 0.141 | equal |
| two tank + every part at 3000 L | 1 | manual | 93.898 | -0.0006 | 0.0013 / 0.0020 | 0.083 / 0.088 | equal |
| no_valve/zones=True/wood=True/dhw=combi custom/buffer=probe only/valve=True | 2 | manual | 63.926 | -0.0030 | 0.0552 / 0.0367 | 0.001 / 0.001 | equal |
| valve_upper_direct_slab/zones=True/wood=False/dhw=combi tank_in_tank/buffer=small/valve=True | 3 | manual | 91.501 | +0.0195 | 0.0630 / 0.0393 | 0.015 / 0.014 | equal |
| minimal + tanks 120/120/60 L | 4 | none | 77.549 | -0.2126 | 0.0387 / 0.0377 | 0.022 / 0.001 | better |
| minimal + tanks 750/750/300 L | 1 | none | 84.647 | -0.0176 | 0.2870 / 0.2593 | 0.001 / 0.000 | equal |
| two tank + joined tanks, supply probe | 2 | manual | 111.246 | +0.0077 | 0.3852 / 0.3515 | 0.009 / 0.007 | equal |
| single_tank_valve/zones=True/wood=True/dhw=combi external_station/buffer=large/valve=True | 3 | manual | 225.997 | -1.2534 | 1.8687 / 0.7080 | 0.138 / 0.138 | equal |
| minimal + tanks separate, inlet buffer_bottom | 4 | none | 142.046 | -0.9197 | 0.0622 / 0.0689 | 0.016 / 0.001 | better |
| minimal + emitters radiators/radiators | 1 | none | 102.536 | +0.2194 | 0.2457 / 0.3837 | 0.026 / 0.001 | equal |
| minimal + pump outlet 55 C | 2 | manual | 35.296 | -0.0242 | 0.0741 / 0.0477 | 0.044 / 0.041 | equal |
| minimal + emitters floor/floor | 3 | none | 85.377 | +0.0102 | 0.0056 / 0.0154 | 0.006 / 0.000 | equal |
| minimal + room heat | 4 | none | 1545.468 | -0.0008 | 0.0467 / 0.0785 | 0.004 / 0.000 | equal |
| d12-installs E + set-point | 1 | none | 66.856 | -0.0118 | 0.0084 / 0.0108 | 0.001 / 0.000 | better |
| two_tank_4way/zones=False/wood=True/dhw=combi internal_coil/buffer=probe only/valve=True | 2 | manual | 251.312 | -0.0008 | 0.3186 / 0.2798 | 0.004 / 0.004 | equal |
| d12-installs E + heat-curve entity | 3 | none | 3073.542 | -0.0626 | 0.0566 / 0.0617 | 0.029 / 0.001 | better |
| two tank + cop sensor | 4 | manual | 57.327 | -0.0058 | 0.0316 / 0.0693 | 0.009 / 0.011 | equal |
| two tank + valve smart_read | 1 | smart_read | 86.007 | -0.0006 | 0.0467 / 0.0417 | 0.079 / 0.082 | equal |
| two tank + meter sees dhw | 2 | manual | 99.858 | -0.0912 | 0.1109 / 0.1925 | 0.022 / 0.014 | equal |
| minimal + masonry heater, lower zone | 3 | none | 147.411 | -0.6094 | 0.2237 / 0.0103 | 0.005 / 0.000 | better |
| two tank + wood coil, 100 L wood tank | 4 | manual | 136.835 | +0.0230 | 0.1209 / 0.1529 | 0.036 / 0.035 | equal |
| d12-installs E + frequency entity | 1 | none | 69.090 | +0.0099 | 0.0505 / 0.0766 | 0.001 / 0.000 | equal |
| two tank + rooms | 2 | manual | 110.065 | +0.2913 | 0.5842 / 0.6099 | 0.024 / 0.023 | equal |
| two tank + valve smart_write | 3 | smart_write | 89.884 | -0.1451 | 0.2988 / 0.1734 | 0.032 / 0.032 | equal |
| minimal + dhw jacket | 4 | none | 39.998 | -0.1682 | 0.1501 / 0.0596 | 0.008 / 0.000 | better |

A followed day of four groups, planned anew from the plant's state, three solves per arm (11 for the unvalved lossy one):

| Day | Old | New less old | Spread old / new | |
|---|---|---|---|---|
| valve, followed, planned every 30 min, losing 0.9 times the plan | 92.098 | +0.2959 | 0.1179 / 0.1002 | worse |
| no valve, followed, planned every 30 min | 86.961 | -0.0863 | 0.2276 / 0.0451 | equal |
| no valve, followed, planned every 120 min | 87.081 | -0.2540 | 0.3216 / 0.0117 | equal |
| valve, followed, planned every 30 min | 104.066 | +0.0297 | 0.0444 / 0.0580 | equal |
| valve, followed, planned every 120 min | 104.010 | +0.0182 | 0.0663 / 0.0383 | equal |
| direct slab, followed, planned every 30 min | 104.096 | -0.2103 | 0.7133 / 0.1344 | equal |
| direct slab, followed, planned every 120 min | 103.769 | -0.0317 | 0.4061 / 0.2102 | equal |
| valve, followed, planned every 30 min, losing 1.05 times the plan | 123.785 | +1.0679 | 0.8428 / 0.3921 | worse |
| no valve, followed, planned every 30 min, losing 1.1 times the plan | 130.322 | +0.7991 | 1.2652 / 1.2137 | equal |
| valve, followed, planned every 30 min, losing 1.1 times the plan | 161.610 | +3.6623 | 0.7337 / 1.3927 | worse |
| valve (house 11), followed, planned every 30 min, losing 1.1 times the plan | 498.459 | +19.1220 | 0.0000 / 0.0000 | one draw |
| valve (house 12), followed, planned every 30 min, losing 1.1 times the plan | 400.786 | +0.7668 | 0.0000 / 0.0000 | one draw |
| valve (house 13), followed, planned every 30 min, losing 1.1 times the plan | 430.064 | +4.0601 | 0.0000 / 0.0000 | one draw |
| valve (house 14), followed, planned every 30 min, losing 1.1 times the plan | 131.929 | +2.8566 | 0.0000 / 0.0000 | one draw |
| valve (house 15), followed, planned every 30 min, losing 1.1 times the plan | 1749.475 | +1.1437 | 0.0000 / 0.0000 | one draw |
| valve (house 16), followed, planned every 30 min, losing 1.1 times the plan | 119.159 | -0.0721 | 0.0000 / 0.0000 | one draw |
| valve (house 17), followed, planned every 30 min, losing 1.1 times the plan | 111.779 | -4.0771 | 0.0000 / 0.0000 | one draw |
| valve (house 18), followed, planned every 30 min, losing 1.1 times the plan | 109.788 | +2.1503 | 0.0000 / 0.0000 | one draw |

**A plant that loses more than planned: worse.** This is the open question, and R12-SIMPLIFY-P08 was blocked on the like. At 1.1 times the planned loss the valved house is 3.7 worse of 161.6, past both spreads, 1.1 worse at 1.05 and 0.3 worse at 0.9. Of eight other valved houses six are worse, one equal within 0.1 and one better. The unvalved house leans 0.8 worse over 11 draws, inside the spread. When the plant loses what is planned, no day is worse.

What is known of the cause. In a lossy plant every room stands on its floor, where the penalty is steep: a few thousandths of a kelvin move the number by 1 %. The new plans leave the rooms about 4 mK cooler. `refine` plans one day with the old step cut finer, whose error shrinks to none:

| Loss 1.05, one plan, 4 draws | old | old, cut in 2 | old, cut in 4 | new, cut in 4 | new |
|---|---|---|---|---|---|
| House 4, valve | 283.4 | 286.0 | 287.1 | 287.7 | 287.9 |
| House 11, valve | 484.1 | 484.3 | 489.3 | 489.2 | 496.5 (spread 14.5) |
| House 4, no valve | 257.7 | 256.9 | 256.7 | 254.4 | 262.5 (spread 15.2) |

In house 4 behind a valve the old step loses most of its lead as it gets more exact, so that lead is its error. In house 11 that explains under half, and without a valve nothing; both of those gaps lie inside the new step's spread. The rest may be the draw through the valve, which stays explicit by the design. That is not shown.

Solve time, CPU seconds, on a loaded box, best of two:

| Groups | No valve, old / new | Valve, old / new |
|---|---|---|
| 4 | 5.9 / 6.4 | 9.3 / 10.7 |
| 16 | 19.7 / 24.4 | 21.0 / 25.1 |
| 32 | 19.4 / 26.2 | **36.5 / 45.4** |

| Setup | How | Test |
|---|---|---|
| One zone, two floors, every valve, store, hot water, tariff | null: 57 captures equal to the bit | tests/golden.py |
| Groups: no valve, manual, smart read, smart write, direct slab, wood tank, joined tanks, combi, hot water, room heat, masonry heater, meter, set-point, heat curve, frequency | rows above | tests/features_surface.py, R12-ONE-ENGINE-P2 and R12-NZONE-PHYSICS |
| Cooling | the plan heats only; nothing here reads it | the captures |

Limits: the plant shares the product's equations, so it judges the time step and not the physics. Of the 25 houses one has an active combi store. The options the harness prints as unread are entities and features that do not reach the solver's parameters, and two-floor figures that groups replace.

## Head

97df6db202d8407eccdf1c917e0003940bc45a38

## Mutation proof

`PROOF custom_components/heatpump_optimizer/zone_physics.py:104 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

By `mutant_run.py` every drawn mutant of the added lines turns R12-ONE-ENGINE-P2 of tests/features_surface.py or the step's checks in tests/features_surface.py red, but one: `reshape(-2, ...)` for `reshape(-1, ...)`, which numpy reads alike. By hand, 24 mutants of the terms (each conductance, the masses, both bounds, the copies, the step index): all red.

## Null control

On part 1's step the new checks read 0.17 K between one hour and two halves, and 11.75 against 10.07 degrees for a room alone. The day against 10 s steps fails there too.

## Unpinned sites

Each is pinned by mutation-autofix; killed by hand in R12-ONE-ENGINE-P2 of tests/features_surface.py.

- `custom_components/heatpump_optimizer/zone_physics.py:86 RETURN_DEL`: pinned by mutation-autofix (every check of the section).
- `custom_components/heatpump_optimizer/zone_physics.py:101 CLAMP_DROP`: pinned by mutation-autofix (the group that loses nothing).
- `custom_components/heatpump_optimizer/zone_physics.py:104 CLAMP_DROP`: pinned by mutation-autofix (32 rooms in a row).
- `custom_components/heatpump_optimizer/zone_physics.py:105 CLAMP_DROP`: pinned by mutation-autofix (32 rooms in a row).
- `custom_components/heatpump_optimizer/zone_physics.py:129 RETURN_DEL`: pinned by mutation-autofix (every check of the section).

## Figures

- 57 captures equal on base and head: `python3 tests/env_drift.py --capture . <out>.json --all`
- The rows, followed days and times above: `python3 dev/audit/harnesses/r12_exact_zone_step.py run|follow|refine|time`, then `read`. The rows ran before the matrices were kept, which moves no value.
- Architecture score, base to head: dS 0 NULL over every metric but `hub_solve_writes`, which does not finish on the base: `python3 tools/audit/archscore/score.py --delta`
- Structure budgets: none raised: `python3 tests/structure.py`

## Red checks

- `tests / mutation` and "the unpinned total may only fall" of tests/entities.py: 1006 unpinned sites here, 1001 on part 1, cap 779. The five added are above.
- Three checks of the R11 N-confounded-learner barrier in tests/entities.py: red on the base too, as part 1's review found. With `hub_solve_writes` answering 0, entities.py ends with these four reds of 3357. Without that it runs out of memory, on the base too.
- tests/stress.py: 8 of 136. It names only one- and two-zone scenarios, whose captures are equal to the bit. It was not run on the base here.
- tests/generality_matrix.py: 30 rows red, the same output on base and head.

## Forward-carry

- R12-ONE-ENGINE-CPU: with the matrices kept, two sums per step over the house's nodes are the largest cost of a solve with many groups. Carry: R12-ONE-ENGINE-CPU

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
  Third-party: none
