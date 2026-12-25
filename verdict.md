Design review: approve 07e77e493a04b59593598f55bbe3dc550628d269

Fourth round, the re-cut to the smallest shape. Reviewed: `design.md` and `proto/` at 07e77e493a04b59593598f55bbe3dc550628d269. Measured on the base the note names, main 771c3df73733c612609bb6238f1ded5aebdfcc47. Paths are under `custom_components/heatpump_optimizer/` unless they start with `proto/`.

Part 1 can go to a fixer. No case I played is worse than today. Main has moved since the note was written, and that changes one thing the fixer must build: see the first note.

## The two points of the last verdict (c4546ac4 on d22ec1fd)

| Point | State |
|---|---|
| 1. The tank line, and install 974 | **Resolved.** The line is named as 67 °C by default (`buffer_max_temp` less 3 K, also for the wood tank) in the summary, section 2 and the matrix. The stop begins at the top. My replay gives the note's figures: install 974 is the same as today in the first solve and in all six repeats, and the old start is 0.035 worse in each |
| 2. The learner table reached "as today" houses | **Resolved.** The pump fact is given only where `tank_between` is true. Test L covers each of the five rows that stay as today |

The orchestrator's other rulings are followed. Installs 974 and 978 are named cases, compared solve by solve. The user text is written out, and all six translation files do carry the key. R12-NZONE-CYCLE-SURFACE and R12-SEAM-actuation-release are named in section 6. Parts 2 to 4 are carries.

The seven points of the first two rounds stay resolved. Section 7 agrees with the emitter design, which is still at ecb5027f.

## What I played

`proto/loop.py` and `proto/wood.py` unchanged, `today` against `part1`, tolerance as in the note. The note says that the later start is not proven outside its 65 wood tank cases, so the sample below is taken from all the rows Part 1 changes.

| Sample | Cases | Stop acts | Better | Same | Worse |
|---|---|---|---|---|---|
| Every 12th row, start tank 50 or 65 | 42 | 8 | 4 | 38 | 0 |
| Every 17th row, curve range from 0 | 30 | 10 | 4 | 26 | 0 |
| Every 15th row, start tank 80 or 40 | 34 | 9 | 3 | 31 | 0 |
| A fire into the buffer (the setting added to rows without a fire), every 5th summer and shoulder row | 32 | 14 | 9 | 23 | 0 |
| **All** | **138** | **41** | **20** | **118** | **0** |

In no case was more hot water missed, a room longer under its minimum, or the peak more than 0.05 K higher. The stop acts in only 41 of the 138, so this supports the later start and does not replace the full run. Install 978 comes out as the note says: 5820 today, 4395 with Part 1.

## The design against the code

- One owner per concern holds. `today and not tank_stop` can only add a stop.
- Cooling is safe: `_space_let_go` keeps every writer of the space circuit, the pump too, away in cooling.
- The internal-gains learner is not in the learner table and does not need to be. It is fed only from the house-heat-loss path, behind a `SPACE_HEAT` check that the table refuses.

## Notes for the fixer (not revise points)

1. **The away band on today's main.** At main 88b4b398 `away.py` ends a setback inside the plan: `solve_bands` returns the configured band plus `away_until` and `away_band`, and `_setback_fields` alone gives the away target for the whole day. A `delivered_band` built on `_setback_fields`, as section 1 says, would then miss the higher target after the return. A stop begun at the top could hold while the plan is already heating for the return. Read the steps after `away_until` from the configured band, which is what the note's own rule asks ("the same setback the solve uses"). Add a test: away, return inside 24 h, room between the away target and the configured one: the stop does not hold.
   Carry: R12-OWNER-CIRCULATION-PLANNING
2. **The hand-back when Home Assistant stops.** The same main has `off_restore.writing`, `async_close` and a `closing` flag that refuses new arms. The new write must go through them and must be sent before `closing` is set. Read these again before building; the note was written against the code without them.
   Carry: R12-OWNER-CIRCULATION-PLANNING
3. **Forget the stop when the pump is handed back.** The per-entry record says that our stop holds and since when. A restore must clear it (Off, stale plan, cooling), as `_pump_restored` clears the command. Otherwise an old stop, or its 24 h clock, is there when the plan returns. Test: stop holds, cooling for a day, back to heating: no stop is remembered.
   Carry: R12-OWNER-CIRCULATION-PLANNING
4. **Two learners that go on while the pump stands.** The curve comfort tracker (`COMFORT`) and the quiet-comfort record (`OCCUPANCY`) are in neither column of the learner table. They read a comfortable room as evidence for the curve or for the comfort setting, while the room was warm with no water moving. I did not trace how far that carries. Say in the table that they run as today and why, or refuse them.
   Carry: R12-OWNER-CIRCULATION-PLANNING
5. **The full run is still owed before the handoff**, as section 5 says: all 247 rows, both valves, both start temperatures, both curve ranges, with the later start, solve by solve, on the main the fixer builds on. A worse row blocks.
   Carry: R12-OWNER-CIRCULATION-PLANNING

No owner decision is open. The roster's `after` edge on R12-OWNER-EMITTER-CONDUCTANCE is the orchestrator's to keep or drop; Part 1 reads no emitter value.

Not checked: any product test suite; the full 247 rows; the note's 65 wood tank cases other than installs 974 and 978; any play on main 88b4b398, where the solver has changed too; `external_heat_entity`; the 24 h run, the hand-back and the restart; Parts 2 to 4. The plant is the note's own, not a second one. My plays used one solve each, apart from installs 974 and 978. No seat token count is reported by this harness.
