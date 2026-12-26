# Round 3: the two points of 6fac5bf384ca44c8b8c9b1bee6fb651c900015e5

Round 2's eight answers are in this file at eb8931858bf1509b6c889594a3b5fe62d284e74c; the review found them resolved.

| point | answer | where |
|---|---|---|
| 1 one physics for both plans | C13: the first plan has the thermostat law and every thermostat at the setpoint it reports or was found at; the candidate differs only in our ceilings. A silent thermostat is planned at its last reported setpoint and counts 0 in C9: two figures, stated apart. Found setpoints are a start of the descent, and so are our rooms open, and today's plan starts both. | design.md C7, C8, C13; part 1 Shape 1, 5, 7; `day.txt`, `loop.txt` |
| 2 heat or water | C14: one rule for all surfaces, `fixes` and `room_left`. The command is today's plus the difference between the water the open circuits and all circuits need for the planned heat, within the scale of today's command; the plan refuses what the scale cannot carry. The functions are `circuit_supply` and `command_shift` (part 1), added at `_flow_target` and at the displacement's clip (part 2). | design.md C14; part 1 Shape 3; part 2 Shape 11; `day.txt`, `loop.txt`, `edge.txt` |

**What the reviewer's two houses do now** (two days, no tank, water commanded, found at the wanted temperature, right model; first plan / rule): leaky room 746.2 / 746.2, today's code 1150.9; small emitter 255.3 / 255.3, today's code 897.9. With a wrong model they are never worse than today's code either (`loop.txt`, `loop-2h.txt`, no tank). So neither needs a condition that switches control off. The rule gains nothing over the first plan there: the gain is C14's command and one physics.

**What is left.** Planned every 2 hours, 5 of 364 cells are worse than today's code by more than 1, at most +4.1 (1.0 %), all behind a valve and all with a model 15 % wrong; none with a right model. `design.md`, point 5 of the spike, says what that means for part 1.

**Changed beyond the two points, and why.** With both cured, some cells with a wrong model still lost. The lower bound of a command (C3) moved from the room's minimum to its wanted temperature. That replaces a bound and adds no rule; it gives away the gain that came from holding other rooms cool. A flow setpoint reads the measured inlet, so C14 now says how a closed room is not counted twice there.

**Notes taken in:** the batched gradient first (part 1 Shape 5); empty bounds (C3); a missing curve (part 1 Shape 3); a thermostat's unit and step, a separate room sensor, the validator's bound (part 2 Shape 12). The two dismissed ones stay dismissed.

**Open as they were:** the four owner decisions.

**Not shown by the spike:** hot water, starts, a series source, a wood tank as its own store, circuits past the valve, a meter's correction, a flow setpoint that follows the inlet, a real house. Those rows are owed by `tests/room_plant.py` in part 1.
