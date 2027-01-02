Design review: revise 4cc3505325832649006066fe09e12e477a0f9fab architecture-unsound

Lines of code are those of the note's base `c4e55564b1c1`, lines of the note are `design.md:n`. Measured on that base, with the prototype on it, and with the prototype on the joined release branch (`c30f79a4c502`), with my own scripts (beside this file) and the finders' harnesses.

The record stands: one wish per kind and target, one file, one timer, the move of Away into it. "Has it ended" is answered by `Wish.ended` everywhere but in the loader (point 6). What does not stand is who asks it. Two questions have one answer in the note and many in the code: "is this boost in force" (point 1) and "which mode runs" (points 2 to 4). What an end owes, and how a row is loaded, has a rule per kind (points 5 and 6), and that is what the four groups after this one would each have to change.

## Points

1. `class-open` **A boost the pump's own mode blocks still switches the pump on.** design.md:21-23 says "one place, so published, booked and written agree". `pump_arbiter.py:1938` (`step_supply`) and nine more readers ask the bare wish: `pump_arbiter.py:852, 1046, 1157, 1318, 1319, 1819`, `supply_hold.py:162`, `early_cutoff.py:256`, `boost.py:527`. Pump standing in heating only, plan off, a two-hour hot-water boost: the pump's switch is on 115 of the 120 minutes, with nothing pressed 0. A space boost with the pump in hot water only: the same. Base and prototype alike; the prototype takes the kW away and still publishes `hot_water`, on, at 0 kW. So the pump can heat the rooms by its own control in hours the plan had off. #5124's harness has no hot-water boost and does not read the switch. **Fix wanted:** `BoostState.active` answers "in force": live, not in Off, a duty the pump's mode gives (told by `apply`, as `channels` is). A boost not in force is not laid on and then zeroed, it is not laid on. The switch and `boost_waits` read the wish itself. Tried: 0 of 120 minutes in both cases, the other readers unedited. Test: the harness with the mirrored arm and the pump's switch.
2. `class-open` **Away in Comfort or Boost never gives the pump back while the solver fails.** `coordinator.py:2547` (`_plan_let_go`) asks the chosen mode, against the note's own rule at design.md:109. Away on, every solve failing: the plan is too old at 120 minutes and in Auto the pump is handed back (switch on, then its mode and flow). With Comfort or Boost chosen its switch is written off every cycle to the end of the run (240 minutes), and nothing ends it but a solve. That house has the frost hold, which is on by default, switched off; with it on the switch may stay on in frost, the rest is the same. Before this design that house stood at 21.0 C and 3.5 kW and needed no solver, so the cure of #5167 is worse than the fault there. **Fix wanted:** `plan_mode` at that line; the test "Away in each of five modes" also with a failing solver.
3. `class-open` **What judges the running mode still sees the chosen one.** `coordinator.py:4172` (`note_mode_change`), the promises voided in `async_set_mode`, `plan_breach.py:119`. Away with Boost chosen, against Away with Auto, 16 setups: all learners stand still for the whole absence with the reason `boost_space` (15 of 16; no house sample in three cycles where Auto takes 2 or 3, 12 of 16) and the predicted room temperature is unavailable (16 of 16). With Comfort or Boost chosen the plan's word on its floors, `floor_breach_c`, is gone in the 3 setups where Auto gives it; it was 0.0 there, but by the same line a real breach would go untold. **Fix wanted:** one function for "the mode in force has changed", called with the old and the new `plan_mode` by `async_set_mode`, the Away press and `_resolve_away`; the payload carries the mode in force beside `mode`, and `plan_breach` reads that.
4. `architecture-unsound` **A pause has no place in the seam.** design.md:12 and 109 leave the chosen mode for Off. A pause is a wish whose mode in force is Off. Laid on the prototype as a third kind for which `plan_mode` answers Off: the cycle raises (the table at `coordinator.py:3202` is asked with the chosen mode), nothing is handed back (2 holds stay, flow 42, mode `Heating`), and a boost pressed then is laid on at 5 kW. Off gives 0 holds, flow 35, 0 kW. R13-PAUSE has no `coordinator.py` in the roster, and its draft rewrites these lines. **Fix wanted:** every reader of Off and the fixed table ask `plan_mode` in this group: `coordinator.py:2547, 2553, 2961, 3202, 3203, 3470, 3473, 4070, 5173, 5181, 5218, 5264, 7727, 8148` and `off=` of the overlay. The chosen mode stays for the selector, the payload, the store and Economy's widening. Tried: 15 replacements, the pause then equals Off in every row, and point 2 is cured with them.
5. `architecture-unsound` **What an end owes has several owners.** design.md:17, 19 and 39. `Wishes.lapse` hands what ended to whoever calls it, and only `BoostState.expire` pays.
   - A 15-minute space boost taken out by another writer's `lapse`, as design.md:17 tells every writer to do: no settling time and nothing counted as boosted, so the learners take the boosted hours in. Through `expire`: 90 minutes and 0:15.
   - A boost, then an Away with the same end: the timer takes the path of the first, that path takes both out, and the plan stays away 25 minutes more while the switch reads off.
   - A space block that ends while Home Assistant is down owes the learners nothing; with Home Assistant up they rest 12 hours. `_restore_settle` knows boosts only (as today).

   R13-PAUSE's draft had to give `lapse` a list of kinds and now calls it at six places in three modules; the ask of the hot-water wish drops what `lapse` returns; R13-THERMOSTAT's note leaves it to R13-PAUSE to add its kind to the loader's list. **Fix wanted:** one door that takes out and pays, used by cycle, press, timer and load, with `lapse` private to it. One row per kind: its key in the store, whether it must have an end, what its end owes (settling for the time it was in force, a new overlay, a new plan, a change of mode). The timer goes through that door, not by the kind of the first wish. Tests: the three cases.
