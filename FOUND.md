# Live review of the design of R13-SAFE-STOP: findings, newest at the end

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
