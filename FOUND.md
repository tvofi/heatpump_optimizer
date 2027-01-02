# Found while reading design/r13-caps-and-floors at 8aa37c20da41 and f46194f268ee (live design review), final

Answered by the design at 9938aaf5c6ec: 1, 2, 3, 4, 6, 7, 12 (there numbered 3, 6, 1, 4, 2, 5, 7). Open: 5 (a decision), 8, 9, 10, 11, 13.

By weight. "Run" is run on the prototype, "code" is read and not run. Lines are of the measuring head 1b13ad5447 unless the prototype is named.

## 1. The way the note gives for keeping a limit alive makes it end after 30 minutes. Blocking: question 1 rests on it. Run.
Question 1: 6 hours for a helper, 30 minutes for a polled sensor, and "one meant to stand must be written again at least every 6 hours". `inputs.source_polls` (inputs.py:367) calls a source polling from the first time it repeats a value it already holds, and remembers it. Writing the same limit again IS that.
Run with the note's two ages: written once 360 min; the same value written again 30 min; a later new value that is never repeated, still 30 min. Renewed every hour, the limit holds half of each hour.
Should: one age for this key in both tables. The prototype has 360 in both, so no arm can show this; note, question and prototype must say the same. Test: renew an unchanged limit, read it 5 hours later.

## 2. A measuring experiment runs straight through the limit. Blocking. Run on `hold_reason`, the rest code.
`sysid.hold_reason` (sysid.py:1823) stands an experiment down inside a silent or Off window, because its action replaces the plan's and "would not honour" it (its own text). The fit, the ceiling probe and the power sweep command their level through `pump_arbiter._experiment_kw` before the plan is read; the probe's is the configured maximum. The outside limit is in no such exit, and `sysid.py` is neither in the prototype nor among the note's sites.
Who meets it: a home with a measurement armed or running when its automation sets 0 kW for the car. The plan says "stopped by the limit", the pump runs at the experiment's level; a sweep runs for hours.
Should: one exit beside `quiet_reason`: an experiment stands down while an outside limit stands, and none starts under one. Test: a started probe, limit set to 0, the next cycle stands it down.
For the note too: does a person's boost (`boost.overlay`, the pump's maximum) pass the limit? Today it passes the fuse guard's ceiling. One line, either way.

## 3. The tank's floor gets a second owner, and the limit gives way for water nobody is promised. Must be settled, with 8. Run; narrowed.
`dhw_planner.py:850` is the floor the solver plans the tank by: the tap minimum inside the hot-water windows, `dhw_idle_min_temp` (20 °C as shipped) outside them. `ceilings.relieved` (prototype) tests the tap minimum at every step.
Run, one plan, on/off pump of 3.5 kW, default windows, 23:00, rooms 21.0 (floor 19), limit 0 kW: tank 50: ceilings 0, 0. Tank 41 or 38: ceilings 3.5, 3.5 and 3.5 kW planned in each of the first four steps, the plan of a house with no limit, while the solver's own tank floor is 20 °C until the morning window.
Narrowed: in closed loop it does not show, neither over that night nor under 0 kW from 10 to 16: the tank stays over 50 °C by day and leaves the evening window at 45 °C or more, and the design's rule and the solver's own floor give the same runs. It needs a tank under the tap minimum outside its windows: a small tank, a large draw, one window a day. See 8: the same line, for a home that has it all the time.
Should: the floor the solver itself holds the tank to, step by step (windows, away minimum), read from its one owner.

## 4. A dead thermometer beside the humidity sensor brings the wrong pair back. Blocking. Run.
Prototype, `coordinator.py`: `reader.read(CONF_INDOOR_HUMIDITY_TEMP_ENTITY).ok_value or ...room_temperature`. Set but dead, the humidity of a cool room is paired with the warmth of the living room: the pairing this group removes. (`or` does the same to a reading of 0.0.)
Run: cellar, 65 % beside 16 °C, 0 °C outside: floor 17.1. Its thermometer dead for 12 h: 19.8; 24 h: 21.4; 48 h: 22.8, held at the target. The house heats at the target all day and nobody is told why.
Should: set and not live, nothing is taken in and the mean stands, as for a dead humidity sensor; only an UNSET field takes the room temperature.

## 5. Question 2 does not carry its figure. For the owner. From the design's own rows.tsv.
"The limit is passed for some hours." In the two winter days a standing limit of 0.5 kW on the on/off pump is passed for 21.5 of 48 hours (75.2 kWh at 3.5 kW), with two floors for 35.5. With no limit the first house runs 24.5 hours. Its bill goes from 83 to 112 SEK and its coldest room from 20.1 to 18.7 °C; ignoring the limit costs 84 SEK.
My own run, a day so cold that the pump without a limit never stops, 0 kW from 10 to 16: 3.5 kW in 6 of the 12 half-hours, coldest room 19.25 °C (floor 19). The room never came nearer than 0.25 K, and the limit was passed for half its time.
Should: cost and hours over the limit as columns of Table 1, the figure in question 2, and a row for two floors with no limit. (The harness pump is 3.5 kW, the text says 3.)