6. `architecture-unsound` **Loading has a rule per kind.** design.md:39, 87 and 113. A stored end nobody can read: a boost is dropped, Away stays on without an end, and the drafts of pause and thermostat each add their own reader that drops it. Away without an end is stored as `{}`, the same as one that lost its end. `_adopt_stored` compares a stored end itself, beside `Wish.ended`. And `away_house` survives an older release: Away pressed here, back to v12.0.0, Away pressed on and off there, forward again: Away is on and the house at 16 C, asked by nobody. An Away that is over also stays in the file (design.md:87 refuses to save a lapse; today's release writes it off): a start whose clock still reads before its end, as on a machine without a clock of its own, brings it back. **Fix wanted:** one reader for every row of point 5's table; no end is written as `until: null`, a row without a readable `until` is dropped (R13-THERMOSTAT's draft reads its own row so); the away file this release leaves carries a mark that an older release's write loses, and without it that file is the newer word; the end of an Away is saved, as today. Tests: an unreadable end per kind; that way back and forward; that start.
7. `class-open` **"Without prices too" (design.md:30) does not hold.** The cycle reads the inputs first (`coordinator.py:3834`), and that raises when no price covers now. An Away whose end falls in an outage of prices: switch and plan still away 170 minutes later, base and prototype alike. **Fix wanted:** ends are settled before the prices are read, which R13-PAUSE needs too; a test with an outage across the end.
8. `class-open` **The block's floors: the list exists.** design.md:13, 28, 84 and 85. That groups hold no temperature of their own is true of the plan's state, not of the house. `pump_schedule.floor_rails` (`pump_schedule.py:101`) pairs each group's listed rooms with that group's own floor, `read_zones` (`pump_schedule.py:170`) leaves out what no thermometer reads, and the space pump uses both (`circulation.py:168`). Two groups, floors 19 and 17, each with a thermometer: the bedrooms fall to 8 C under a space block and it never lets go. "Estimates included" is no reason once `read_zones` is asked. **Fix wanted:** the block asks those two instead of a third list and a new flag. A room kept cold on purpose, the note's other reason, is met by the mean of a group's listed rooms against the group's floor. When the groups come is the first decision below.

## Decisions

- `decision: orchestrator` Zone groups in the block's floor. The plan gives "per zone" to this group (GROUPS.md, R13-FIX-BLOCK-FLOOR), the note leaves it to R13-NZONE-ACTUATION. Reading and floor exist, so I propose here.
- `decision: orchestrator` Files and HOT-FILES: the seven the note names (design.md:117) and `plan_breach.py`; `supply_hold.py` stays in the row if point 1 is solved at the readers. If point 4 is not taken here, R13-PAUSE needs `coordinator.py`.
- `decision: owner` The designer's two, open. Away told by a presence sensor alone now lowers a house in Comfort or Boost: with the update, nothing pressed, 21 to 16 C while nobody is home. A boost pressed in Off is accepted and waits, or is refused. Neither changes the shape.

## What the next groups need of the record

| group | needs | open in |
|---|---|---|
| R13-PAUSE | Off for every reader, always an end, settled before the prices | 4, 5, 6, 7 |
| R13-HOT-WATER-WISH | a value, and a wake before the end (`next_end(now)`, named in its note) | 5, 6 |
| R13-THERMOSTAT | a value, a wish per zone, "no end" as its own word | 6 |
| R13-NZONE-ACTUATION | a wish and a floor per group | 8 |

The value field can come with its first reader, as the note says.

## What holds

- **Stored data.** 12 situations (boosts, blocks, both, Away with and without an end, a return time alone) written by v12.0.0 and by the joined branch, whose file layout v12.0.1 has; loaded 5 minutes to 31 hours later, also one minute before, at and after an end. At load and after the first cycle the prototype reads what the release itself would: 384 of 384.
- **No wish.** 41 houses and pump modes, three cycles, every published value, entity, service call, message and stored document: 34 are the same to the bit, the solve's own time apart. The other 7 differ where a finding names it: Comfort or Boost with nobody home or in a pump mode that blocks the duty, and `block_release` without a tank sensor.
- **The findings**, joined branch without and with the prototype, the finders' harnesses:

| issue | measured | without | with |
|---|---|---|---|
| #5100 | first boost kept; block counted | 0 s; 2700 s | 900 s; 900 s |
| #5102 | short of the full step above 70 C | 10 K | 0 |
| #5109 | booked in Off, rooms; hot water | 10; 8 kWh | 0; 0 |
| #5110 | a tank nobody measures holds the block off | yes | no (a measured one does) |
| #5124 | space heat stated in a blocking pump mode, of 384; pump switched on | 216; yes | 0 (both the note's figures, not run again); yes, point 1 |
| #5167 | modes where Away does nothing | 2 | 0, but points 2 and 3 |
| #5277 | draw over the pump's maximum | 1.8 | 1.0 |

- **Clock.** Days of 23 and 25 hours: a three-hour boost lasts three hours, over a restart too, and Away until 07:00 ends at 07:00 (7 minutes late before). Three hours back: as today.
- **Ends.** Away ends on its minute, also beside a boost that ends 5 minutes before or after.
- **Two wishes on one zone.** A boost and a block: the later press wins, and what it ends is paid at the press, without and with the prototype alike. A block pressed in the minute a boost ends: the boost's two hours are counted and settled now, before they were lost.
- **Joining.** One conflict on the joined branch, `boost.persist`; both sides stay.

## Notes for the fixer

- With both boosts on, the rooms get 1.0 of 5.0 kW and `power_normalized` still says 1.0. `Carry: R13-TIMED-WISH (item rtw-1)`
- Keep as tests: the days of 23 and 25 hours, and the two equal ends of point 5. `Carry: R13-TIMED-WISH (item rtw-2)`

## Scripts

They run from the root of a tree that has the finders' files of round 13 and the note's prototype. `p1.py` prices gone across an end, `lapse` by another writer, Away beside a boost. `p2.py`, `cmp2.py` stored data. `p3.py` a failing solver. `p4.py` Away in each mode against Auto. `p5.py` a pause on the seam. `p6.py` two groups under a block. `p7.py` back to an older release and forward. `p8.py` ends nobody can read. `p9.py` equal ends, a clock that steps, 23 and 25 hours. `p10.py`, `cmp10.py` no wish. `p14.py` a boost the pump's mode blocks. `p15.py` a start with the clock behind. `p16.py` a boost and a block on one zone.
