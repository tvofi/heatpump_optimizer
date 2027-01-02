Design review: revise 5c97037d8dc695ea6ff88e72253416a14d84b5b4 class-open
The joined base rebuilt (tree 9f4c46e632ed, as the note says) with the prototype on it, driven on the finder's rig. The seam is right and the finding is cured; three points block, one is the owner's.

Blocking
1. class-open, `thermostat.py` `is_echo`, `climate.py` `_note_move`: a person's turn is still lost. "Too cold" or the action moves the thermostat to 21.5; a tap to 22 twenty seconds later is dropped (21.5 stays). So are 20 and 19 dialled at night 40 s after a start, which every saved option causes. Weak point 3 names only the schedule's minute. Wanted: drop the rule, or count only a move the schedule itself made. Carry: R13-THERMOSTAT
2. product-tradeoff-regression, design.md section 2 and weak point 1: "warmest temperature stays above it" does not hold with uneven radiators. Living room, 19 to 22 h: 19.1 with nothing asked, 25.5 when the shown 21 is asked, 26.3 at 22.5; hours over its 25: 6.75, 11.25, 12.5. The note sets an evening's 26.3 beside a day's peak of 25.9. The person is told only "Not quite there" and a cost of 4. Wanted: a bound (no room's wish floor pushes another past its warmest), or the refusal of one measured, and in both cases an answer that names the room and its figure. Carry: R13-THERMOSTAT
3. harness, design.md "Commits": the card's pictures are round 1's (six, one row, house only) and three things change since. Wanted: light and dark, phone and desktop, for the house, rooms, late, stopped by a valve, and point 2's sentence. Carry: R13-THERMOSTAT

decision: owner. "A turn in an app stays" is the card's option "always lasting"; the one recommended and accepted says "the wish ends by itself". Seen: 23 until 22:00 on the card, then 22.5 dialled by somebody else, has no end and still held the next night. Recommended: a turn without an end lasts like a button's (rest of the day or night), and the card offers Always. A mirror's echo then ends by itself too, so point 1's rule can go. No fixer before the ruling. Carry: R13-THERMOSTAT

Held
- Nothing asked: 36 of 36 houses the same plan and action; five cycles over 22:00 and a restart, three homes: every pump call, plan and notice the same. Ten disks of v12.0.0, 40 readings: only the shown figure differs. F7: 0.003 K, now 1.595 K.
- 25 asked: never over the pump's 5.0 kW, 0 in hours set off, 3.0 in silent hours capped there; 18 asked: room never under 18.0. Both clock-change nights, a clock set back, off, restart: each end right and said.
- PAUSE and HOT-WATER-WISH hold as rows: read against both notes, `spike/inherit.py`'s output agrees; one seat can build both after this.

Notes for the fixer
- Structure, measured in a copy, same plans in 36 of 36 with and without a wish: class 22 to 3, largest class 5 to 0, module 59 to 22, inherited 19 to 1, name 1 to 0. Cut the echo rule; move `next_switch` to `thermostat.py`, `_asked_valve_targets` to `mixing_valve.py`, `_asked` to `comfort_floor.py`, `_price_asked` to `thermostat.py`; fold `async_turned` into `record_setpoint_override`; rename `Asked.beside`. Find the last 3, 22 and 1 before asking for a raise. Carry: R13-THERMOSTAT
- `apply_schedule` ends the wish before it checks the call: day 18.5 is refused and the 22.5 until 22:00 is gone. Turn after the checks. Carry: R13-THERMOSTAT
- `until` with a `zone` that has no wish of its own moves the house's end; `active: false` there does nothing and does not say so. Carry: R13-THERMOSTAT
