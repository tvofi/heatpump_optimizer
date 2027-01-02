# Found while reading design/r13-caps-and-floors at 8aa37c20da41 (live design review)

Time is UTC. Weight: blocking (the note must change) or note (the builder must know). Lines are of the measuring head 1b13ad5447 unless the prototype is named.

## 1. The tank's floor has a second owner, and the limit gives way at night for it. Blocking. 01:16
`dhw_planner.py:850` is the floor the solver plans the tank by: the tap minimum inside the hot-water windows, `dhw_idle_min_temp` outside them. `ceilings.relieved` (prototype) tests the tap minimum at every step: `tank[1:] < store_temp_for_tap(params.dhw_min_temp)`.
Who meets it: every home with hot-water windows whose tank is used up in the evening. At 23:00 the tank stands under the tap minimum, the solver is content until the window of the morning, and the limit gives way from the first step, for rooms too, all night. A limit set while a car charges is then no limit.
Run on the prototype, on/off pump of 3.5 kW, default windows, 23:00, rooms 21.0 (floor 19), limit 0 kW: the solver's own tank floor is 20 °C until the morning window. Tank 50: ceilings 0, 0. Tank 41 or 38: ceilings 3.5, 3.5 and 3.5 kW planned in each of the first four steps, the plan of a house with no limit.
Should: the same floor the solver holds the tank to, step by step (its windows, the away minimum), so that the limit gives way two hours before the morning window and not before. Add a house with an evening draw and a night limit to the tests.

## 2. One failed solve, or a slow one at an interval of 15 minutes, lets the pump start under the limit. Must be settled. 01:12, corrected 01:24
(The first text of this point counted half-hour steps. The product's step is 15 minutes; these are the run figures.)
`ceilings.fold` counts the span from the START of the running step, not from the asking. On the real coordinator, asked at 06:28, limit 0 kW: at an interval of 15 min the limit is held until 06:45 and the next plan is asked at 06:43, so a solve of more than two minutes lands too late; at 30 min it is held until 07:15 and not until 07:28. The plan in force has its postponed heat in the first open step: 0, 0, 3.0, 3.0 kW.
Who meets it: a home at 15 min on a slow computer, in every cycle whose solve is longer than what is left of the step; every home after ONE failed solve, for up to 15 minutes and the time of the solve (the note says "fails for over an hour"). The pump then runs at least its shortest run.
Should: count from the asking, `ceil((taken_at - start + 2 * interval) / step)`; both are arguments of `fold` already.

## 3. The way the note gives for keeping a limit alive makes it end after 30 minutes. Blocking (question 1 to the owner rests on it). 01:12, run 01:24
Question 1: "6 hours for a helper, 30 minutes for a polled sensor; one meant to stand must be written again at least every 6 hours". `inputs.source_polls` calls a source polling from the first time it repeats a value it already holds, and remembers it. Writing the same limit again IS that. So the first renewal moves the helper from 6 hours to 30 minutes, for good.
Should: one age limit for both (the prototype has 360 in both tables; the text and the question must say the same), and a test that renews an unchanged limit and reads it 5 hours later.
Run with the note's two limits: written once 360 min; the same value written again 30 min; a later new value that is never repeated, still 30 min.

## 4. A dead thermometer beside the humidity sensor raises the floor to the target within a day. Must be settled. 01:24
Prototype, `coordinator.py`: `reader.read(CONF_INDOOR_HUMIDITY_TEMP_ENTITY).ok_value or ...room_temperature`. Set but dead, the humidity of a cool room is paired with the warmth of the living room: the very pairing this group removes. (`or` does the same to a reading of 0.0.)
Run: cellar, 65 % beside 16 °C, 0 °C outside: floor 17.1. Its thermometer dead for 12 h: 19.8; 24 h: 21.4; 48 h: 22.8, held at the target. The house heats at the target all day and nobody is told why.
Should: set and not live, nothing is taken in and there is no floor, as for a dead humidity sensor; only an UNSET field takes the room temperature.

## 5. A limit in a helper without a unit is no limit, and nobody is told. Must be settled. 01:24
`inputs.normalize_power_kw` answers None without a unit, and a number helper has none unless its owner types one. Run: a helper at "2" reads None. The note says only "kW or W, by its unit". The same silence holds when the limit has ended by age.
Should: the options page refuses an entity whose unit is not a power's, and the plan sensor says which limit it holds now, or why none (no unit, too old, unavailable).

## 6. A measuring experiment runs straight through the limit. Blocking. 01:28
`sysid.hold_reason` (sysid.py:1823) stands an experiment down inside a silent or Off window because its action replaces the plan's and "would not honour" it (its own text). The fit, the ceiling probe and the power sweep command their level, the probe the pump's maximum, through `pump_arbiter._experiment_kw` before the plan is read. The outside limit is in no such exit: neither `sysid.py` nor `pump_arbiter.py` is in the prototype or in the note's sites.
Who meets it: every home that lets the optimizer measure its house, on the night an automation sets 0 kW for the car: the pump runs at the probe's level for hours, and the plan sensor says "stopped by the limit".
Should: one exit beside `quiet_reason`: an experiment stands down while an outside limit stands, and none starts under one. Test: a started probe, limit set to 0, next cycle stands it down.
Ask for the note too: does a person's boost (`boost.overlay`, the pump's maximum) pass the limit? One line; today it passes the fuse plan as well.

## 7. What is the limit a limit on? Note for the builder, one sentence in the note. 01:28
A plan step is a quarter of an hour's mean. A modulating pump steered by its water set-point only, or an on/off pump left on "automatic", may draw more than the step asks for (R13-SEAM-POWER-LOOP measured a pump that held 3.9 kW on an ask of 0.6). The silent windows have `silent_unenforceable` for this; the limit has nothing. Should: say in the help text that the limit is what the plan may ask for, and that only a pump stopped by it is certain to draw less.

