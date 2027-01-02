The plan sensor now carries `zones` (per zone group: limits, temperature, its age and whether a thermometer measured it, verdict, call share) and `zone_forecast` (each group's planned air), in the shape the card's fixture holds and `tests/features_surface.py` checks against the producer's declared type. `apply_topology` accepts a zone box's position. The zone rows' target, floor and ceiling are the ones the solve holds now (away, economy, open window, holiday). The card draws and stores positions below 2000 when the drawing is taller than that, and its layout verdict names a zone by its label. D5-s4-01.

Closes #5761

## Head

71d1e76df450a3cf8c709635dac18858122c1b5d

## Mutation proof

Main's production code under this head's tests/features_surface.py: six checks fail ("card reads zones, which the plan sensor does not publish", the five zone-row checks) and the script then stops at the missing `rooms.zones_published`. Mutation pins for 13 new sites are not yet judged (PINS.txt on the result ref).

## Null control

Plan-sensor attributes and payload keys over twelve kinds of house (plain, hot water, buffer, combi, wood tank, two floors, four valve modes, two and three zone groups), clock frozen: main against main is identical; main against this head differs only on the two zone-group houses, by `zones`, `zone_forecast` and the `zones` payload key. The finder's probe `zone_group_box_position_is_refused` reads 1 on main and 0 here.

## Figures

none

## Architecture score

`python3 tools/audit/archscore/score.py --diff origin/main HEAD`: Architecture score: dS +0.0000 NULL

## Red checks

The red-history of this branch was not read in the box that built it.

## Forward-carry

R13-SEAM-READINGS: zones made on the options page have no sensor of their own, so every zone but the first is published `measured: false` (D17-s1-03, on main). That group changes `inputs.read_groups` to average a zone's rooms; this branch made it return (temperature, age). Whoever lands second owes an age for a mean of rooms (the oldest reading's) and a test with zones made by `zone_answers.build_groups`. Carry: R13-SEAM-READINGS

Second reader's findings on this head's behaviour (probe/pre-t-par-c-nzone-publish), older than this change and now visible: the indoor thermometer is given to the first listed zone without its own (C1); after a restart with late thermometers a zone nothing reads starts at the built-in 21 C (C2). Carry: R13-SEAM-READINGS

Roster carry, "a merge with the seam readings can read an age as a learner's yes or no without an error": fixed in this change, as `inputs.read_groups` now returns three fields per group (value, age, problem), so code unpacking a pair raises. The second to land owes one named shape.

Not built, left out of this group's code: `ZoneGroupTempSensor` (a temperature sensor per zone, so a zone without a thermometer has no history) and the `zone_identifiability` diagnostics, the other two pieces of R12-NZONE-CYCLE-SURFACE Part 3, which the plan lists as absorbed here. The group's brief names neither; no owner for them is assigned yet.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
