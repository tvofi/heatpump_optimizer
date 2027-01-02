Design review: revise 368d98a2775affd38e235b8c4cc511418edd40be
Class: class-open. Runs: `rev2.py`, `houses.txt`, on prototype 851de85b61; SEK, "off" is shown less true. Each rule runs on the same real house. Plain thermostat: at most 0.5 off in six houses.

**First review.** Point 1, second source: answered (by reading `hybrid_source.ran` and the designer's runs; I did not rerun gas). Point 2, windows opened by warmth: answered; I repeat four of its houses, off -5.8, +0.6, -1.3, +11.8. Point 2, the bound: not answered, see 2.

## Blocking
1. **Rule 4 (0.3 K) takes ordinary airing for a loss caused by warmth, and hides a real saving.** Windows opened ten minutes at 7 and 21 cool both houses alike. The rule charges it to the real house and wipes out the gap. January, 30 days:
   | run by price, night | true | shown (rules 4 and 5) | off, rule 5 alone |
   |---|---|---|---|
   | +1/-1, 19.5 (second weather) | 207 (230) | 127 (138) | -9 (-31) |
   | +2/-1, 21 (second weather) | 151 (201) | **-16** (15) | -37 (-48) |
   | +2/-1, 21, a weaker airing (one change of air) | 124 | 35 | -22 |
   | the solver's own plan, 8 days, floor 19 / 21 | 114 / 55 | 105 / 37 | -2 / -7 |
   The note's lowest is -50 on 152. Rule 5 is needed (January +63 to +88 without either rule). Rule 4 is needed only for windows opened by warmth in mild weather (April +163 without it). A trial, not a demand: rule 4 only above 5 degrees outdoors reads -48 to +26 on all the airing rows by price, and -0.9, +21, -0.2 in April.
   Wanted: a rule 4 that leaves airing by the clock to both houses, one zone and two; airing rows in the table and a failing test. Carry: R13-SAVING-HOUSE
2. **The stated bound and the docs sentence are not true.** The note's own two-floor week states 246 for 205: 41 on a bill of 138 (30 %), where the bound says 5 to 7 %. Mine, pump as learned: a 750 l tank that carries the day, March, 114 for 70 (203 for 160); a wood stove 72 for 49; May, windows open at night, heated 2 K ahead, -0.5 for -123. So "up to a third too high in winter" fails, and "can also read too low" is no measure of point 1.
   Wanted: bound and sentence from all rows, high and low, in money and not only as a share. Carry: R13-SAVING-HOUSE

## Answers asked for
- Honest? One number, no range, no rounding down: the error has both signs and follows the house, so either would only look exact. It is honest once 1 is mended and 2 is said plainly. Two unequal floors: -24 to -1. Summer nights open: 0.0 at +1 K, +28 on -32 at +2 K. Carry: dismissed: no change beyond points 1 and 2
- Today's row nearer: yes, a person meets it, in an ordinary January week under the solver (my floor-21 week: +0.9, now +5.6) and with two floors. In May with windows open at night, both read low, -8 today and -23 now. Over a whole month I found today's row nearer only in airing rows. At the update they see "old basis" and no saving until the next whole month. Carry: dismissed: covered by point 2's sentence
- Plans: 14 solves (seven kinds of house, two days) equal to the last bit against base 33fe6194ce. The whole cycle's commands and notices: by reading only. **One reading does change:** the snapshot's new `precipitation` also feeds the interval diagnosis; two floors, 2 mm/h, "unexplained" 0.036 becomes 0.090 K. Keep the rain outside `diag.planned`. Carry: R13-SAVING-HOUSE
- `settled` is called inside `_record_accuracy`'s one guarded step: if it raises, that interval's energy booking is lost too. Guard it alone. By reading. Carry: R13-SAVING-HOUSE
