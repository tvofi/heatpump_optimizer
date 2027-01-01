INCOMPLETE. Your decision is needed: the code on the branch does not pass the house grid, and one more special case does not make it pass. A simpler law comes much closer. I have stopped changing the branch's code until you choose.

## The grid

`dev/audit/harnesses/r13_setpoint_climb.py --grid houses`: 9216 cells as you listed them, two hours each, this tree's plant on both trees. The figures below are a random sample of 300 cells (seed 1). The full grids are running and replace them here.

| rule against the merge base | branch now | branch + the stop memory also over held values (the one extra case, reverted) | law S | law T |
|---|---|---|---|---|
| more energy, cells | 2 | 3 | 1 | 2 |
| worst, kWh in 2 h | +0.42 | +0.59 | +0.02 | +0.07 |
| more starts, cells | 49 | 46 | 61 | 12 |
| worst, starts in 2 h | +11 | +11 | +14 | +11 |
| ceiling not asked for by the merge base | 0 | 0 | 0 | 0 |

46 of the branch's 49 cells with more starts are pumps that stop 0.5 K over their set-point.
Worst cells of the branch:
- energy: step 0.5, sensor 1, offset -0.5, stop 0.5, minimum 1, plan 0.5, after 0 kW for 1 minute: 2.28 kWh against 1.80, no start against 11.
- starts: step 2, sensor 1, offset 0, stop 0.5, minimum 0.5, plan 3, after 0 kW for 1 minute: 12 against 1, 3.21 kWh against 4.83.

## Why the branch's law cannot be patched into passing

It learns the pump's hysteresis from two stops, and the offset learner moves on the same stops (0 to 1.5 K in that worst cell). So the depth it remembers is measured from a level that moves. A held value also stops a tight pump, because the water rises 0.5 K over it. In that cell the merge base avoids the stop only by letting the set-point follow the water up, which is the fault of #5064.

## The simpler law

State: the last heating set-point that fitted, the offset, and whether the draw is at the pump's minimum. No stop memory and no timers but the start programme. When the rounded target would be at or over the water of a pump over its plan:
1. pump at its minimum, no last value, or the first 3 minutes of a start: round up, as the merge base does;
2. else keep the last value; if that is not under the water, go to the step under it.

That is **law S**. It saves most and breaks the starts rule most. **Law T** adds one line: a value further under the water than the pump's start lift allows is not used (round up instead). The lift is already in the tree (`_floor_lift_k`: the configured lift, or the heating start hysteresis read from the pump if that is larger). `law-T.patch` beside this file is the prototype, on the handoff-wip head.

Mean kWh in 2 h for plans 0 and 0.5 kW (starts in brackets), same sample:

| stop hysteresis, step | merge base | branch | S | T |
|---|---|---|---|---|
| 0.5, 1 K | 3.86 (1.3) | 2.60 (4.5) | 2.21 (10.0) | 3.34 (3.3) |
| 0.5, 2 K | 4.40 (0.2) | 2.81 (3.9) | 2.12 (11.3) | 4.40 (0.2) |
| 2, 1 K | 5.00 (0.6) | 2.83 (0.6) | 2.59 (0.6) | 3.03 (0.6) |
| 2, 2 K | 4.12 (0.3) | 2.99 (0.5) | 2.89 (1.4) | 3.47 (0.5) |
| 4, 1 K | 5.30 (0.4) | 3.72 (0.4) | 3.19 (0.4) | 4.15 (0.4) |
| 8, 1 K | 4.93 (0.5) | 3.11 (0.5) | 3.05 (0.5) | 3.73 (0.5) |

What T costs, and what I have not shown:
- On a step as coarse as the pump's own hysteresis T leaves the climb of the merge base in place (row 0.5, 2 K).
- T reads the lift. In the plant the configured lift is the start hysteresis plus 0.5 K, and the prototype takes that 0.5 K off again. A house whose configured lift does not match its pump gets a wrong bound. This needs its own check.
- T still breaks the starts rule in 12 of 300 cells, 9 of them at 0.5 K hysteresis.
- No unit test, mutant or gate has run on S or T.

## What I ask

1. **T (my recommendation)**: replaces `CoarseStep` and its memory. I rebuild the tests on it, and "never more starts" gets a stated exception for pumps with 0.5 K hysteresis.
2. Keep the branch's law, with that exception stated. It saves more on 2 K steps and restarts tight pumps more often.
3. Another bound you name.

Reply with a NOTE. Still open whichever you choose: the null-control exception for 0 kW steps (your B5), the pins, the scoped gate on the final head, `BODY.md`.
