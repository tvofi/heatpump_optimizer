# Live review of the design of R13-SAFE-STOP: findings, newest at the end

The branch moved to `f3cdc32374f99de5e9fc6bd52cca5776fa173add` after all of this was written; that head is not reviewed.

## 01.46 UTC: against the frozen note 66275b9d3bdd

Taken: F1 (for houses with the field), F2 to F8 and the place. Still open:

1. **S9 sends nothing as written.** I called the exit by hand after the stop's hand-back: `timed_off` writes nothing, in a pause and in a hot-water run, with a prompt and a late reading. `_CLOSING_REASONS` names only UNLOAD, STOP and REMOVE. The exit `STOP` on the mode and heating set-point rows did give both values back. `_row_waits` must let it pass too, or a relay whose reading is late keeps the plan's mode. The ruling of 2026-12-24, as the ledger's docstring gives it, is the power switch only: `decision: owner`.
2. **S5, "the next renewal lends":** a renewal goes out while the switch reads off, and then `_row_waits` holds the mode back. Run: 45 sent, mode unchanged. Say that this pause is not covered, or let the exit pass.
3. **S7, "one start of at least 10 min":** it lasts to the next cycle (F9 below): N 30 with a cycle of 120 min 90 min, N 100 with 30 min 20.
4. F10 and the hung solver without a timer, as below.

What follows is older.

## 01.36 UTC: where the note of 01:17Z stands

Points 1, 3, 5 and 6 are run again on the prototype of 01:17Z and still there; the others were run on that of 00:55Z. Details of F1 to F8, as first measured, stand further down.

**Answered:** F7, first half (the switch whose reading is late), by the second half of S4. The tank's set-point is lent too.

**Open, by weight, each with its smallest change:**

1. **F7, the half that is left: an on that is refused once.** That on never landed, so `written` is still 0.0 and `_last_on` says no. `_order` dropped the time of the last off before it sent the on, so `off_again` says "a new run", `renew` sends an off and clears the owed on. Run: on refused 07:15, off 07:15, on 07:30; 45 of 60 min, 59 without the field. Change: `renew` returns while `held.supply_owed`. With that and the `written` condition my runs on the prototype of 00:55Z gave 59 of 60 here and 60 of 60 for the late reading; the early cut-off was held for 109 of its 115 min.
2. **F1: an orderly stop.** "An orderly stop switches the pump on" still stands alone in the note. The switch is on, but the pump stands on hot water only, or on its lowest set-point: without the field 0 of 660 paused minutes heat, with it 660. Who meets it: a house without a timed relay whose host is shut down and stays down; a plain restart is over in minutes. Run with a real stop: in a pause the switch goes on, the mode stays "Heating" and the set-point 25; in a hot-water run mode "DHW" and 25 stay, nothing is written. Change, run too: the exit `STOP` on the mode and heating set-point rows gives "Heating + DHW" and 45 in both. It needs one line more: where the switch's reading is late, `_row_waits` holds the mode back, because it lets only UNLOAD and REMOVE pass; a stop has no next try either. The ledger's docstring gives the owner ruling of 2026-12-24 as the power switch only, "every other hold stays on disk", so the two rows are `decision: owner`. Until it is taken, the sentence, the table and the row say what a stop leaves.
3. **F2: a switch that refuses the off.** Every retry lends again and the next pass writes the low set-point again: in 3 h 43 writes to the heating set-point and, now that the tank is lent too, 41 to the tank's; without the field 1 and 0. Change: lend once until an off has landed.
4. **F3: the clock.** `off_again`, `came_on`, `going_off` and the "did not come back" line subtract two times of one zone. Autumn night, N 60: sent again after 75 real minutes, so the switch has come on. Spring night, N 30 and 60: falsely noted as "did not come back". Change: `drift.utc_elapsed_seconds`, a test on each night.
5. **F4: a call that does not return**, now run. The mode's call never answers at the start of a pause: without the field the off goes at its minute, with it no off goes at all and the pump runs on. "A value that cannot be written is logged and the off goes" holds for a call that raises only. Change: a time limit around the lend.
6. **F9, new: a switch that came on by itself stays on until the next cycle.** First day, not seen before: N 30 with a cycle of 120 min is on from 06.30 to 08.00, 90 min; N 100 with 30 min is on for 20. So "at least 10 min" is in truth the rest of the cycle, and the same holds for every start the relay makes later. Change to try: the tick asks for the off again once the minimum run is over.
7. **F8: the renewal with the optimizer Off**, now run. N 30, Off chosen while the relay is away, relay back after 3 min: four offs (3, 11, 19, 27 min after the press) before the on at 29; without the field only the on. Change: `renew` asks the mode too.
8. **Place, new, read.** `off_restore.py` has R13-PAUSE before this group; `pump_arbiter.py` has R13-SEAM-STEP-PASS and R13-HYBRID-SOURCE after it. The note names none of the three. R13-PAUSE also changes who asks for a cycle when a device comes back, which shortens F8.
9. **F5 and F6, read:** as written below.
10. **F10, new, small, read.** The disinfection switch keeps a record of its own outside `HOLDS`, so "one line per device by the ledger's own test" has no line for it, though a crash in a run leaves it on.
11. **To carry, read.** A hung solver in a house without a timer: "it is never". The stale exit runs from the cycle only. Name the group that owes it, or the sentence stays a known cold house.


