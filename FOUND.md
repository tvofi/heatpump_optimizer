# Found while reading design/r13-caps-and-floors at 8aa37c20da41 (live design review)

Time is UTC. Weight: blocking (the note must change) or note (the builder must know). Lines are of the measuring head 1b13ad5447 unless the prototype is named.

## 1. The tank's floor has a second owner, and the limit gives way at night for it. Blocking. 01:16
`dhw_planner.py:850` is the floor the solver plans the tank by: the tap minimum inside the hot-water windows, `dhw_idle_min_temp` outside them. `ceilings.relieved` (prototype) tests the tap minimum at every step: `tank[1:] < store_temp_for_tap(params.dhw_min_temp)`.
Who meets it: every home with hot-water windows whose tank is used up in the evening. At 23:00 the tank stands under the tap minimum, the solver is content until the window of the morning, and the limit gives way from the first step, for rooms too, all night. A limit set while a car charges is then no limit.
Run on the prototype, on/off pump of 3.5 kW, default windows, 23:00, rooms 21.0 (floor 19), limit 0 kW: the solver's own tank floor is 20 °C until the morning window. Tank 50: ceilings 0, 0. Tank 41 or 38: ceilings 3.5, 3.5 and 3.5 kW planned in each of the first four steps, the plan of a house with no limit.
Should: the same floor the solver holds the tank to, step by step (its windows, the away minimum), so that the limit gives way two hours before the morning window and not before. Add a house with an evening draw and a night limit to the tests.

## 2. The limit ends at the next half-hour, not at "the next plan but one". Blocking. 01:16
`ceilings.fold` counts `ceil(2 * interval / step)` steps from the START of the running step. The interval can be set from 10 to 120 min. At 10 and 15 min that is one step: the running one. At 30 min it is two, so a plan asked for at minute 28 holds the limit for 32 minutes, and the next one lands at minute 58 plus the time of the solve.
Who meets it: a home that re-plans every 10 or 15 minutes, at every half-hour; a home at 30 min on a slow computer, or after ONE failed solve (the note says "over an hour"). The plan in force then runs its first step without the limit, and that is the step it has put the postponed heat in.
Should: count from the moment of asking: `ceil((taken_at - start + 2 * interval) / step)`; both are already arguments of `fold`.

## 3. The way the note gives for keeping a limit alive makes it end after 30 minutes. Blocking (question 1 to the owner rests on it). 01:12
Question 1: "6 hours for a helper, 30 minutes for a polled sensor; one meant to stand must be written again at least every 6 hours". `inputs.source_polls` calls a source polling from the first time it repeats a value it already holds, and remembers it. Writing the same limit again IS that. So the first renewal moves the helper from 6 hours to 30 minutes, for good.
Should: one age limit for both (the prototype has 360 in both tables; the text and the question must say the same), and a test that renews an unchanged limit and reads it 5 hours later.
