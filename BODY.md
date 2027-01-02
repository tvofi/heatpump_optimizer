The plan sensor now carries `zones` (per zone group: limits, temperature, its age and whether a thermometer measured it, verdict, call share) and `zone_forecast` (each group's planned air), in the shape the card's fixture holds and `tests/features_surface.py` checks against the producer's declared type. `apply_topology` accepts a zone box's position. The zone rows' target, floor and ceiling are the ones the solve holds now (away, economy, open window, holiday). The card draws and stores positions below 2000 when the drawing is taller than that, and its layout verdict names a zone by its label. D5-s4-01.

Closes #5761

## Head

29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14

## Mutation proof

Main's production code under this head's `tests/features_surface.py`: six checks fail ("card reads zones, which the plan sensor does not publish", the five zone-row checks) and the script then stops at the missing `rooms.zones_published`. All 13 new mutation sites added against `origin/main` (`463533c559bff0b71d7bbfaf04ce4f56f1624565`) were judged individually with `tests/mutation_table.py --anchor` and pinned under `tests/mutation_ledger/killed_by/`: 10 killed directly (`tests/guard_pins.py`, `tests/features_inputs.py`, `tests/features_surface.py`), and 3 (`published_plan.py:_zone_columns`, `rooms.py:zones_published` empty-group guard and short-readings bound) killed after adding two checks in `tests/features_surface.py`. `tests/mutation_table.py --scope changed --base origin/main --max 0` passes at this head with 0 unpinned sites of 13370 candidate sites.

## Null control

Plan-sensor attributes and payload keys over twelve kinds of house (plain, hot water, buffer, combi, wood tank, two floors, four valve modes, two and three zone groups), clock frozen: main against main is identical; main against this head differs only on the two zone-group houses, by `zones`, `zone_forecast` and the `zones` payload key. The finder's probe `zone_group_box_position_is_refused` reads 1 on main and 0 here.

## Figures

none

## Architecture score

`python3 tools/audit/archscore/score.py --diff origin/main HEAD`: Architecture score: dS +0.0014 IMPROVES (`coord_footprint 2079 -> 2077  +0.0014`).

## Red checks

- `tests/card.mjs`: `layoutArrange stays bounded` (`dt < 2000` ms) failed once under load; passed on retry (`ALL CARD CHECKS PASSED`).
- `tests/entities.py`: `reads the cached bytecode` failed once when `PYTHONDONTWRITEBYTECODE=1` was set; passed with `PYTHONDONTWRITEBYTECODE` unset (`ALL 3527 ENTITY CHECKS PASSED`).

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
