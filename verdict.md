Design review: revise d22ec1fd72efab19d7a3d4a9c4b527f1a381335d: product-tradeoff-regression and class-open: read as written, the tank line lets a wood tank reach 92 °C and makes install 974 worse than today, and the learner table changes houses the matrix calls "as today"

Third note of the design, fourth round. Reviewed: `design.md` and `proto/` at d22ec1fd72efab19d7a3d4a9c4b527f1a381335d. Base: dc1c212439389e7d4ab7e29e49026b847fb2b64c (v11.0.8). Paths are under `custom_components/heatpump_optimizer/` unless they start with `proto/`.

The rule is now sound and close to done. Two points are left. Both are changes of a line or two in section 2, and neither needs the 494 plays again.

## The two earlier points (verdict 5e490b4f)

| Point | State |
|---|---|
| 1. Combi stores made worse | **Resolved.** Every combi store keeps today's pump, by name, in sections 2, 3 and 6. The search for the cause is Part 4 and holds nothing up |
| 2. Curve range starting at 0 | **Resolved.** The new stop is only added to today's answer. I played 27 cases with the lower end at 0, on rows the note did not play: better 7, same 20, worse 0 |

The five points of the first round stay resolved. The four-way law and `valve_sample_owner` agree with section 7 of the emitter design at ecb5027f, which has also withdrawn its own pump rail (item oec-4). The five modules that Part 1 leans on (`pump_schedule.py`, `circulation.py`, `learning_freeze.py`, `off_restore.py`, `slab_seed.py`) are the same on main 771c3df7 as on the base.

## What I played

`proto/loop.py` unchanged, `today` against `part1`, one solve, tolerance as in the note. `winter_cold` is left out, since the frost line decides there.

| Sample | Cases | Better | Same | Worse |
|---|---|---|---|---|
| The start temperature the note did not play | 30 | 7 | 23 | 0 |
| Start tank at 80 °C, over the buffer's maximum | 28 | 11 | 17 | 0 |
| Curve range from 0, rows the note did not play | 27 | 7 | 20 | 0 |
| A fire into the buffer (the setting added to rows without a fire) | 19 | 4 | 15 | 0 |
| Wood tank rows, both starts, mostly summer | 159 (52 rows) | 117 | 41 | **1** |

No case missed more hot water, was longer under the minimum or peaked more than 0.05 K higher. Install 978 (4-way, tank 50) comes out as the note says: 5820 today, 4783 with Part 1.

## Revise

1. **product-tradeoff-regression: the tank line as written is not the one that was played, and it makes install 974 worse** (`design.md` section 2, row "may not hold, and ends at once"; section 6, row "Wood furnace with its own tank"). The text says a store "within 3 K of its maximum", and names the wood tank. The product's maximum for the wood tank is 95 °C (`const.py:394`, `WOOD_TANK_MAX_TEMP`), so a fixer builds a line at 92 °C. The plant uses `buffer_max_temp` for every store (`proto/loop.py`, `top_max` and `no_way_out`), 70 °C by default, so the plays show a line at 67 °C.

   Install 974 (two zones, 100 L wood tank with coil, summer_cool), 3-way valve, start tank 50, emitters as strong as a real house's, six solves a side:

   | | The number | Against today, same solve | End of day, hottest tank |
   |---|---|---|---|
   | Today | 3.183 to 3.230 | - | 54 °C |
   | Line at 67 °C, as played | 3.218 to 3.265 | +0.035 to +0.036 in all six: leans worse | 66 °C |
   | Line at 92 °C, as written | 3.350 to 3.396 | +0.166 to +0.167 in all six: **worse** by the note's own rule | 87 °C |

   The bill is the same on all three. The end heat is worth less, and the gain in comfort does not cover it. My reading, not measured apart: the small tank gets hotter and loses more to its surroundings. No room was over its top on either side, so the stop, which begins 0.2 K *under* the top, had no overshoot to cure.

   The line at 92 °C is not simply bad: over the 159 cases it beats the line at 67 °C in 59 and loses in 2. So this is a choice to write down, not a slip to guess at.

   Fix wanted: name the number in section 2 and in the matrix. The line as played (`buffer_max_temp` less 3 K, also for the wood tank) needs no new plays. For what still leans worse, let the stop begin *at* the top instead of 0.2 K under it: install 974 is then the same as today in every solve, and in the 65 wood tank cases I got through it is better in 46 where the note's form is better in 47, worse in none. If the 0.2 K stays, say why install 974 may lean worse, and correct "worse 0" to cover the start that was not played.
   Carry: R12-OWNER-CIRCULATION-PLANNING

2. **class-open: the learner table changes houses that the matrix calls "as today"** (`design.md` section 2, table "The pump in the interval"; section 6, rows "No throttling valve", "Valve, volume not entered", "Valve, 10 to 95 L" and "Combi store"). The table holds for every house with a pump entity: when the pump reads off, or changed, or is unread, four learners are refused, and in the last two cases `STORE` as well. No learner asks for that entity today (`learning_freeze.py` reads no pump). In those rows the pump does stand today: when the curve range starts at 0, or when the user or a thermostat switches it. The note counts 10 to 22 h a day in the four range-from-0 rows it replayed. With the table those houses stop learning for most of the day, though Part 1 gives them nothing. The reason given ("the pump will now really stand") does not hold for them, and the test planned for them, a digest of the plan and the writes, would not show it.
   Fix wanted: the new fact is given only where `tank_between` is true, and otherwise the learners run as today. Add to the W tests of those rows: pump entity off, each of the five sample kinds is accepted as today. If refusing there is thought right in itself, it is a change of its own with its own evidence.
   Carry: R12-OWNER-CIRCULATION-PLANNING

This is the third note, so by the contract the next one is a re-cut to the smallest shape. Part 1 with these two lines is that shape; Parts 2 to 4 can stand as carries.

## Notes for the fixer (not revise points)

- The user is told something that Part 1 makes untrue. The form's help says the pump "always runs when heat is planned" (`strings.json:1207`, its translations, and the row "Heating circulation pump switch" at line 1276 of the configuration guide). Behind a proven tank it may now stand while heat is planned. Section 2 only names the text about the relay. The header of `pump_schedule.py` says the same and moves too.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Two more designs in flight change `space_pump_should_run`: R12-NZONE-CYCLE-SURFACE (75477dff) replaces `zone_temps` and adds a `rails` input, and names a hunk of the actuation-release group in the same function. Section 9 names neither for `pump_schedule.py`. "The coldest zone" and "the warmest zone" must read the same list that design hands over.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Keep install 974 (3-way, tank 50, real emitters) as a named case in the harness, beside install 978, and compare solve by solve: with the same solves on both sides the solver's noise falls out, and a loss of 0.035 shows that the ranges hide.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- A fire into the buffer is no longer unplayed: 19 cases, none worse. The fixer still adds the row, as the note says.
  Carry: dismissed: already planned in section 6

No owner decision is open.

Not checked: any product test suite; the full 247 rows at the other start; a solve every hour; which part of the loss in install 974 is standing loss; the learner table in code; the 24 h run, the hand-back and the restart; Parts 2, 3 and 4 beyond reading them. The first form as planted control on install 978 was not replayed. The plant is the note's own, not a second one. My scripts are described here and not attached. No seat token count is reported by this harness.
