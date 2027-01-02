# Live design review of R13-THERMOSTAT, at 831e49ed933b (whole note of 00:56Z) its prototype with the 01:19Z commit, and the draft note of 01:39Z (a later draft, 01:46Z, is not read here)

Numbers stay. By weight: F6, F1, F2, F12, F9, F4, F3, F10, F11, F13, F14, F7, F5, F8. "Fix" is what the note or the prototype should say. Houses are those of the note's own sweep.

## F1. A wish for the schedule's own figure is kept, answered with "there", and not acted on (the finding's own class, N-dead-input)
Section 1: "Up: a step's target is the warmer of wish and schedule, its floor 0.5 K under that." The prototype raises the floor only in steps where the wish is *warmer* than the schedule (`comfort_floor.asked_floor`, `target > scheduled`). Two people meet it:
- 21 until tonight, by the action, the card or an automation, while 21 is shown: kept as a wish, no step of the plan moves in 4 of 4 houses, the room stays at 19.51 / 19.51 / 18.64 / 20.55. 21.3 gives 20.76 / 20.79 / 20.88 / 21.06. On the events rig at 12:07 the answer is **"there 12:00, costs 0"** while the same plan has the room at 20.1 at 21 h; four hours on, "there" again. `_reached_at` is the first step near the wish, not that the room stays there.
- 21 asked at 22:30 (19.5 shown), until changed: the night is held, and by day, where the schedule also says 21, the floor falls back to the lowest temperature. everything_on, next day 12 to 22 h: **20.09**, colder than the night's 21.39; asked 21.5: 21.98.
Fix: in every step of a wish that is not a turn down the floor is `max(low, asked.value - gap)`, from the wish's own figure and not from a comparison with the schedule. **Tried in the prototype:** 21 until tonight gives 20.59, 20.52 and 20.81 in the evening (18.64, 19.51 and 20.55 before), for +22 on 58, +43 on 31 and 0 on 8; 1.5 up and 1.5 down plan exactly as before (0.000 kW apart) in all three houses. The 0.3 K rule can stay for the climate entity, which gives no end; a call with an end did ask. Tests: 21 until 22:00 at a shown 21 gives a floor of 20.5; 21 asked at night for good gives 20.5 by day too.

## F2. The echo rule also eats automations, and every start arms it (weak point 4 names only a person at 22:00)
Climate entity of the prototype, day 21, night 19.5; the coordinator's update 10 s before the call, or after it:

| | update first | call first |
|---|---|---|
| 07:00, an automation sets 21.5 | dropped: shows 21, plan 19.8 all day | wish 21.5 |
| 22:00, an automation sets 20 | dropped: shows 19.5 | wish 20 |
| 22:00, an automation sets 19 | dropped: shows 19.5 | wish 19 |
| 40 s after a start, 21 to 21.5, or to 20.5 | dropped | |

Automations run on the minute of the switch, a wish's own end publishes on that minute, and every start or reload counts as a move (`_note_move` runs in `async_added_to_hass`, with no shown figure before it). Which order comes is chance, no log line says it, and the app keeps what was typed. By your "On updating" these automations steer from this release on, so a home loses single calls on single days.
Fix (not tried): what a whole-degree thermostat echoes is a *whole degree beside a shown half*: drop a call only if its figure is whole and the shown one is not. 21.5 and 20.5 then always land, and so does every whole degree beside a shown whole one. A start is no move. Log the drop and write the state back. What stays lost (19 or 20 asked within the minute after 22:00) is then weak point 4 with one line more.

## F3. The day somebody turns up for good, the shown saving is a loss; the note shows only the good row
"Shown first-day saving 24" is the heavy house until tonight. Same sweep, without an end: -1.4, -10.3, -19.0, -2.1 (heavy with tank, without, mild, direct slab; 68, 63, 40, 66 without a wish); until tonight in the mild house -10.6. The comparison starts already warm, so only the plan buys the climb. Started at the schedule's figure it reads 18.5, 9.8, -2.7, 21.0. Your reason against that (each solve would start cold again, the month counts it twice) holds for the month.
Fix: put these rows in the table and say what the person reads that day. Cheapest: the day's saving is left out, or gets one sentence, until the room is there; the turn's own cost is already in the row.

## F4. A slow house gets its heat after the wish has ended, and the answer hides it
Your table: a wish of 6 h is met after 13 h and 10 h, so at 05:00 and 02:00, for +70 on 31; the night then runs at 21.5 where 18.5 was planned. ADR-R13-004 promises the words "not before tomorrow". `_reached_at` returns None for every instant after the end, so the card says "Not quite there before it ends", the same words as under a power tariff that never gets there.
Fix: return the instant with its own flag, and a row in "A person's view" for this house: what the card says, and that the warmth comes at night.

## F5. Section 1 against section 8, and against ADR-R13-004
"The comfort weight is not touched." and "The comfort learner takes evidence from a turn", whose output is that weight. ADR: "never touched by a wish". Only homes with the learner on (off by default). The reason is good (the room stood under what was shown); the note must name the exception.

## F6. Groups: the day's distance is the wrong one at night (proven on `zone_configs`)
House 21 / 19.5, at 02:00, target / floor per room:

