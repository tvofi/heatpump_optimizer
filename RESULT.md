INCOMPLETE
R13-SEAM-READINGS, live review. Head seen last: b2d985776f4c (2 January 01:27Z); its own commits stand on 08c11494b81c, before that on 397aae14c6. No `Fix done` yet.

## Findings (FOUND.tsv has the text, the head and the run that settled each)
1, 5, 6 blocking; 2, 3, 4, 7, 9, 10, 11, 12 notes; 8 a remark for the squash. All sent while the fixer built, all settled by my own runs: 1 to 10 at 044abdd3fafb, 11 and 12 at b2d985776f4c. None is open.

## Every sensor: how old it may be (minutes, reports on change / polls) -> what stands in for it. Same at base and head unless a difference is named below
- Outdoor 180/180 -> the forecast's hour. Solar meter 90/90 -> the forecast's radiation, else 0. Indoor 360 -> mean of the room thermostats, else the plan's own value; learners stop.
- Lower floor 360 -> room temperature. Floor return 360 -> the slab as the model runs it. Buffer 360, hot water 360 -> the kept or planned level; the hot water entity shows none.
- Pump power none/30, over 60 kW refused -> no draw known. House power 24 h by its own record/30 -> no other load. Energy counters none/180. Panels' production 30, quiet on change -> none.
- Mode none/60, duty 30/30, defrost, online, backup heater, booster, capacity limit 30/30, fault 60 -> not known. The 30 minutes on the heat flags are the owner's ruling (#4493), the same at both ends.
- Supply, return, house flow, supply and return, COP, compressor speed none/30 -> none. Buffer's room 360 -> the configured tank room temperature. Cold water none/1440 -> 10 C. Indoor humidity 360/120 -> no mould floor.
- Valve target none -> the configured target. Valve outlet, wood tank probes, stove or flue number 60 -> none; a stove flag no limit. Room source: surface 360/60, power none/60, its flag no limit.
- Grid fee, export price none/1560, second source's cost none/1560, its season switch no limit -> no fee, the configured price, the configured cost. Panels' forecast lists 1440 -> the built-in model.

## Differences between base and head, each followed to the plan, the store or the page
1. House power that reports only on change: believed for ever -> refused after a day at one figure over 100 W and over ten of the meter's own steps, or twice its longest stand, and named.
2. A dead sensor of a function that is off: named -> not named (the table of slots); nothing but the notice changes, the reading is still delivered. Cold water, buffer's room, humidity, fee and prices are read by this record alone where they are off, so their age leaves the list of ages too.
3. Compressor speed: the sensor and the number each have their own name; a number beside a live sensor is named only when it is gone.
4. A lost valve target: last value for ever -> the configured target. 5. A lost hot water sensor: last value shown -> none.
6. Outdoor humidity: the nearest forecast hour, however old -> the hour that covers now, none past the forecast's end.
7. A later zone without a thermometer: never read -> the mean of its own rooms, by quorum for the plan; learners take it only while all its rooms read. The first zone falls back to its rooms for the plan alone.
8. A heat meter that does not see hot water: its reading used in a hot water run -> none, and the store's learner gets a known zero.
9. Panels' production over 150 kW: used -> refused and named. A forecast list with one value over 150 kW: used -> refused whole, the built-in model stands in, the options page refuses it. 10. Supply water under 0 C into the curve's bias: used -> refused.
11. The pump meter fails at a cycle's close: no mean -> the mean of what was metered, where that is half the cycle or more. One that falls silent is not metered since its last change: no mean, as at the base.
12. The slab: seeded on last cycle's signals, judged on this one's -> one verdict on this cycle's. 13. Every reader is handed its caller's clock; some fell back to the host's. 14. A stove's stored peak is held to its rating.
With every sensor live no field given to the solve differs, nor in any of 511 failing cells of one cycle (p_table, cmp_rows): 476 are the same at both ends, 35 differ only in what is named, aged or read (compressor speed, humidity with the mould guard off, production over the limit, the pump meter's last reader). Golden comparison of the own commits at 742df3265f: 57 of 57 unmoved.

## Run by me (probes/ on this ref), at 044abdd3fafb unless said
- p_switches: 49 sensors against 23 houses with one function off: no dead sensor is named that moves nothing. p_named, p_off2, p_matrix (96 drawn houses, half of them at 1ca22823c6): no row hides a sensor the plan stands on.
- p_pv_unit, p_pv_rows: Solcast, Open-Meteo, the documented template and lists with sunrise and sunset to the second are taken as at the base. p_stove: the stove flag is told and aged as at the base.
- p_silence, p_live_house, p_house_meter: no live sensor refused or named in 12 h of steady running; a house meter dead at 6.4 kW believed 24 h; five live house meters never refused. p_dead_room, p_rooms, p_freq: as the findings ask; p_return, p_off3 at 1ca22823c6.
- At b2d985776f4c: p_silent_meter and the finder's h10. The base move touches no file of the own commits, and their diff in code and docs is else the one I read at 044abdd3fafb.
- At 742df3265f: p_target: valve mode none in six houses, one schedule whatever the target sensor says. The builder's harness at both ends: its figures hold.

## Not settled, or not read
- Solar radiation meter: no upper limit at either end (1 000 000 W/m2 is taken; it reaches the plan only without a weather forecast, else the display and the learners' sun gate). The plan's line can be read as asking for it; the change claims it only for the panels.
- A template whose first hourly energy row starts "now" with the whole hour's energy: in the last two minutes of an hour the row reads over 150 kW and the whole list is refused (at the base only that row was off). No known integration writes such a row.
- After a restart of Home Assistant the house meter's record starts again, so a meter that died before it is believed for ever; the docs say so.
Left: `Fix done` has not come, so no head is frozen and there is no verdict. Then the scoped gate, the mutation table and the closures; the builder's body of 01:37Z against the code (of it I read only that it now names 150 kW); my 33 mutants, which never found a free server; the long probes at the final head.
