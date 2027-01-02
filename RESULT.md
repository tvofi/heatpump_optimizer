Done
# Live design review: R13-CAPS-AND-FLOORS

Design review: revise 9938aaf5c6ecda395bf5e38ee5dce7a990f676c2 (class-open)

This head answers the first seven points, sent while the design was made; I hold them settled (below). Three are left. Each is one sentence in the note and a line or two in the code, and none changes the shape: an orchestrator may as well rule them carried to the builder. Details and runs: FOUND.md beside this file, numbers as #.

## To change
1. **Blocked hot water lifts the ceiling for the rooms** (#8, class-open). Who: a pump whose mode makes no hot water, its tank cold for that reason. `ceilings.relieved` asks the tank whatever the pump may do; `dhw_blocked` is not read. Inside the hot-water windows and two hours before them the limit is then no limit. Run on this head, 17:00, rooms 21.0 (floor 19), tank 30 °C, hot water blocked, limit 0 kW: ceilings 3.5, 3.5 where the limit says 0. In that plan the rooms wait for a cheaper hour all the same; on the head before, at 23:00, they were heated with 3.5 kW in each of the first four steps. Should: ask the tank only where hot water may be made, and the rooms only where heating may; one test each.
2. **A source that writes every few seconds keeps the solver running** (#10). Who: a home with a load balancer, on a small computer. "A change of the limit asks for a new plan, as the away entities do": an away entity changes twice a week. Should: ask only when the step in force breaks the new limit, or when a limit that binds it is lifted. Code.
3. **"The setting explained" has no place in the shape** (#11). It is the third part of the mold guard's item. Should: the sentence itself, where it stands, one example of what the factor does to the floor.

## Decisions, no revise points
- `decision: owner`. "The pump may pass a limit it cannot run under" is ruled by the lead on a text without its figure. The design's own rows: a standing 0.5 kW is passed for 21.5 of 48 winter hours by the on/off pump, for 35.5 with two floors, and the bill goes from 83 to 112 SEK. The modulating pump obeys, and the rooms fall to 14.8 °C, with two floors to 9. My own run (the head before), a day on which the pump never stops without a limit, 0 kW from 10 to 16: 3.5 kW in 6 of 12 half-hours, coldest room 19.25 (floor 19).
- `decision: owner`. "A person's boost passes the limit" is now in the note, and not in the list of what was decided in the owner's place. Such a limit may protect a main fuse, and a boost takes the pump's maximum.

## Notes for the fixer
- Carry: R13-CAPS-AND-FLOORS (item idea:power-limit). The note takes the span from `plan_stale_limit_minutes`; the prototype writes its rule out again in `ceilings.fold`. `ceilings` cannot import the coordinator: hand the value over with the readings, or move the rule.
- Carry: R13-CAPS-AND-FLOORS (item idea:power-limit). The notice is tied to one plan, so it comes and goes with the pump's starts (14 in two days). Tie it to "a limit under the lowest level stands"; R13-SEAM-NOTICES and R13-MESSAGE-PATH own its lifetime and its text (#9).
- Carry: R13-CAPS-AND-FLOORS (item idea:power-limit). No arm has the weekly hygiene cycle under a limit that always stands.
- Carry: R13-CAPS-AND-FLOORS (item plan:mold-guard). A stored time ahead of the clock stops the mean until the clock has caught up (#13, with four more).

## Settled on this head (read in note and prototype)
Renewal: a helper is never judged polled. The span is counted from the asking and lasts as long as the plan may. The tank's floor is the solver's, with its windows, from one function. A dead thermometer takes nothing in. No unit is refused and the plan sensor says why there is no limit. Experiments stand down. The help text says what the limit limits.

## Followed and found right
- One channel for every ceiling, each with its reason; the old second rule goes. The stopped house's forecast carries the free heat. Bounds per zone group fit the heated mask. The lowest level of an on/off pump is the solver's own.
- A steady humidity gives today's floor to the last bit; the mean is read at the store's load, never at a rollback.
- A night of 0 kW in closed loop (the head before), on/off pump, default windows: nothing drawn from 23 to 04, then 3.5 kW from two hours before the morning window; coldest room 18.91 °C, the tank never under 45.2 in its windows.

## Unread
The rows new in this head (zone groups, 90 minutes) were read, not repeated. The notice, the options page, the experiments' exit and the re-plan on a change are not in the prototype. No slow machine.

Left: the three points to change, one sentence each in the note, or a ruling that the builder carries them; the two decisions for the owner; the rows new in this head repeated by someone other than their author.
