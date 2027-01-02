# Live design review of R13-THERMOSTAT, at 831e49ed933b (whole note of 00:56Z) and its prototype

Numbers stay; settled ones say so. "Fix" is what the note or the prototype should say. More follows until 01:50Z.

## F1. A wish for the schedule's own figure is kept, shown and not acted on (the finding's own class, N-dead-input)
Section 1: "Up: a step's target is the warmer of wish and schedule, its floor 0.5 K under that." The prototype raises the floor only in steps where the wish is *warmer* than the schedule (`comfort_floor.asked_floor`, `target > scheduled`). Two people meet it:
- 21 until tonight, by the action, the card or an automation, while 21 is shown: kept as a wish, no step of the plan moves in 4 of 4 houses, the room stays at 19.51 / 19.51 / 18.64 / 20.55. 21.3 gives 20.76 / 20.79 / 20.88 / 21.06.
- 21 asked at 22:30 (19.5 shown), until changed: the night is held, and by day, where the schedule also says 21, the floor falls back to the lowest temperature. everything_on, next day 12 to 22 h: **20.09**, colder than the night's 21.39; asked 21.5: 21.98.
Fix: the floor follows *asked, and not a turn down* (the kept way), not the comparison of the two figures: 20.5 in every step of the wish. Your row "21 asked where 21 is shown: +45 on 31" prices it. The 0.3 K rule can stay for the climate entity, which gives no end; a call with an end did ask. A test: 21 until 22:00 at a shown 21 gives a floor of 20.5; 21 asked at night for good gives 20.5 by day too.
Settled by the note: the floor moved by the turned degrees (+0.00 K).

## F2. The echo rule also eats automations, and every start arms it (weak point 4 names only a person at 22:00)
Climate entity of the prototype, day 21, night 19.5; coordinator's update 10 s before the call, or after it:

| | update first | call first |
|---|---|---|
| 07:00, an automation sets 21.5 | dropped: shows 21, plan 19.8 all day | wish 21.5 |
| 22:00, an automation sets 20 | dropped: shows 19.5 | wish 20 |
| 22:00, an automation sets 19 | dropped: shows 19.5 | wish 19 |
| 40 s after a start, 21 to 21.5, or to 20.5 | dropped | |

Automations run on the minute of the switch, a wish's own end publishes on that minute, and every start or reload counts as a move, since the first update finds no shown figure. Which order comes is chance, no log line says it, and the app keeps what was typed. By your "On updating" these automations steer from this release on, so some homes lose one call in some days.
Fix: what a whole-degree thermostat echoes is a *whole degree beside a shown half*: drop a call only if its figure is whole and the shown one is not. 21.5, 20.5, 19 at a shown 21 or 20 then always land. The first update after a start is no move. Log the drop and write the state back.

## F3. The day somebody turns up for good, the shown saving is a loss; the note shows only the good row
"Shown first-day saving 24" is the heavy house until tonight. Same sweep, without an end: -1.4, -10.3, -19.0, -2.1 (heavy with tank, without, mild, direct slab; 68, 63, 40, 66 without a wish); until tonight in the mild house -10.6. The comparison starts already warm, so only the plan buys the climb. Started at the schedule's figure it reads 18.5, 9.8, -2.7, 21.0. Your reason against that (each solve would start cold again, so the month counts it twice) holds for the month.
Fix: put these rows in the table, and say what the person reads that day. Cheapest: the row's answer already has the turn's cost; the day's saving then needs one sentence, or is left out until the room is there.

## F4. A slow house gets its heat after the wish has ended, and the answer hides it
Your table: a wish of 6 h is met after 13 h and 10 h, so at 05:00 and 02:00, for +70 on 31; the night then runs at 21.5 where 18.5 was planned. ADR-R13-004 promises the words "not before tomorrow". `_reached_at` returns None for every instant after the end, so the card says "Not quite there before it ends", the same words as under a power tariff that never gets there.
Fix: return the instant with its own flag, and a row in "A person's view" for this house: what the card says, and that the warmth comes at night.

## F5. Two sentences of the note against each other, and against ADR-R13-004
Section 1: "The comfort weight is not touched." Section 8: "The comfort learner takes evidence from a turn." That learner's output is the comfort weight. ADR: "The comfort weight is never touched by a wish." Either the turn stops being evidence, or the note names the exception and its reason.

## F6. Groups: the day's distance is the wrong one at night (read; being run)
House 21 / 19.5, a bathroom 22 / 22. At night the house is turned down by one, to 18.5: the bathroom's target becomes 19.5, 2.5 K down. Turned up by one, to 20.5: nothing. Fix: the distance of the two schedules in that step.

## F7. `wishes.py` in three shapes
The note names `value` as shared. Two more: R13-PAUSE's draft has `lapse(now, kinds)`, this prototype calls `lapse(now)`; R13-HOT-WATER-WISH adds `next_end(now)` for the one timer, this one has its own way; and HOUSE has moved to `comfort_floor.py`. Say which signature the builder takes if it lands first, and which if second.

## F8. On updating
Right as written, one thing missing: what the person must *do*. First line of the release note: look through the automations that set this thermostat, before updating; without an end half a degree up costs +64 on a day of 31, every day.
decision: owner (weak point 1, not among your three questions): half a degree up in an app, where no end can be given, doubles to triples a heavy house's winter day for good. Recommended: yes, and the row tells the price at once.
