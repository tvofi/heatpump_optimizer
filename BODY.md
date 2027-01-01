Two faults kept a cold hot-water tank waiting. A plan starts at the beginning of the running quarter and did not count how long its solve takes: hot water booked in a quarter that was over when the plan was published never ran, and the next plan booked it there again (#5065). And the pump control refused a planned hot-water run when less than the shortest run was left of its quarter; the pump heated the house and the next plan booked the same quarter again (#5079).

Closes #5065

Closes #5079

**#5065, the repair.** In the part of a quarter that is over when the plan is published, each leg, hot water and heating, is held to what the plan in force runs there. The rest is open. One small module owns the rule, `solve_lead.py`.

- **How long the solve will take** is the median of the last three measured solve times (`solve_gate.expected_s`). Under a minute nothing is held, and the plan is the one main makes. The first solve after a start has no estimate and can still lose its first quarter.
- **Whether a leg runs** is read by the rule the pump control serves it by (`planned_draw_runs` with the plan's floor). No share of the pump's size comes into it: a main fuse makes a charge small, not idle.
- **How much** is a ceiling, for hot water as for heating. Open alone is not enough: a 0.6 kW share beside heating in a quarter that is over was booked as a whole 3.7 kW charge, which is #5065 again.
- **A quarter partly over** is planned at its mean: what ran in the part that is over, full level in the rest. At landing the mean becomes the level for what is left (`solve_lead.landed`). A booked leg is never lowered there, and never raised over its own run level. Heating gives way to hot water under the fuse, and is off where the room left is under the pump's floor, so no level is published that the control refuses.
- **The pump's lowest level stays open** in a quarter partly over, for heating always, for hot water where no heating runs. A ceiling under that level closed the quarter and stopped a running compressor; that was a cause of extra stops beside the lowering: over five timings 8 on main, 19 at the head round 2 read, 10 with the lowering repaired alone, 8 with both legs open.
- A step the user forces on is not held.
- **Left as it is:** what-if solves are built without the hold, while the plan they are compared with has it. On a slow machine their cost difference contains the hold. Read in the code, size not measured.

**#5079, the repair.** A run is judged by the length the plan gave it, not by what is left of it when the control gets to it. The planner already makes every run at least as long as the shortest one; entered late, the run is held by that length into the next quarter.

- Of the two ways the order names this is the simpler. It changes no plan and no cost, and the one-minute allowance of #4401 is a special case of it and goes. A planner that leaves the running quarter empty when too little is left would act on every solve, quick ones too, and make the cold tank wait for the next quarter. It was not built.
- **A started charge keeps its power, not only its mode**, when the next plan is idle (`duty_switch.carried`). It sits where every reader of the control takes the plan from, so mode, set-points and supply switch agree. A charge that a boost started ends with the boost.
- **A limit or an order ends a carried charge at once** (`dhw_charges.room_kw`): a main fuse without room, an off window, a hand-set off, a blocked pump mode. Where the fuse leaves some room the charge goes on at that level. The room is read by the planner's own rules (`run_levels`, `forced_off_steps`), moved to one place and used by both. Known rest: a charge a limit ended starts again if the limit lifts within its ten minutes.
- **Heating that a shortest run keeps on** through a quarter planned as hot water alone is asked at the pump's lowest level; the plan's 0 kW was read as the ceiling. Only the pass that kept it is asked so: a person's boost, by its switch or the global mode, writes what main writes, on an entity without a usable maximum too.

T1, T1b and one row of the #3529 table held the old refusal ("hot water with 4 min left is not written") and state the new rule.

## Head

fcb785fcfbbd3efe6fbb8d0d56af622e1afa1ae7

The fix at aa24efccfdfe6ebc84bedca15d3d89e182d42c05, main 371bff4f1b merged in, two commits that retire and add mutation pins, one that lowers two structure budgets, and one more check: `dhw_blocked` reaches `room_kw`.

## Mutation proof

Each on the tree before its repair, by name:

```
FAIL a charge a fuse makes small is still a charge: the next slow plan keeps the quarter it runs in  [{'a main fuse': (2.1, 0.0, 1), ...
FAIL T1b, #5079: a re-solve's hot-water step with 4 min left is entered at once and its minimum carries it into the next step ...
FAIL #5079: a person's heating boost, by its switch or the global mode, writes its ceiling over a quarter planned as hot water alone ... ('switch', None, 'flow'): (True, 35.0)
```

By hand: the pipeline handing the hold no plan in force turns the first red; leaving out the landing turns "a plan that lands in the quarter it starts in charges at once, at the charge's own level and not at the quarter's mean" red.

`tests/mutation_table.py` pins every mutant of the changed lines, 0 survive. Pins of lines this change replaces are retired with them.

## Null control

- **Solves of 0.3 minutes**: the closed loop prints main's rows in all three phases, and nothing is held.
- **Goldens**: 57 scenarios, no unclaimed drift, nothing claimed.
- **#5079**: houses with one leg and quick solves give the same passes on both trees, 60 of 60 cells.
- **Against the head round 1 read** a house without a fuse plans differently on slow solves, on purpose: the half quarter it gave up is gone.

### Closed loop, #5065

200 l tank read at 44 °C, window 17:00 to 21:00, real solves, one fixed house per run from the package's own thermal model. Cells are the phases, minutes past the quarter: 0, 5 and 10 without a fuse, 0, 3, 6, 9 and 12 with one. "Wait" is the minutes from a landing to the next cycle; 7 after an 8-minute solve asks at every quarter's start. K·min is how far and how long the tank was under 45 °C.

The harness copies its house at the start of a run. Before, it read the coordinator's live model, which learned the cold reading as a tap in one tree and not in the other, so tables in earlier bodies of this branch compare two houses.

| Fuse, wait, solve (min) | 18:00 °C, main | 18:00 °C, here | Min under 45 °C, main | Min under 45 °C, here | K·min, main | K·min, here | Hot-water starts, main | Hot-water starts, here |
|---|---|---|---|---|---|---|---|---|
| none, 15, 0.3 | 53.0 / 50.5 / 48.8 | 53.0 / 50.5 / 48.8 | 2 / 3 / 3 | 2 / 3 / 3 | 1 / 2 / 2 | 1 / 2 / 2 | 5 / 8 / 10 | 5 / 8 / 10 |
| none, 15, 4 | 53.4 / 48.7 / 48.1 | 53.9 / 55.0 / 52.7 | 7 / 7 / 44 | 7 / 8 / 8 | 7 / 6 / 92 | 7 / 8 / 8 | 7 / 5 / 4 | 5 / 5 / 3 |
| none, 15, 8 | 49.8 / 47.2 / 46.4 | 52.6 / 54.9 / 55.0 | 19 / 60 / 68 | 12 / 13 / 13 | 17 / 112 / 117 | 15 / 16 / 16 | 6 / 6 / 4 | 4 / 4 / 4 |
| none, 15, 14 | 47.7 / 44.9 / 46.0 | 55.0 / 55.0 / 55.0 | 191 / 98 / 78 | 19 / 39 / 22 | 577 / 254 / 172 | 32 / 38 / 33 | 8 / 4 / 3 | 5 / 4 / 5 |
| none, 15, 21 | 45.8 / 46.7 / 47.1 | 53.0 / 55.0 / 54.3 | 90 / 185 / 52 | 28 / 29 / 29 | 244 / 680 / 116 | 58 / 60 / 60 | 3 / 4 / 4 | 3 / 4 / 4 |
| 2.1 kW, 15, 4 | 53.1 / 52.7 / 52.2 / 51.7 / 51.3 | 53.1 / 52.7 / 52.2 / 51.7 / 51.3 | 11 / 12 / 12 / 12 / 12 | 11 / 12 / 12 / 12 / 12 | 10 / 11 / 11 / 11 / 11 | 10 / 11 / 11 / 11 / 11 | 5 / 5 / 4 / 4 / 5 | 5 / 5 / 5 / 4 / 4 |
| 2.1 kW, 15, 8 | 52.1 / 51.7 / 51.2 / 50.7 / 50.2 | 52.1 / 51.7 / 51.2 / 51.1 / 51.3 | 18 / 19 / 19 / 19 / 19 | 18 / 19 / 19 / 16 / 12 | 21 / 22 / 22 / 22 / 22 | 21 / 22 / 22 / 17 / 10 | 4 / 4 / 4 / 5 / 5 | 4 / 4 / 5 / 5 / 5 |
| 2.1 kW, 15, 14 | 50.6 / 50.1 / 49.6 / 49.0 / 48.4 | 50.6 / 50.2 / 49.7 / 49.2 / 51.1 | 64 / 56 / 28 / 28 / 28 | 27 / 28 / 28 / 28 / 13 | 82 / 70 / 44 / 44 / 44 | 43 / 44 / 44 / 44 / 10 | 4 / 3 / 3 / 3 / 3 | 4 / 3 / 3 / 3 / 4 |
| 2.1 kW, 7, 4 | 52.6 / 52.7 / 52.2 / 51.7 / 52.0 | 52.6 / 52.7 / 52.2 / 51.7 / 52.0 | 11 / 12 / 12 / 12 / 7 | 11 / 12 / 12 / 12 / 7 | 10 / 11 / 11 / 11 / 4 | 10 / 11 / 11 / 11 / 4 | 6 / 4 / 5 / 7 / 8 | 7 / 5 / 5 / 5 / 8 |
| 2.1 kW, 7, 8 | 52.1 / 51.7 / 51.2 / 50.7 / 50.2 | 52.1 / 51.7 / 51.2 / 51.2 / 51.4 | 18 / 19 / 19 / 19 / 19 | 18 / 19 / 19 / 16 / 11 | 21 / 22 / 22 / 22 / 22 | 21 / 22 / 22 / 16 / 9 | 4 / 4 / 6 / 4 / 4 | 4 / 4 / 6 / 4 / 4 |
| 2.1 kW, 7, 14 | 50.6 / 50.2 / 49.7 / 49.2 / 48.6 | 50.6 / 50.6 / 51.6 / 51.7 / 51.2 | 27 / 28 / 28 / 68 / 28 | 27 / 25 / 16 / 12 / 12 | 43 / 44 / 44 / 113 / 44 | 43 / 36 / 15 / 10 / 10 | 3 / 3 / 4 / 3 / 3 | 3 / 3 / 3 / 4 / 4 |
| 2.6 kW, 15, 4 | 55.0 / 55.0 / 53.7 / 52.5 / 53.0 | 55.0 / 55.0 / 54.6 / 53.3 / 53.8 | 9 / 10 / 10 / 12 / 13 | 9 / 10 / 10 / 10 / 10 | 8 / 10 / 10 / 10 / 11 | 8 / 10 / 10 / 10 / 10 | 5 / 4 / 5 / 5 / 4 | 5 / 4 / 5 / 5 / 4 |
| 2.6 kW, 15, 8 | 52.6 / 51.5 / 50.5 / 52.5 / 52.1 | 53.3 / 54.7 / 54.0 / 53.4 / 52.8 | 15 / 17 / 19 / 19 / 19 | 15 / 32 / 16 / 16 / 16 | 18 / 20 / 22 / 22 / 22 | 18 / 27 / 19 / 19 / 19 | 4 / 3 / 4 / 4 / 5 | 5 / 4 / 4 / 4 / 4 |
| 2.6 kW, 15, 14 | 50.5 / 51.8 / 50.6 / 49.5 / 48.3 | 50.6 / 52.9 / 52.2 / 51.6 / 50.9 | 57 / 28 / 27 / 26 / 34 | 23 / 34 / 24 / 38 / 24 | 70 / 44 / 44 / 43 / 43 | 38 / 44 / 39 / 42 / 39 | 4 / 5 / 4 / 3 / 4 | 5 / 4 / 4 / 4 / 4 |
| 2.6 kW, 7, 4 | 54.6 / 53.7 / 53.2 / 52.4 / 53.9 | 54.7 / 53.9 / 54.4 / 54.3 / 54.1 | 9 / 10 / 10 / 12 / 7 | 9 / 10 / 10 / 10 / 6 | 8 / 10 / 10 / 10 / 3 | 8 / 10 / 10 / 10 / 3 | 6 / 6 / 7 / 8 / 8 | 6 / 6 / 7 / 4 / 9 |
| 2.6 kW, 7, 8 | 54.4 / 53.6 / 52.9 / 52.1 / 51.3 | 54.7 / 53.9 / 53.0 / 52.3 / 51.8 | 15 / 17 / 19 / 19 / 19 | 15 / 16 / 16 / 14 / 12 | 18 / 20 / 22 / 22 / 22 | 18 / 19 / 19 / 16 / 11 | 4 / 5 / 6 / 4 / 4 | 4 / 4 / 6 / 4 / 4 |
| 2.6 kW, 7, 14 | 51.6 / 51.3 / 50.8 / 51.1 / 50.1 | 52.1 / 51.7 / 51.0 / 51.6 / 52.7 | 27 / 28 / 27 / 26 / 26 | 23 / 24 / 24 / 24 / 16 | 42 / 44 / 44 / 43 / 42 | 38 / 39 / 39 / 39 / 14 | 4 / 4 / 4 / 5 / 4 | 3 / 4 / 3 / 4 / 4 |
| 3.2 kW, 15, 4 | 55.0 / 55.0 / 54.0 / 51.6 / 53.2 | 55.0 / 55.0 / 55.0 / 54.9 / 54.5 | 8 / 9 / 9 / 23 / 22 | 8 / 9 / 9 / 9 / 9 | 8 / 8 / 8 / 19 / 28 | 8 / 8 / 8 / 8 / 8 | 4 / 6 / 5 / 4 / 4 | 4 / 4 / 5 / 3 / 4 |
| 3.2 kW, 15, 8 | 52.0 / 49.9 / 48.6 / 52.9 / 52.3 | 54.8 / 55.0 / 54.2 / 53.5 / 52.6 | 13 / 29 / 29 / 27 / 24 | 13 / 14 / 14 / 14 / 14 | 16 / 25 / 40 / 42 / 36 | 16 / 18 / 18 / 18 / 18 | 4 / 3 / 5 / 3 / 3 | 4 / 4 / 4 / 3 / 5 |
| 3.2 kW, 15, 14 | 48.6 / 52.1 / 51.1 / 49.7 / 48.7 | 52.4 / 55.0 / 54.9 / 54.3 / 53.4 | 98 / 35 / 32 / 29 / 27 | 21 / 22 / 22 / 35 / 31 | 142 / 68 / 61 / 53 / 46 | 35 / 36 / 36 / 39 / 36 | 4 / 5 / 4 / 3 / 3 | 3 / 4 / 4 / 4 / 4 |
| 3.2 kW, 7, 4 | 54.7 / 53.4 / 54.9 / 54.7 / 54.0 | 54.9 / 54.1 / 54.3 / 54.6 / 54.6 | 8 / 9 / 9 / 18 / 17 | 8 / 9 / 9 / 9 / 9 | 8 / 8 / 8 / 15 / 7 | 8 / 8 / 8 / 8 / 2 | 7 / 6 / 5 / 4 / 6 | 6 / 6 / 5 / 4 / 6 |
| 3.2 kW, 7, 8 | 54.3 / 53.1 / 52.2 / 50.9 / 49.8 | 54.8 / 55.0 / 54.9 / 55.0 / 51.3 | 13 / 25 / 28 / 27 / 24 | 13 / 14 / 14 / 14 / 14 | 16 / 23 / 39 / 42 / 36 | 16 / 18 / 18 / 18 / 18 | 4 / 4 / 6 / 3 / 4 | 4 / 4 / 5 / 4 / 4 |
| 3.2 kW, 7, 14 | 49.1 / 48.9 / 48.6 / 52.3 / 51.7 | 52.5 / 51.8 / 50.6 / 53.8 / 53.0 | 36 / 35 / 32 / 29 / 26 | 21 / 22 / 22 / 22 / 22 | 67 / 68 / 61 / 53 / 46 | 35 / 36 / 36 / 36 / 36 | 3 / 4 / 3 / 5 / 4 | 3 / 5 / 3 / 4 / 4 |

- Without a fuse, 15 rows: 907 minutes under 45 °C on main, 235 here.
- With a fuse, 90 rows: 2020 minutes on main, 1478 here; 2745 K·min on main, 1831 here; 399 hot-water starts on main, 395 here.
- **Not every row is better.** In 5 of the 90 the minute count is higher here, by at most 15; over all 90 the K·min is higher by at most 7.4. The 18:00 temperature is lower than main's by at most 0.6 K.
- **The first charge's wait costs nothing any more.** With an 8-minute solve asked at the quarter's start the first charge runs from minute 8 on both trees.
- Worse without a fuse: 14-minute solves, every third failing, asked at the quarter's start, 97 minutes under 45 °C against 70; 77 against 116 and 63 against 167 in the other two phases.

### The pump control, #5079

Minutes from the cold reading to the first hot water, tank read cold at minute 2 / 5 / 8 / 13 of a quarter, first without a fuse and then with 2.1 kW; 60 is none in the hour. All 72 cases: 1031 minutes on main, 368 here.

| Shortest run, solve | First hot water, min, main | First hot water, min, here | Min under 45 °C in the hour, main | Min under 45 °C in the hour, here |
|---|---|---|---|---|
| 0, 1 s | 0 / 0 / 10 / 5 / 5 / 5 / 3 / 0 | 0 / 0 / 10 / 5 / 5 / 5 / 3 / 0 | 5 / 6 / 13 / 7 / 13 / 13 / 10 / 21 | 5 / 6 / 16 / 7 / 13 / 13 / 10 / 21 |
| 0, 18 s | 0 / 0 / 11 / 6 / 5 / 5 / 3 / 0 | 0 / 0 / 11 / 6 / 5 / 5 / 3 / 0 | 9 / 9 / 14 / 7 / 13 / 13 / 9 / 22 | 9 / 9 / 16 / 7 / 13 / 13 / 9 / 22 |
| 0, 5 min | 5 / 5 / 5 / 15 / 5 / 6 / 5 / 1 | 9 / 5 / 5 / 1 / 9 / 5 / 5 / 1 | 43 / 6 / 43 / 44 / 23 / 29 / 27 / 24 | 13 / 6 / 14 / 12 / 33 / 11 / 11 / 21 |
| 10, 1 s | 15 / 10 / 10 / 5 / 5 / 5 / 5 / 0 | 5 / 5 / 5 / 10 / 5 / 5 / 5 / 0 | 19 / 13 / 13 / 7 / 13 / 13 / 13 / 21 | 7 / 7 / 7 / 13 / 13 / 13 / 13 / 21 |
| 10, 18 s | 16 / 11 / 11 / 6 / 6 / 6 / 6 / 0 | 6 / 6 / 6 / 11 / 5 / 5 / 5 / 0 | 20 / 14 / 14 / 7 / 14 / 14 / 14 / 22 | 7 / 7 / 7 / 14 / 13 / 13 / 13 / 22 |
| 10, 5 min | 65 / 65 / 35 / 55 / 15 / 15 / 15 / 5 | 5 / 5 / 5 / 1 / 1 / 5 / 5 / 1 | 59 / 59 / 41 / 59 / 27 / 27 / 27 / 13 | 6 / 6 / 6 / 12 / 5 / 11 / 11 / 21 |
| 15, 1 s | 35 / 10 / 30 / 20 / 10 / 10 / 0 / 0 | 10 / 10 / 10 / 10 / 10 / 10 / 0 / 0 | 42 / 13 / 37 / 25 / 21 / 21 / 5 / 21 | 13 / 13 / 13 / 13 / 21 / 21 / 5 / 21 |
| 15, 18 s | 43 / 11 / 27 / 21 / 11 / 11 / 0 / 0 | 11 / 11 / 11 / 11 / 11 / 11 / 0 / 0 | 51 / 14 / 33 / 26 / 21 / 21 / 5 / 22 | 14 / 14 / 14 / 14 / 21 / 21 / 5 / 22 |
| 15, 5 min | 65 / 65 / 65 / 55 / 15 / 15 / 15 / 5 | 5 / 5 / 5 / 1 / 5 / 5 / 5 / 1 | 59 / 59 / 59 / 59 / 27 / 27 / 27 / 13 | 6 / 6 / 6 / 12 / 11 / 11 / 11 / 21 |

### The grid

390 cells: solves of 1 s, 18 s and 5 min; landing at minute 1, 4, 8, 12 and 14; floor 0.5, 1 and 2 kW, levels held to it; no fuse and 2.1 kW; both legs at shortest runs 0, 10 and 15; heating alone and hot water alone at 10, without the 1 s solves. A shortest run of 30 cannot be set: a stored 30 reads as the default 10. The boosts do not depend on a solve and are in `tests/features_plan.py`: switch and global mode, maximum 60, 75 and none, flow and return.

| Rule | Main | Here | Worst cell |
|---|---|---|---|
| Compressor starts | 54 | 54 | +1, in 3 cells; solve 5 min, landing minute 4, floor 1 kW, 2.1 kW fuse, hot water, shortest run 10 |
| Minutes at a level under the floor | 0 | 0 | none |
| Hot-water runs shorter than the shortest run | 0 | 0 | none |
| First hot water, sum of minutes | 4062, and none at all in 7 cells | 1293, none missing | 10 min later, in 2 cells; solve 1 s, landing minute 8, floor 2 kW, 2.1 kW fuse, both, shortest run 10 |
| Hot water delivered in 75 min, kWh | 533 | 636 | 1.08 kWh less, in 18 cells by more than 0.25; solve 18 s, landing minute 1, floor 1 kW, no fuse, both, shortest run 15 |
| A boost's set-point | as main | as main | none |

"Never more starts" does not hold in every cell, see the first row. A cell with less hot water in its 75 minutes books the rest later; its plan is another one from the first landing on.

Compressor stops of a house held to its floor, slow solves, 6 h without a cold tank, 24 timings: 46 on main, 56 here, of them 10 and 15 of ten minutes or shorter, and 0 minutes under the floor. Worst timing 3 more. **This is more than main, and not repaired.** Stops at a quarter's boundary are level, 36 on main and 35 here; those inside a quarter, when a plan lands, are 10 and 21. In the three traced the landing plan books nothing in any quarter after it, and the pump goes off at the landing; no ceiling closed the quarter. Main stops the same way, less often; why it is more often here is not isolated. Letting a running pump finish its quarter would end these stops. It needs exceptions for a person's off order, quiet windows and blocks, and was left out of this hotfix.

## Figures

- closed loop: `python3 dev/audit/harnesses/late_plan_closed_loop.py`, with `--fuse-a 9.13`, `11.3` or `13.9` (2.1, 2.6, 3.2 kW), `--phase 0 3 6 9 12`, `--solve 4 8 14` and `--wait 7`; `--solve 14 --fail-every 3`. The same file run from a tree at the merge base for main
- the control: the same file with `--shortest 0 10 15 --solve 0.017 0.3 5 --phase 2 5 8 13`, and `--fuse-a 9.13`
- the grid: the same file with `--grid`
- compressor stops: that file's `Controlled` house, floor 1 and 2 kW, solves of 3, 5, 7, 8, 10 and 12 min, waits of 15 and 7, counted from minute 45
- goldens: `python3 tests/env_drift.py <merge base> --all`
- mutants: `python3 tests/mutation_table.py --scope changed --base <merge base> --max 0`
- structure, no budget raised: `python3 tests/structure.py`

At the merged head structure.py, class_ratchet.py, guard_pins.py, env_drift.py against main, features_cycle.py and doc_claims.py pass; the rest of the gate ran on the heads before the merge.

The scoped gate selects 41 scripts. 40 pass and one does not. `tests/typing_ruler.py` counts 29 errors with this box's packages; main has the same 29, message by message, and none is in a file this change adds. CI has to confirm it with the pinned packages. The gate and the full tables above ran on 0d7fc51e1822fe36765393bb61832d9231a12df6. aa24efccfdfe came after it and changes the control: a limit or an order ends a carried charge. The review ran the #5079 table and #5065 rows with solves of 8 minutes again at aa24efcc: equal to 25537fa7. The 390-cell grid was run again on the merge base 2c64fe34c450, on 25537fa70ca5 and on aa24efccfdfe, and its table is from those runs: the last two have the same sums for each kind of house, so ending a charge at a limit does not move them. Two rows in earlier bodies, first hot water 3982 and 1214 and delivered 539 and 643, are replaced; why they differed was not traced. GitHub's gate decides the rest. No real heat pump or Home Assistant was used. The red history of the commits between main and this head was not read here.

## Architecture score

dS +0.0000: no metric rises. Against the main merged in, `class_excess_loc` falls from 13976 to 13936 and `module_excess_loc` from 16666 to 16638.

## Red checks

- `tests / coverage` and `tests / coverage-ratchet`, first attempt at this head: SLOW_RUNNER, the machine's probe took 37.8 s where 35 is the limit, so the lane stopped before it measured and left no artifact. Not this change's; the lane is made to be tried again. No cheaper detector exists: the probe is the first thing it runs.

## Forward-carry

- A hot-water charge that a limit ended starts again when the limit lifts within its ten minutes. Hot water blocked by a person at 17:16 and released at 17:18 gives runs of 2 and 6 minutes at any replanning interval; a limit the plan reads, the main fuse, restarts it only if a new plan lands inside the ten minutes. In `dev/programme/rosters/wave-r13-groups.json` on `handoff/audit-r13-roster`. Carry: R13-HOTFIX-LIVE-1

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`

