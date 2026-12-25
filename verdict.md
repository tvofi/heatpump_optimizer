Design review: revise 66e84f3bb30f73ce7573d682b9195807e8358c7e product-tradeoff-regression

Judged on my own rows by the bar fixed before the last revision, unchanged. The controls are red in every setting. The two causes named for revision 2 are cured, but two of the added rules break the bar, so the second, unseen set was not opened. This is the third note: by the contract it is now cut to the shape a fixer can start from, and the cut is small.

## What was measured

248 rows with 1004 runs in each setting, the note's own solver, entity minimum 15 °C. Amounts are the whole difference from main, not what lies past the margin.

| rule | one plan for the day | a solve every 30 minutes, minute 0, 10 or 20 | the same, all at minute 10 |
|---|---|---|---|
| (1a) | holds | 3 runs, at most 0.74 kWh further than main's | 5 runs, at most 0.78 kWh |
| (1b) | holds, sum 0.03 of main's | sum 0.12 holds; 1 row, 0.74 kWh over | sum 0.11 holds; 2 rows, at most 0.86 kWh over |
| (2) | holds | holds | holds |
| (3) | holds | 1 row, one start | 1 row, one start |
| (4), house as one mass | 8 rows, at most 0.16 K past the half kelvin | 6 rows, at most 0.14 K | 8 rows, at most 0.13 K |
| (4), floor and room | holds | holds | holds |

Revision 2 broke (1a) in 7 and 5 runs, (2) in 7 and 5, and (3) in 7 and 6 rows, and held (4). So the cure of a pump at rest and the closed tail do their work: (2) now holds everywhere. Starts over all rows, main, revision 2, revision 3: 1930, 1156, 1270 with one plan; 1725, 1167, 1293 mixed; 1711, 1162, 1286 at minute 10.

## The points

1. **"A pump that stopped with less than half a shortest stretch to go is done" is the whole of (1a) and (1b).** It lets a run end up to five minutes of draw short, and the bar allows three. On a pump that draws much this is 0.7 to 0.9 kWh, in runs that main would have filled with one more start or more. With that sentence switched off (`SELF=0`), the failing rows at minute 10 hold (1a), (1b) and (2), and no start is added to the row that has one too many. Wanted: strike it, or let it end a run only with no more left than the bar's margin, three minutes at the pump's highest draw.
2. **Pacing a run booked over 8 hours gives those runs back to today's loop, and with it today's cold house.** All rows that break (4) are such runs. Re-solved, the draw and the house are main's own, which breaks (4) by the same amount; revision 2 held it there, at 0.1 to 0.2 K. With one plan, four of the eight are new: main overdraws and keeps the house warm, while the paced run stops at its kWh and ends 0.5 to 0.6 K cold. Switching the pacing off alone (`LONG=9999`) does not cure it: then the hand-over near the ceiling writes the same loop, and (1a) fails by up to 1.45 kWh. Wanted: say for these runs which of the two is chosen and why, on the bar: today's rule entirely, count and tail included, so that nothing changes there; or revision 2's rule with the room over 23 °C that the note names, measured.
3. **"No row worse by the one number" cannot fail as it is read.** The noise a row is held against is the largest move of any row, and one erratic row sets it: 15590 with one plan in the note's own table, 7.1 and 2.8 re-solved, where the middle change is 0.3. Rows of +1.4 pass under it. Wanted: a row is worse where it is over the larger of its own move under other meter noise and the 95th percentile of those moves, with the largest given beside it.

## For the cut

Kept as they stand: the open-loop target until the count is met, at rest means at rest, no tail under the shortest stretch until the booked end, and the hand-over near the ceiling. Point 1 is one line. Point 2 is a choice between two behaviours that both exist. The row with one start more is not cured by any switch of the note; it may go to the fixer as a carry with its cause looked for.

The combination matrix answers its question: radiators and a buffer on the heating water keep today's rule, for measured reasons. The heavy house and the shut zones are named as an owner decision and stay one.

The four carries received are placed, each with a test. I read `_note_stop` at part 1: it does keep a gap of zero or less from a target at or over the water, as the note says.

Not run by me: the note's own check rows, its `m4_bar.py`, `m4_fold.py` and the other plants. The one number was not measured on my rows.

## Decided by the coordinator, 25 December, for the cut

decision: orchestrator. The next note is judged by this.

- **Runs booked over 8 hours keep today's rule entirely**: no count, no closed tail, no pacing, nothing written differently, so every such run is identical to main's. The note claims nothing for them. This settles point 2.
- **Rule (4) reads:** the house at most 0.5 K under the plan's indoor temperature, or no colder than main in the same row beyond the null spread. The null spread is main's own move in that row between two draws of the meter's noise. In runs of 8 hours or less, where the design acts, the 0.5 K stands as before.
- **Rules (1a), (1b), (2) and (3) are unchanged.** Point 1 still has to be answered.
- **"No row worse by the one number"** takes the rule of point 3: a row is worse where it is over main's by more than the larger of its own move under other meter noise and the 95th percentile of those moves over the rows. The largest move is given beside it.
- **The one row with one start more** is a carry to the fixer, who looks for its cause. It does not fail the next note; a second such row does.
- **The unseen set is opened once**, after the seen set holds by these rules.
Carry: R12-SEAM-actuation-feedback