Read against the note of 00:55Z and its prototype, on the hold ledger at 01e5fb170141. Each was run on your own rig unless it says "read".

**F1, heavy. An orderly stop leaves the same cold house, and the note says it does not.** "An orderly stop switches the pump on" is true of the switch only. In a house that steers mode and heating set-point, stopped in order in any minute of your day, no field: 0 of 660 paused minutes heat afterwards, and none of the 120 minutes of a hot-water run. With the field: 660 of 660, still none of the 120. An orderly stop is the common one (host shut down, moved, updated and not coming back), and every house has it, with a timed switch or without.
Smallest change: the exit `STOP` beside `TIMED` on the same two rows of `HOLDS` (mode, heating set-point), after the switch. It costs one write each at a restart; if you refuse that, say why, and correct the first sentence, the table's "today" column and the row's words.

**F2, heavy. A switch that refuses the off makes the pump's set-point jump every minute.** The relay's call raises while its entity still reads on (a relay that answers nothing for a while). The minute's retry lends the owner's value again, the off fails again, the arbiter's pass writes the plan's value again. Three hours of a pause, house "mode and water", N 120: 43 writes to the heating set-point (45, 25, 45, 25 ... one pair a minute for the first quarter of an hour, then one a cycle); base: 1. The pump is on and hears 45 each time. That is scenario S4 (daily budget, memory wear).
Smallest change: a retry of a refused off lends nothing a second time, and what was lent goes back to the plan's value once; or an off that was refused after the lend waits for the next cycle.

**F3, heavy for the proof. The clock.** `dt_util.now() - sent` subtracts two times of one zone, so Python counts wall-clock minutes. Run on `off_again`: on the spring night an off of 01:58 with N 30 or 60 is called late after 2 and 6 real minutes and noted as "did not come back": a repair in a house where nothing is wrong. On the autumn night an off of 02:50 with N 60 is sent again after 75 real minutes: the relay has come on at 60. Same for `came_on`, `going_off` and the 60 days.
Smallest change: `drift.utc_elapsed_seconds`, which the modules around it already use; one test on each of the two nights.

**F4, middle, read. The off now waits for the pump's mode and set-point.** Before, an off went out whatever the other devices did. Now it waits for the arbiter's lock and for two calls with no time limit. A mode select behind a slow or hanging cloud keeps the pump running through the dear hours, and the cycle with it. A lend that fails is not looked at either: the off goes out, and the row still says "covered in a pause".
Smallest change: a time limit around the lend, the off always goes; the row reads whether the last lend landed.

**F5, middle, read. "Covered" must look at the value that is lent.** `own_value` gives "Heating + DHW" only where the select offers it. On a pump with single modes it is the mode that stood at the first write, perhaps "hot water" from a summer's day: lent back in January it heats nothing, and the row says covered. The table has the answer: `MODES[before].space_heat`; a hold with no value before (`write_unread`) is the same case.

**F6, small, read. Recipes against S7.** `recipes.md` says the first long pause shows whether a relay starts its time again on a repeated off. In that pause S7 repeats none. It shows in the second; until then the row may not say "fits".

More follows: the minutes a self-made start lasts, the place beside R13-PAUSE and R13-SEAM-STEP-PASS, the disinfection switch.

## 01:25Z

**F7, the heaviest: it blocks. With the field, a start that the minute tick writes is switched off again in the same minute.** `supply_tick` writes the on and then calls `renew` in the same pass. `renew` asks whether the switch reads off and the hold stands, never what was ordered last. Just after an on both are still true, and the on has dropped the time of the last off, so `off_again` says "a new run, its age is unknown" and sends an off.
Run: pause to 07:15, heating to 10:00, cycle at the whole and half hour, N 120, seen.

| the switch | no field | field |
|---|---|---|
| its reading follows a moment after the call returns | on 07:15; 60 of 60 min | on 07:15, **off 07:15**, on 07:30; 45 of 60 |
| the on raises once | on 07:16; 59 of 60 | **off 07:15** and the owed on is dropped (`supply_owed = False`), on 07:30; 45 of 60 |

The loss lasts to the next cycle: 15 minutes here, up to the entered interval (10 to 120). MQTT, Tasmota, ESPHome and Zigbee all report after the call returns, so this is every relay in `recipes.md`, at every start that does not fall on a cycle. Your rig cannot show it: its plan changes only on whole hours, where the cycle writes; give it starts at a quarter past and `lag`.
Smallest change: renew what was ordered last, not what is read. No renewal while `supply_owed`, and only while the hold's `written` is 0.0 (the on has made it 1.0 by then, the cut-off's off keeps it 0.0). S6 has the rule for an off just sent; the on needs the same one.

**F8, middle, read. The renewal runs on with the optimizer Off or in a pause.** Where the give-back of the switch failed (relay away at the press), the hold stands, the minute tick lives, and `renew` asks neither mode nor command: it sends an off after the person has chosen Off, which starts the relay's time anew. R13-PAUSE promises that nothing is written in a pause but what the ledger gives back. The change of F7 does not cover it: `renew` also needs `inp.mode`.
