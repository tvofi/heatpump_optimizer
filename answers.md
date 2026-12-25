# Round 2: the eight points of 24d935c53a84b8782ab964622c1fa1abd8b45612

| point | answer | where |
|---|---|---|
| 1 ceiling against C9 | The ceiling is itself the unknown and acts through the thermostat's opening; C9 sums the same opening. The review asked to derive the ceiling from the opening the heat needs; choosing it through the opening does that without squeezing many openings into one number afterwards. The spike now runs the rule that will be built, beside a joint solve as a yardstick. | part 1 Shape 1, 5; C9; `main.txt` |
| 2 yardsticks | `zone_caps`, `thermostat_demand_kw`, `held_zones` unchanged; a check that both plans get the same caps and one reference. | part 1 Shape 8, Evidence |
| 3 throttling valve | Stated on its own: the water is given, the heat follows, the rest stays in the tank; no sum to satisfy. `nzone_flow_set` sets the curve, on full shares; the target sent is today's. Valved houses with a fixed and a written target added to the spike. | part 1 Shape 4; `main.txt`, `loop.txt` |
| 4 rises and minimum flow | A rise is always written at once; hold time and daily count are gone. C9 runs on measured temperatures and reported setpoints, each cycle and when a thermostat changes. Four mutations. | C4, C5, C9; part 2 Shape 2 to 5, Evidence |
| 5 one lower bound | The day minimum plus half the band, at every hour; night, away and holiday do not lower it. | C3; part 2 Invariants |
| 6a list of rules | Table with source and what happens without each; what was dropped for want of a source is listed under it. Two remain without a source of that kind because they are open owner decisions. | design.md, Rules and constants |
| 6b architecture score | Base vector recorded, less one metric that does not finish here; a comparison required of each part. | design.md, Order and budgets; `archscore-base.json` |
| 6c failing row | Sends the design back; an exclusion only by a physical condition the product can read. | design.md, matrix |
| 6d slab rule | Dropped. Four equal blocks for every room; two slab houses gain with them. | part 1 Shape 6; `blocks.txt` |
| 7 missing rows | Added: series source, room source, free heat without a valve, curve kind, structure, foundation, era, climate, flow and return setpoints, wood type, units. The fire rule now covers any heat the pump does not make and cannot turn down. | design.md, matrix, C9 |
| 8 screens | Mock renders, light and dark, desktop and phone, and a table from every matrix row to its picture. They are drawings, not the card. | part 3; `mock/` |

Notes taken in: the null house at line 7013 stays and the "monitor" house is added beside it. The four owner decisions are open, as they were.

**Not shown by the spike:** hot water, starts, a series source, a wood tank as its own store, circuits past the valve, a real house. Those rows are owed by `tests/room_plant.py` in part 1. One descent can stop short of the best plan (small emitter without a tank: 151.6 against 105.7 for the joint solve), never past today's.