## 6. One failed solve, or a slow one at an interval of 15 minutes, lets the pump start under the limit. Must be settled. Run.
`ceilings.fold` counts the span from the START of the running step, not from the asking. On the real coordinator, asked at 06:28, limit 0 kW: at an interval of 15 min the limit is held until 06:45 and the next plan is asked at 06:43, so a solve of more than two minutes lands too late; at 30 min it is held until 07:15 and not until 07:28. The plan in force has its postponed heat in the first open step: 0, 0, 3.0, 3.0 kW.
Who meets it: a home at 15 min on a slow computer; every home after ONE failed solve (the note says "fails for over an hour"). The pump then runs at least its shortest run.
Should: count from the asking, `ceil((taken_at - start + 2 * interval) / step)`; both are arguments of `fold` already.

## 7. A limit in a helper without a unit is no limit, and nobody is told. Must be settled. Run.
`inputs.normalize_power_kw` answers None without a unit, and a number helper has none unless its owner types one. Run: a helper at "2" reads None. The same silence holds when the limit has ended by age: the reading goes through a reader whose health nobody reads.
Should: the options page refuses an entity whose unit is not a power's, and the plan sensor says which limit it holds now, or why none (no unit, too old, unavailable).

## 8. A blocked hot water lifts the ceiling for the rooms. Blocking, with 3. Run.
`relieved` asks the tank whatever the pump may do; `dhw_blocked` is not read. Who meets it: a pump whose mode does not make hot water, and whose tank is cold for that reason.
Run, one plan, 23:00, rooms 21.0 (floor 19), limit 0 kW, hot water blocked, tank 30 °C: ceilings 3.5, 3.5; heating 3.5 kW in each of the first four steps, hot water 0. The same with the tank at 50 °C: 0, 0. So the limit is no limit, for water this pump will not make, for as long as the mode stands.
Should: one question to the tank, the solver's own (`_dhw_requirement`: windows, away, blocked), for 3 and 8 alike.

On the head 9938aaf5c6ec, whose tank floor follows the windows: 17:00, the same house, tank 30 °C, hot water blocked: ceilings 3.5, 3.5, and no heating in the first four steps at that hour's price. So the limit is still lifted inside the windows and two hours before them, no longer all night.

## 9. Who is told, and how often. Must be settled. Code.
"One repair notice while it is set" (`power_limit_gives_way_at`) is a fact of one plan: it comes when the house nears its floor and goes when the pump has run. In the standing-limit arm the pump starts 14 times in two days. Should: the notice follows "a limit under the lowest level stands". The note names neither R13-SEAM-NOTICES (raised with its entry, kept over a reload) nor R13-MESSAGE-PATH (one table of messages).

## 10. A source that writes often keeps the solver running. Must be settled. Code.
"A change of the limit asks for a new plan, as the away entities do." A load balancer writes a new figure every few seconds; between it and one solve after another stand only the ten seconds of the refresh's own pause and one trailing solve. Should: ask for a plan only when the step in force breaks the new limit, or when a limit that binds it is lifted.

## 11. "The setting explained" has no place in the shape. Must be settled.
The mold guard's item has three parts: its own temperature, a slow mean, the setting explained. The third has no text and no place in the note. Should: the sentence itself, where it stands, with one example of what the factor does to the floor.

## 12. What is the limit a limit on? One sentence in the note. Code.
A plan step is a quarter of an hour's mean. A modulating pump steered by its water set-point only, or an on/off pump left on "automatic", may draw more than the step asks for (R13-SEAM-POWER-LOOP measured 3.9 kW held on an ask of 0.6). Silent windows have `silent_unenforceable` for this; the limit has nothing. That design also leaves one question to this group: "what such a limit means" while the pump holds a level above it.

## 13. Smaller, for the builder. Code.
- `relieved` is called before `_held_reference` replaces the state of a held start: such a what-if judges "short" on another house than it solves.
- `MoistureMean.restore` with a time ahead of the clock stops the mean until the clock has caught up.
- A what-if's own `power_cap_kw` under the lowest level gets no relief: "what if the limit were 0.5" answers something else than the limit does.
- A source unavailable for the moment of one solve gives an unlimited plan (a restart, a radio). Say that it is meant, or keep the last value for the rest of its age.
- The two new option keys need their rows in R13-SETTINGS-TABLE and R13-INPUT-RANKING.
