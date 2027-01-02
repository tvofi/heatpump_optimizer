A what-if solves the whole day again from nothing, a cap repair runs every start once more, and a degree tile pays for a solve it does not read. This change gives the solver the plan that runs, lets a caller ask for a quick answer that says whether it can be shown, and takes the two wasted solves away. Design: design/r13-quick-solve at 480e21cd34, ADR-R13-007, with the three rulings of its verdict.

- **The plan in hand is an input** (`SolveInputs.plan`, `plan_in_hand.PlanInHand`). `_prev_shipped_plan`, set on the optimizer from outside, is gone. The pipeline and the what-if hand it over as it was made; only the solver cuts it, to its own first step. Its end holds what the plan does a day before. A plan that covers no more than half of the horizon is none.
- **A quick solve** (`SolveInputs.quick`) starts from that plan and the one usual start that scores best, at the valve targets that follow from the plan. It gets two fifths of a budget and is never booked as the pace of whole solves.
- **`OptimizationResult.sure`** is False where the rooms' plan stood still, where two descents of one search end within 3 % of the score with plans over 2.5 % apart, where a room stays 0.1 K under the floor asked for, beside a priced second source, and where the solve failed, or a budget or an error took a part of it, asked or not. Of nothing asked (`SolveInputs.asked` False) it is otherwise True.
- **A cap repair** (#5438) starts from the plan that broke the ceiling, cut to it, and the best usual start, in place of every start.
- **A degree tile** (#5503) asks for the thermostat's cost alone on every machine. Its tile no longer stores an empty coldest room, and the help text of the price-tile setting says it costs no solve, in all seven string files.

Nothing asks for a quick solve yet. Its one user is the what-if page (R13-WHAT-IF-PAGE), which has to read `sure`.

Closes #5438
Closes #5503

#5433 and #5435 stay open: they are about the whole solve and belong to R13-SEAM-SPEED by the verdict's second ruling.

## Where this departs from the design

- Two descents count as apart from 2.5 %, not 5 %, and only within one search.
- A quick answer beside a priced second source is never sure. The design wanted the same signs in every house; here four answers up to 0.9 K or 8.9 a day off gave no sign.
- The unit checks are in `tests/guard_pins.py`, which drives the mutants; the checks of a whole quick solve are in `tests/features_plan.py`.

## Head

5adcbc5fd0599f47608dd18b95fe731cc71ae302, on handoff-wip/r13-seam-speed-wip at 9bcb92555c.

## A part lost to an error

A start that cannot be scored, a descent that raises and a commit of runs that breaks are counted in `Work.lost`, where they are dropped (`lockstep.ranked_starts`, `lockstep.scored_outcomes`, `_commit_runs`), and `_sure` reads the count. Two checks in `tests/features_plan.py`, a broken descent and a broken commit of runs, each asked and not: both read False, and both read True on 122b46b233. The reviewer's `parts.py` (7 kinds, 3 asks, 252 hurt runs): 40 wrong sure signs before, 3 now. The 3 replace the whole search function, and with it its count. Every unbroken answer and sure sign is the same as on 122b46b233: 84 of 84 asks over the same 7 kinds, by the digest of the plan.

The shorter help text of `_sure` lowers `class_excess_loc` from 13923 to 13922, recorded.

## Mutation proof

`mutation_table.py --scope changed --max 0` passes. Four hand mutants that passed every check before each fail one now: hot water takes every usual start, the hold schedule is tried, both arms run, only the first search is judged. The two checks of a failed and of a cut solve fail without the fix.

## Null control

Without a plan in hand no plan moves: 50 golden scenarios and 134 houses are the same to the last bit as on the base. With nothing asked a quick solve gives today's plan back within 0.002 in score in 41 of 44 kinds, and 0.01 to 0.46 better in three.

## Figures

Seconds are processor time on a full day of 96 quarters, scaled to a Raspberry Pi 4, good to about 10 % on one machine.

- 78 kinds of house, four asks each: 107 answers called sure, 3 of them off by more than 5 % of the day or 0.3 K, the most 2.45 a day and 0.48 K; 205 wait, 195 of those were right. Command: `python3 dev/audit/harnesses/r13_quick_solve.py --all --jobs 3 --record`
- 29 kinds answer within 9 s, among them all 22 without a small tank; 20 take over 60 s. Command: the same; the figures are in `tests/work_budgets.json`.
- 441 asks in 41 of those kinds, seven to fifteen each, at the limits shipped: 165 sure, none off. Two tanks of 10 l beside them: one sure answer of two 0.43 K off. Command: `python3 dev/audit/harnesses/r13_quick_solve.py "two zones" --asks warmer,cooler,strict,loose`
- The cut, an hour on, whole solve, 26 kinds: 22 the same within 0.02 a day and 0.02 K, one 0.05 cheaper, one 0.19 K warmer, a leaky house that the pump cannot keep warm trades a hot-water shortfall (score 821 lower) for a coldest room of 16.50 for 16.89 C, 0.6 K h more under its floor, one zone with radiators and 200 l 0.15 a day dearer at a score 0.05 higher. Time 662 s against 738 s uncut. Command: `python3 dev/audit/harnesses/r13_quick_solve.py --all --cut`
- #5438, the finder's harness: 105680 to 62045 steps and 83 to 58 s. Rests on unreached_solves.py with cap_repair_35l, at commit 4a745b3462 of the finder's ref, run at both ends; at the head its wrapper loses the argument prices.
- #5503, the finder's harness: the dearest cycle 127 to 49 s, cycles over 60 s from 6 to 0 of 17. Rests on cycle_cost.py with the owner fixture and 16 cycles, at commit 384a5457db, run at both ends.
- Null, #5435's harness: 3051 gradients in 91 descents at both ends. Rests on solve_cpu.py with the group coil, at commit 384a5457db, run at both ends.
- One tank, one zone, 35 l: 2.2 s for six hours, 22.8 s for the day; with two zones 2.4 and 63.1. Command: `python3 tests/stress.py`

Ten houses that need a cap repair: settled cost within 0.013 a day of the old repair.

| kind | asks | quick, s | whole, s | worst score lost | waits | sure but off | nothing asked, score |
|---|---|---|---|---|---|---|---|
| COP map, 10 l | 4 | 89.0 to 128.2 | 155.8 to 399.8 | 0.06 | 2 | - | +0.002 |
| COP map, 35 l | 4 | 30.4 to 78.2 | 67.2 to 133.0 | 0.02 | 2 | - | -0.000 |
| bent emitters, 10 l | 4 | 32.8 to 58.4 | 65.9 to 131.0 | 0.17 | 2 | - | -0.048 |
| bent emitters, 35 l | 4 | 10.1 to 17.9 | 19.8 to 40.9 | 0.02 | 2 | - | -0.007 |
| bent emitters, two tanks, 35 l | 4 | 23.9 to 39.1 | 58.5 to 97.8 | 0.55 | 3 | - | +0.000 |
| combi store, layered, 300 l | 4 | 3.8 to 7.1 | 8.0 to 17.4 | 1.31 | 3 | - | -0.000 |
| combi store, layered, one zone, 300 l | 4 | 1.0 to 3.1 | 1.2 to 8.5 | 0.00 | 2 | - | -0.001 |
| combi store, uniform, 300 l | 4 | 3.7 to 7.6 | 10.4 to 16.4 | 1.31 | 3 | - | -0.000 |
| eight zones, 35 l | 4 | 38.5 to 76.8 | 85.5 to 154.8 | 0.59 | 3 | - | -0.067 |
| four-way valve, two tanks, 100 l | 4 | 20.4 to 57.7 | 31.3 to 96.5 | 0.25 | 2 | - | -0.100 |
| joined tanks, 100 l | 4 | 66.4 to 135.4 | 144.2 to 260.4 | 0.18 | 3 | - | -0.013 |
| joined tanks, 200 l | 4 | 29.1 to 51.5 | 60.7 to 123.2 | 0.10 | 4 | - | +0.000 |
| joined tanks, 35 l | 4 | 150.3 to 197.4 | 301.6 to 549.1 | 0.11 | 4 | - | -0.004 |
| joined tanks, 750 l | 4 | 9.4 to 11.1 | 24.2 to 27.7 | 0.04 | 3 | - | +0.000 |
| one tank, 100 l | 4 | 9.5 to 15.8 | 17.7 to 41.2 | 0.00 | 3 | - | -0.006 |
| one tank, 10 l | 4 | 60.1 to 151.4 | 111.7 to 190.7 | 0.10 | 2 | - | -0.019 |
| one tank, 200 l | 4 | 6.0 to 10.6 | 15.2 to 16.7 | 0.05 | 2 | - | -0.008 |
| one tank, 20 l | 4 | 27.0 to 40.2 | 63.5 to 100.5 | 0.77 | 4 | - | -0.012 |
| one tank, 35 l | 4 | 17.3 to 35.4 | 39.5 to 77.0 | 0.16 | 2 | - | -0.000 |
| one tank, 60 l | 4 | 16.5 to 20.2 | 26.7 to 45.1 | 0.03 | 3 | - | -0.014 |
| one tank, 750 l | 4 | 2.6 to 4.7 | 5.9 to 8.9 | 0.08 | 3 | - | -0.003 |
| one tank, hot water, 10 l | 4 | 46.3 to 83.2 | 135.5 to 190.1 | 0.97 | 3 | - | -0.303 |
| one tank, hot water, 35 l | 4 | 15.1 to 19.9 | 38.8 to 50.0 | 1.24 | 4 | - | -0.000 |
| one tank, one zone, 100 l | 4 | 0.8 to 5.6 | 1.8 to 10.2 | 0.00 | 2 | - | -0.000 |
| one tank, one zone, 10 l | 4 | 20.3 to 41.8 | 35.2 to 129.3 | 0.00 | 2 | - | -0.000 |
| one tank, one zone, 35 l | 4 | 2.1 to 10.2 | 5.4 to 25.6 | 0.00 | 2 | - | +0.000 |
| one zone, a day and a half | 4 | 2.0 to 3.0 | 5.0 to 8.3 | 1.18 | 3 | - | -0.000 |
| one zone, floor | 4 | 0.3 to 1.2 | 0.6 to 2.2 | 0.03 | 2 | - | +0.000 |
| one zone, floor, tank 300 l | 4 | 0.7 to 1.4 | 1.2 to 2.4 | 0.00 | 2 | - | +0.000 |
| one zone, leaky | 4 | 1.1 to 2.7 | 4.1 to 4.9 | 0.20 | 3 | - | +0.000 |
| one zone, no hot water, prices under zero | 4 | 0.4 to 1.0 | 1.0 to 3.2 | 0.01 | 2 | - | -0.000 |
| one zone, no hot water, spring | 4 | 0.1 to 1.3 | 0.2 to 2.5 | 0.26 | 2 | - | +0.000 |
| one zone, radiators | 4 | 0.8 to 1.4 | 2.3 to 3.1 | 1.47 | 3 | - | -0.000 |
| one zone, radiators, no hot water | 4 | 0.9 to 1.1 | 1.8 to 2.8 | 0.47 | 2 | - | -0.011 |
| one zone, radiators, tank 200 l | 4 | 3.4 to 5.7 | 8.8 to 11.8 | 0.40 | 3 | - | -0.000 |
| one zone, small pump | 4 | 0.5 to 1.5 | 0.7 to 3.0 | 0.05 | 2 | - | +0.000 |
| one zone, tank 120 l, valve set by the plan | 4 | 0.6 to 2.8 | 3.5 to 14.8 | 0.04 | 2 | - | -0.000 |
| one zone, tank 250 l, stops | 4 | 2.9 to 7.7 | 5.0 to 21.3 | 0.00 | 3 | - | -0.000 |
| one zone, tank 400 l, peak tariff | 4 | 2.2 to 2.9 | 6.6 to 19.6 | 0.91 | 4 | - | +0.000 |
| pump on or off only, 35 l | 4 | 26.2 to 43.4 | 48.3 to 78.8 | 2.28 | 2 | much cooler | +0.077 |
| pump on or off only, hot water, 35 l | 4 | 43.4 to 55.4 | 60.1 to 79.1 | 2.06 | 3 | - | -0.000 |
| pump on or off only, two tanks, 100 l | 4 | 24.6 to 68.0 | 36.4 to 92.4 | 0.10 | 1 | - | -0.264 |
| pump on or off only, two tanks, hot water, 100 l | 4 | 22.9 to 58.7 | 45.1 to 73.0 | 1.70 | 3 | much cooler | +0.061 |
| pump on or off only, two tanks, hot water, 35 l | 4 | 59.4 to 215.2 | 166.9 to 382.1 | 0.93 | 3 | - | +0.092 |
| second source, 35 l | 4 | 58.4 to 134.5 | 159.0 to 332.0 | 2.15 | 4 | - | -0.000 |
| second source, 60 l | 4 | 36.9 to 89.2 | 117.3 to 159.4 | 2.00 | 4 | - | -0.000 |
| second source, 750 l | 4 | 3.5 to 14.9 | 10.6 to 23.0 | 2.32 | 4 | - | -0.000 |
| three zones, 35 l | 4 | 23.5 to 56.7 | 70.4 to 132.4 | 0.11 | 2 | - | -0.001 |
| two tanks, 100 l | 4 | 18.2 to 57.5 | 32.4 to 103.8 | 0.25 | 2 | - | -0.100 |
| two tanks, 10 l | 4 | 136.3 to 294.9 | 351.8 to 618.7 | 0.50 | 2 | - | +0.000 |
| two tanks, 200 l | 4 | 6.6 to 19.2 | 21.6 to 39.0 | 0.11 | 2 | - | +0.002 |
| two tanks, 35 l | 4 | 57.8 to 115.2 | 114.2 to 201.1 | 0.24 | 3 | - | +0.046 |
| two tanks, 60 l | 4 | 25.2 to 79.5 | 69.6 to 150.9 | 0.10 | 3 | - | -0.067 |
| two tanks, 750 l | 4 | 4.7 to 8.9 | 14.8 to 18.4 | 0.02 | 3 | - | -0.001 |
| two tanks, COP map, 100 l | 4 | 18.1 to 63.2 | 45.5 to 158.8 | 0.09 | 2 | - | +0.000 |
| two tanks, COP map, 200 l | 4 | 15.9 to 28.2 | 37.8 to 100.6 | 0.07 | 2 | - | -0.013 |
| two tanks, hot water, 100 l | 4 | 16.7 to 23.4 | 38.6 to 53.0 | 1.31 | 3 | - | -0.460 |
| two tanks, hot water, 35 l | 4 | 23.7 to 51.7 | 72.8 to 122.2 | 1.17 | 4 | - | -0.012 |
| two tanks, one zone, 100 l | 4 | 0.7 to 5.7 | 2.0 to 9.6 | 0.00 | 2 | - | -0.000 |
| two tanks, one zone, 35 l | 4 | 2.3 to 12.4 | 4.2 to 28.1 | 0.00 | 2 | - | +0.000 |
| two tanks, three zones, 100 l | 4 | 25.0 to 72.2 | 91.9 to 158.3 | 0.10 | 2 | - | +0.000 |
| two zone groups, 35 l | 4 | 30.8 to 47.7 | 49.6 to 112.3 | 0.23 | 1 | - | -0.000 |
| two zone groups, two tanks, 100 l | 4 | 37.8 to 47.8 | 85.4 to 202.9 | 0.68 | 3 | - | -0.000 |
| two zone groups, two tanks, 35 l | 4 | 83.5 to 149.4 | 203.2 to 335.4 | 0.99 | 3 | - | +0.000 |
| two zones | 4 | 1.3 to 1.7 | 2.6 to 4.5 | 0.00 | 2 | - | +0.000 |
| two zones, a day and a half | 4 | 2.0 to 2.7 | 8.9 to 13.2 | 0.37 | 2 | - | +0.000 |
| two zones, a start costs | 4 | 4.4 to 6.0 | 6.8 to 9.1 | 0.35 | 3 | - | -0.000 |
| two zones, hot water tank, 300 l | 4 | 1.3 to 1.7 | 2.9 to 4.9 | 0.00 | 2 | - | +0.000 |
| two zones, no hot water, heavy floor | 4 | 1.2 to 1.8 | 2.6 to 4.0 | 0.01 | 3 | - | +0.002 |
| two zones, radiators, pump on or off only | 4 | 2.2 to 5.3 | 6.0 to 8.8 | 0.89 | 3 | - | -0.007 |
| two zones, tank 150 l, valve set by the plan | 4 | 6.0 to 8.5 | 33.1 to 39.3 | 0.36 | 4 | - | +0.000 |
| two zones, tank 200 l | 4 | 4.2 to 5.7 | 10.0 to 12.4 | 1.65 | 3 | - | -0.000 |
| two zones, tank 500 l, summer prices | 4 | 0.6 to 3.3 | 1.9 to 7.9 | 0.00 | 2 | - | -0.000 |
| upper valved, slab direct, 10 l | 4 | 33.7 to 128.0 | 85.0 to 246.4 | 0.50 | 2 | - | -0.023 |
| upper valved, slab direct, 35 l | 4 | 16.0 to 39.0 | 40.4 to 62.7 | 0.04 | 2 | - | -0.004 |
| valve set by the plan, 35 l | 4 | 16.3 to 40.5 | 34.7 to 60.9 | 0.16 | 2 | - | -0.000 |
| wood coil, 100 l | 4 | 30.6 to 64.7 | 54.1 to 76.2 | 0.25 | 3 | much cooler | -0.009 |
| wood coil, 35 l | 4 | 59.6 to 239.2 | 133.5 to 179.5 | 1.26 | 4 | - | -0.072 |

## Architecture score

dS +0.0000 NULL, read at c01280a396 and not again. The structure budgets hold without a raise.

## Red checks

- budget-raise-gate: the raises are R13-SEAM-SPEED's, in tests/stress_budgets.json, and come with its branch. They were allowed on 2 January under mandate 8291310856. This group raises no cap. No cheaper detector exists: the gate reads the files in seconds.

## Carries of the group

- 60 s on every house: not met here. 20 kinds pass it even quick; `tests/work_budgets.json` says for each kind over it what takes the time and what would lower it next. Carry: R13-SEAM-SPEED
- Limits read on full days: met, and the six-hour control is printed by `tests/stress.py`.
- The limit on five price draws: met in `tests/stress.py` as their mean against 9 s. There is no base tree to compare with until this is merged.
- The quick solve under 9 s has a figure per kind now.
- A quick solve booked without a budget: fixed in `solve_gate.solve_finished`.
- Side by side for a quick solve: dismissed: it has two starts and they already share a batch.
- Two tanks and 10 l, the wish: quick is 6.6 a day dearer than whole here, and is now called not sure.

## Forward-carry

The roster entries named here do not hold these yet; the lead owes them.

- A general condition, not built: not sure where the plan shipped scores over 0.75 % above its search's end. The review measured 55 sure answers for 82, 215 waits for 188, and three of five wrong sure answers caught (both pump cases, not the wood coil). Carry: R13-WHAT-IF-PAGE
- The limit between descents, not moved: at 5 % in place of 2.5 % the review measured 105 sure for 82 in 37 kinds and 44 for 37 in 11 of its own, the same five off. With the 0.75 % condition too: 67 sure, 2 off, 203 waits. Carry: R13-WHAT-IF-PAGE
- The page reads `sure`, hands `asked` False for a setting restated, and hands the plan over uncut. Carry: R13-WHAT-IF-PAGE
- The answer to a wish takes a whole solve, or the plan that ran before the turn. Carry: R13-THERMOSTAT
- Quick against whole on its own kinds before the room ceilings use it. Carry: R13-NZONE-ROOM-LAW
- `_with_group_continuation` is what a quick solve of several zones descends with. Carry: R13-SEAM-OBJECTIVE

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
