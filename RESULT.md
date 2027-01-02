INCOMPLETE
R13-SEAM-READINGS, live review. Head seen last: 0dfe02bbf067 (2 January 00:23Z). Merge base of its own commits: 397aae14c6. No `Fix done` yet.

## Findings (FOUND.tsv has the text, the head and the run that settled each)
1, 5, 6 blocking, 2, 3, 4, 7 notes, 8 a remark for the squash: all sent while the fixer built, all settled at 0dfe02bbf067 by my own runs. 9, a note, sent 00:31Z: open.

## Every sensor: how old it may be (minutes, reports on change / polls) -> what stands in for it. Same at base and head unless a difference is named below
- Outdoor 180/180 -> the forecast's hour. Solar meter 90/90 -> the forecast's radiation, else 0. Indoor 360 -> mean of the room thermostats, else the plan's own value; learners stop.
- Lower floor 360 -> room temperature. Floor return 360 -> the slab as the model runs it. Buffer 360, hot water 360 -> the kept or planned level; the hot water entity shows none.
- Pump power none/30, over 60 kW refused -> no draw known. House power 24 h by its own record/30 -> no other load. Energy counters none/180. Panels' production 30, quiet on change -> none.
- Mode none/60, duty 30/30, defrost, online, backup heater, booster, capacity limit 30/30, fault 60 -> not known. The 30 minutes on the heat flags are the owner's ruling (#4493), the same at both ends.
- Supply, return, house flow, supply and return, COP, compressor speed none/30 -> none. Buffer's room 360 -> the configured tank room temperature. Cold water none/1440 -> 10 C. Indoor humidity 360/120 -> no mould floor.
- Valve target none -> the configured target. Valve outlet, wood tank probes, stove or flue sensor 60 -> none. Room source: surface 360/60, power none/60, its flag no limit.
- Grid fee, export price none/1560, second source's cost none/1560, its season switch no limit -> no fee, the configured price, the configured cost.

## Differences between base and head, each followed to the plan, the store or the page
1. House power that reports only on change: believed for ever -> refused after a day at one figure over 100 W and over ten of the meter's own steps, or twice its longest stand, and named.
2. A dead sensor of a function that is off: named -> not named (the table of slots); nothing but the notice changes, the reading is still delivered.
3. Compressor speed: the sensor and the number each have their own name; a number beside a live sensor is named only when it is gone.
4. A lost valve target: last value for ever -> the configured target. 5. A lost hot water sensor: last value shown -> none.
6. Outdoor humidity: the nearest forecast hour, however old -> the hour that covers now, none past the forecast's end.
7. A later zone without a thermometer: never read -> the mean of its own rooms, by quorum for the plan; learners take it only while all its rooms read. The first zone falls back to its rooms for the plan alone.
8. A heat meter that does not see hot water: its reading used in a hot water run -> none, and the store's learner gets a known zero.
9. Panels' forecast or production over 1000 kW: used -> refused and named. 10. Supply water under 0 C into the curve's bias: used -> refused.
11. The pump meter fails at a cycle's close: no mean -> the mean of what was metered, where that is half the cycle or more.
12. The slab: seeded on last cycle's signals, judged on this one's -> one verdict on this cycle's. 13. Every reader is handed its caller's clock; some fell back to the host's. 14. A stove's stored peak is held to its rating.
With every sensor live no field given to the solve differs; of 511 failing cells (sensor by kind of failure, p_table at 79d4844077) 447 are the same at both ends, the other 64 are these.

## Run by me at 0dfe02bbf067 (probes/ on this ref)
- p_silence, p_live_house, p_house_meter: no live sensor refused or named in 12 h of steady running; a house meter dead at 6.4 kW believed 24 h; five live house meters, among them one in whole kilowatts, never refused.
- p_dead_room: no lift from a dead thermostat of a zone. p_freq: as at the base but for the number beside a live sensor.
- p_switches: 49 sensors against 22 houses with one function off: one wrong notice left (finding 9). p_matrix (48 drawn houses, 1ca22823c6), p_off2, p_off3: no row hides a sensor the plan stands on.
- p_return: the learned loss moves the same whatever the thermostats read. p_solves: real solves of the houses of findings 5, 7 and 9.
- The finders' harnesses of the group's findings (at 79d4844077): each moves as the brief asks; their null controls hold.

## Not settled, or not read
- Solar meter: no upper limit at either end (1 000 000 W/m2 is taken; it reaches the plan only without a weather forecast, else the display and the learners' sun gate). The plan's line can be read as asking for it; the change claims it only for the panels.
- After a restart of Home Assistant the house meter's record starts again, so a meter that died before it is believed for ever; the docs say so.
- The stove sensor as an on/off entity was not run. The scoped gate, the mutation table and the closures wait for `Fix done`.
