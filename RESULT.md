Done
# Live design review: R13-CAPS-AND-FLOORS

Design review: revise f46194f268ee438bac48d969fd3003ee950d7896 (architecture-unsound, class-open, harness)

Read at 8aa37c20da41; the head above adds seven rows and three sentences and settles none of these points. "Run" is run on `prototype.patch` on 1b13ad5447, "code" is read only. Each point in full is in FOUND.md beside this file, under the number given as #.

## To change, by weight
1. **Renewing a limit shortens it from 6 hours to 30 minutes** (#1, harness). Who: everyone who follows question 1's own advice. `inputs.py:367` takes a repeated value for a polling source and remembers it. The prototype has 360 minutes in both tables, so no arm shows it. Should: one age for this key in note, question and prototype; a test that renews an unchanged limit and reads it 5 hours later. Run.
2. **The tank's floor gets a second owner** (#3, #8, architecture-unsound). `ceilings.relieved` asks for the tap minimum at every step; the solver (`dhw_planner.py:850`) asks for 20 °C outside the hot-water windows and plans no hot water where it is blocked. Who: a pump in a mode without hot water, tank 30 °C, limit 0 kW: the rooms, at 21, are heated with 3.5 kW in each of the first four steps, as long as the mode stands. A tank at 41 °C at 23:00 does the same. In closed loop, one night and one day with the default windows, it does not show. Should: the solver's own requirement, step by step. Run.
3. **A measuring experiment runs through the limit** (#2, class-open). Who: a home with a measurement armed or running when 0 kW is set. `sysid.py:1823` stands it down for silent and Off windows, because its action replaces the plan's; the limit is no reason there, and the file is not among the note's sites. Should: a third reason; no experiment starts under a limit. Run: `hold_reason` answers "inside a quiet off window" there, and nothing with the limit's entity set; its arguments cannot carry the limit.
4. **A dead thermometer beside the humidity sensor brings the wrong pair back** (#4, class-open). Who: a humidity sensor in a cool room. Set but dead, the prototype takes the living room's warmth: the floor goes from 17.1 to 21.4 °C in 24 hours and 22.8 in 48. Should: take nothing in, the mean stands; only an unset field takes the room. Run.
5. **One failed solve lets the pump start under the limit** (#6, harness); at an interval of 15 minutes a solve over two minutes does. The note says "fails for over an hour". `ceilings.fold` counts from the step's start: asked at 06:28 the limit ends at 07:15, and the plan has its postponed heat there. Should: count from the asking. Run.
6. **A source that writes every few seconds keeps the solver running** (#10). Who: a home with a load balancer, on a small computer. "As the away entities do" asks for a plan on every change. Should: only when the step in force breaks the new limit, or a limit that binds it is lifted. Code.
7. **"The setting explained" has no place in the shape** (#11). It is the third part of the mold guard's item. Should: the sentence itself, where it stands, one example.

## Decisions, no revise points
- `decision: owner`, question 2. It says "passed for some hours" and "leaves the rooms cold". The note's own rows say: a standing 0.5 kW is passed for 21.5 of 48 winter hours by the on/off pump, for 35.5 with two floors, and the bill goes from 83 to 112 SEK; the modulating pump obeys and the rooms fall to 14.8 °C, with two floors to 9. My own run, a day on which the pump never stops without a limit, 0 kW from 10 to 16: 3.5 kW in 6 of 12 half-hours, coldest room 19.25 (floor 19). These figures belong in the question, cost and hours over the limit in Table 1.
- `decision: owner`. Does a person's boost pass the limit? The note is silent; today a boost takes the pump's maximum past the fuse guard's ceiling too. Recommended: the limit stands above it and the boost says why the pump waits, since such a limit may protect a main fuse.

## Notes for the fixer
- Carry: R13-CAPS-AND-FLOORS (item idea:power-limit). A number helper without a unit is no limit, and nobody is told, nor when a limit has ended by age. Refuse it in the form; the plan sensor says which limit it holds, or why none (#7). Run.
- Carry: R13-CAPS-AND-FLOORS (item idea:power-limit). The notice is tied to one plan, so it comes and goes with the pump's starts (14 in two days). Tie it to "a limit under the lowest level stands"; R13-SEAM-NOTICES and R13-MESSAGE-PATH own its lifetime and its text (#9). Code.
- Carry: R13-CAPS-AND-FLOORS (item idea:power-limit). Say in the help text that the limit holds the plan's quarter-hour mean, not the pump's own draw (#12). Code.
- Carry: R13-CAPS-AND-FLOORS (item idea:power-limit). No arm has the weekly hygiene cycle under a limit that always stands. Not run.
- Carry: R13-CAPS-AND-FLOORS (item plan:mold-guard). A stored time ahead of the clock stops the mean until the clock has caught up (#13, with four more). Code.

## Followed and found right
- One channel for every ceiling, each with its reason; the old second rule goes.
- The stopped house's forecast carries the free heat (fire, air-to-air, second source). Bounds per zone group fit the heated mask. The lowest level of an on/off pump is the solver's own.
- A steady humidity gives today's floor to the last bit; the mean is read at the store's load, never at a rollback.
- A night of 0 kW in closed loop, on/off pump, default windows: nothing drawn from 23 to 04, then 3.5 kW from two hours before the morning window; coldest room 18.91 °C, the tank never under 45.2 in its windows.

## Unread
The notice, the options page and the re-plan on a change are not in the prototype. R13-SEAM-NOTICES and R13-SETTINGS-TABLE not read in full. No zone groups, no slow machine.
