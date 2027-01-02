Design review: approve c170d75e55b1b2db4b37925cd5f9199e25c4a6d6

Read with R13-TIMED-WISH's `replaces.md` (1bbc86ef015c), which the builder takes as part of this note. Main moved to 307d9a2dff98. Five runs of my own: the pause as one row on hold ledger 4f2718fc59b8 joined with timed wish 398e8a007299 (`scripts/`); joined, `coordinator.py` conflicts at two reads of the mode, both `plan_mode`. The note's shape holds. n1 to n4 change what a house or a person meets: they are the builder's first failing tests, each a few lines, no new round.

**No longer fits; built by R13-TIMED-WISH:** the mode in force is `plan_mode`, `mode` stays the chosen one; `_mode_moved`, `begin_cycle` (after the sensors, before the prices), `finish`, the timer and the store reader are there. So commits 1 and 2, `lapse`, `pause_cut` and the check on raw `_mode` fall away; the pause is the row `Kind(ON_HOUSE, mode=MODE_OFF, waits=())`. Commit 5 stays: an away flow set-point or power switch got its value back 23 min after it answered, the pump's mode at once.

## Notes for the builder
- **n1. In a pause the thermostat shows heat, preset economy, and Optimizer Active shows on** (run). `live_mode` reads `mode`, now the chosen one. So the on-switch does nothing there, and the thermostat's turn-on replaces Economy by Auto while the pause stands; the note's point 6 wants the reverse. Cure: `live_mode` answers Off while `plan_mode` is Off, else `mode`; both turn-ons by a person finish the pause and keep the mode chosen. Off is then shown already, so the sentence "turn Pause off, then choose Off" stays in the documentation, against `replaces.md`.
  Carry: R13-PAUSE
- **n2. An automation that turns the optimizer Off and on again inside a pause leaves it Off for good** (run: a window automation; still Off half an hour after the end; with today's rule Auto; the prototype's turn-on was played as the no-op it is there). Turning on "keeps the mode chosen", and that is Off by then. Cure: where the chosen mode is Off, turning on chooses Auto; by an automation the pause stands all the same.
  Carry: R13-PAUSE
- **n3. The cold line must be asked for the chosen mode.** Inside a pause the solve's own floor reads 19.0 C in an Economy house where it is 17.5 outside (run), since `_floor_widening` asks `plan_mode`: the line would cut a house in its normal range. Hand the chosen mode to that one owner, no second sum of floors; add the night's offset (0.5 K by default). Pair line and room through `zones_read`, each zone with its own floor: that cures the listed rooms with one cool zone, for the block too (read, not run), and replaces the "Houses" row "the first zone, the list's mean".
  Carry: R13-PAUSE
- **n4. A house whose pump has failed is cold, and there Pause is refused,** just when somebody comes to repair it. The refusal stays (ADR-R13-003), but its text must name the way out: "choose Off instead, and turn it on again afterwards". The same words in the notice of a pause cut short.
  Carry: R13-PAUSE
- n5. Ten minutes at the line are one more cycle: 30 min by default, up to 120. Let the first cold reading ask for a cycle ten minutes on, and test at 30 and 120.
  Carry: R13-PAUSE
- n6. Without `pause_cut` the notice has no stored fact: a restart loses it, or keeps it with nothing to end it after a day. Raise it persistent and store the minute of the cut.
  Carry: R13-PAUSE
- n7. A call that names no user is not always an automation: a bridge to another app or a voice assistant may name none. Their choice waits for the end; say so in the documentation, with the Pause switch as the way to end one.
  Carry: R13-PAUSE

**Holds.** Home Assistant dead between the saved pause and the hand-back, down 10 or 90 min, Economy, Comfort, Boost: inside the pause all is given back at the start and nothing more is written; past its end the chosen mode runs, 6 of 6; control without a pause beside it. One owner per fact once `replaces.md` is applied. Houses: the rest of the table stands; without a room sensor only the clock ends it. R13-THERMOSTAT's row and this one do not touch.
Merge order: R13-TIMED-WISH has two open blocking points (its review, 398e8a007299); neither touches the pause. Not run: a real Home Assistant, the time field in a browser, zone groups, the ten-minute rule.
