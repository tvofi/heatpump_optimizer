INCOMPLETE
# Live design review: R13-CAPS-AND-FLOORS, design/r13-caps-and-floors at 8aa37c20da41, state of 01:36 UTC

Leaning to `revise`, on points 1 to 5. Each point in full, with its run, is in FOUND.md beside this file, same numbers. "Run" is run on the prototype on 1b13ad5447, "code" is read only.

## Findings by weight
1. **Renewing a limit shortens it from 6 hours to 30 minutes.** Who: anyone who follows question 1's own advice. `inputs.py:367` takes a repeated value for a polling source. Should: one age in both tables. Run.
2. **A measuring experiment runs through the limit.** Who: a home with a measurement armed when 0 kW is set. `sysid.py:1823` stands down for silent and Off windows only. Should: the limit is a third reason. Code.
3. **The tank's floor gets a second owner.** Who: a home whose tank is let down outside its hot-water windows. `ceilings.relieved` tests the tap minimum at every step, the solver (`dhw_planner.py:850`) 20 °C outside them. At 23:00 with the tank at 41 °C a limit of 0 kW is no limit. Should: the solver's own floor. Run on one plan; over one night in closed loop it does not show.
4. **A dead thermometer beside the humidity sensor brings the wrong pair back.** Who: a humidity sensor in a cool room. Floor 17.1, after 24 h 21.4, after 48 h 22.8 °C. Should: take nothing in. Run.
5. **Question 2 lacks its figure.** `decision: owner`. A standing 0.5 kW is passed for 21.5 of 48 hours, 35.5 with two floors; the bill 83 to 112 SEK. From the design's own rows.
6. **One failed solve lets the pump start under the limit**; at 15 minutes a slow solve does. `ceilings.fold` counts from the step's start. Should: from the asking. Run.
7. **A helper without a unit is no limit, and nobody is told**, nor when it has ended by age. Should: refuse it in the form; the plan sensor says which limit it holds or why none. Run.
8. **A blocked duty lifts the ceiling for the other one.** Code, being run.
9. **The notice is tied to one plan**, so it comes and goes; R13-SEAM-NOTICES and R13-MESSAGE-PATH are not named. Code.
10. **A source that writes every few seconds keeps the solver running.** Code.
11. **"The setting explained" has no place in the shape.**
12. **The note does not say what the limit is a limit on** (the plan's quarter-hour mean, not the pump's draw). Code.
13. Five smaller notes for the builder.

## Followed and found right
- One channel for every ceiling, each with its reason; `capped_floors` is the old second rule, and it goes.
- The stopped house's forecast carries the free heat (fire, air-to-air, second source): it is in the weather both read.
- Bounds per zone group fit the heated mask; the lowest level of an on/off pump is the solver's own.
- A steady humidity gives today's floor to the last bit; the mean is read at the store's load and never at a rollback.
- A night of 0 kW in closed loop, on/off pump, default windows: nothing drawn from 23 to 04, 3.5 kW from two hours before the morning window, coldest room 18.91 °C (floor 19), the tank never under 45.2 °C in its windows.

## Unread
The notice and the options page are not built. Not read: R13-SEAM-NOTICES and R13-SETTINGS-TABLE in full.
Left: one day in closed loop for point 3, one plan for point 8, whether the design's head has moved, the verdict line.