| room (day / night) | no wish | house up one, 20.5 | house down one, 18.5 |
|---|---|---|---|
| living 21 / 19.5 | 19.5 / 15.5 | 20.5 / 20.0 | 18.5 |
| office 21 / 17, set back deep | 17.0 / 15.5 | **20.5 / 20.0**, 3.5 K up | 17.0 |
| bath 22 / 22, no set-back | 22.0 / 15.5 | 22.0, nothing | **19.5**, 2.5 K down |
| bedroom 18 / 17 | 17.0 / 15.5 | 17.5 / 17.0 | 16.0 |

One degree for the living room late in the evening heats the office nobody uses at night, with a hard floor. Your measurement of groups is an evening before 22:00 only, where the distances agree.
Fix: in each step the distance of the two *schedules* in that step (office -2.5, bath +2.5 at night): every room then moves by what was turned. Tried on the same objects at 02:00 (living / office / bath / bedroom): up one 20.5 / 18.0 / 23.0 / 18.0, down one 18.5 / 16.0 / 21.0 / 16.0; by day the two rules give the same figures. Test: this table.

## F7. `wishes.py` in three shapes
The note names `value` as shared. Two more: R13-PAUSE's draft has `lapse(now, kinds)`, this prototype calls `lapse(now)`; R13-HOT-WATER-WISH adds `next_end(now)` for the one timer, this one has its own way; and HOUSE has moved to `comfort_floor.py`. Say which signature the builder takes if it lands first, and which if second.

## F8. On updating (corrected)
One thing missing: what the person must *do*. First line of the release note: look through the automations that set this thermostat, before updating. An earlier version of this point said "+64 every day": wrong, that is the first day, asked at 16:00 until 22:00; asked for good at 22:30 the first day costs +42 on 32. See F12.

## F9. The thermostat shows one figure, the plan aims at another (title and section 5)
Asked for good at night, 20.5: at 14:00 it shows 20.5, the plan aims at 21.0. Asked for good by day, 20.5: at 03:00 it shows 20.5, the plan aims at 19.5 (row 3 of "A person's view", "the night as before", does not say that the night *shows* 20.5; your last events run has it, 23:09). `shown_c` gives the wish, `get_comfort_temp` the wish and the schedule: two owners of "what is aimed at now". Fix: show `asked.over(schedule now)`, the row keeps "20.5 asked". Or say in section 5 that it shows the wish also where the schedule wins.
In the draft of 01:39Z this is weak point 3, named and not measured. If it stays, say in section 5 which of the two the thermostat promises: the title says the plan's aim.

## F10. `tonight`, asked after the night has begun, is tomorrow evening
`end_of(..., "tonight")` at 22:30 or 23:59 gives tomorrow 22:00: a night and a day of warmth for somebody who said "tonight". The buttons do it right (07:00). Fix: once the night runs, `tonight` ends with it, as `rest_of` does, or the action refuses and names both clock times.

## F11. The budgets: settled in the draft of 01:39Z
Architecture score -0.027 with one figure moved, and a payment named for each structure row. Left, as the draft says itself: the payments are not measured, and what remains of two rows needs the owner before the push. Put that in "For the owner", with the figure, or it waits on the builder's last day.

## F12. The cost of a wish without an end is its first day's, and it stays on the card
`owes_price` prices a wish once, when it changes (the rig: 4.87, an hour on still 4.87), and the row reads "22.5 until you change it. About 94 more than without it." Three days in a row, each starting where the day before ended, same weather and prices, beside the same days without the wish:

| house, asked for good | day 1 | day 2 | day 3 |
|---|---|---|---|
| heavy with tank, +0.5 | +76 on 31 | +25 on 68 | +9 on 83 |
| heavy with tank, +1.5 | +94 | +21 | +12 |
| heavy without, +0.5 | +73 on 23 | +30 on 47 | +17 on 55 |
| heavy without, +1.5 | +96 | +27 | +20 |
| everything on, +0.5 | +68 on 58 | +26 on 80 | +25 on 80 |
| everything on, +1.5 | +103 | +41 | +40 |

(Each day is planned by itself and coasts at its end, so read the direction, not the last krona.) The climb is paid once; what stays is 12 to 39 % of the figure the card keeps showing, and people take back a wish that costs them little.
Fix: for a wish without an end the row says "the first day", and it is priced again each morning. Weak point 1 needs the later days beside the first.
decision: owner, not among your three questions: a notch up in an app, where no end can be given, buys 1.3 to 2.5 K and keeps it: +68 to +76 on the first winter day, +9 to +25 on the third. Recommended: yes.

## F13. Two rows of "Houses" say something their own table does not
- Valve set by hand: "the room stops half a degree over that figure (21.5 for 21)". Run with the valve at 21: until 22:00, asked 21.5, 22, 22.5 and 23, the evening is 20.75 each time, 21.04 at most, for +29, +32, +35 and +52 on 39. For good: 20.75, 21.23 at most, +75 whatever was asked. So a wish past the valve is paid and not met, and the answer, "not quite there", does not name the valve; the person turns further. Fix: the true figure in the table, and the valve's setting as the reason in the row.
- Slow machine: no figure. In your own sweep half a degree down takes 18.5 s of solving against 12.2 over seven houses, 16.7 times in the worst one, and the price solve comes on top.

## F14. The card's rooms are not this heat pump's rooms (read)
`RoomStrip.rows()` takes every `button.*_too_cold_zone_*` there is. With two heat pumps the card of one shows, and presses, the other's rooms. The house's own pair, one line above, goes through `planTwin` and is right. Fix: the same for zones; a card test with two entries.
