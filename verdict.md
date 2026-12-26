Fix review: blocked b9759189e037f00d6e201dd1fe4c9143343486c9 row-worse: install 969 is dearer with the stop in 3 of 4 plants at a solve every 2 hours, up to +995 on 2082, and in the plant played at the default 30 minutes
pending-ci: gate

**The block at 0d93479e is resolved.** Matrix row 7 is today's play to the last digit in every pair I played, and the reason is general. A different supported row, install 969, is worse, so the change is still blocked.

Third fix review, a delta review: `0d93479e41...b9759189e0`. Harness: `dev/audit/harnesses/r12_circulation_tank_stop.py` at this head, the fixer's, three days, with other seeds.

## Is the old block resolved by one general reason?

Yes. The plan is made with the stand and without it, and a stand begins only where the first is lower. No row, season or fitted number is in it.

- The second rule, no stop where a wood tank stands outside the plan's model, is the limit of the same reason: the plan cannot rank heat it does not hold. In the code that tank's temperature is cleared before the solve (`coordinator.py`, `two_tank_modelled`). It covers 62 of the harness's 247 rows.
- It is needed. With that rule removed and a top thermometer named on row 7, the ranking alone leaves 2 of 16 pairs worse: +6.2 on 971 and +26.6 on 1445, plant 11, 4-way. The rule blocked last time (`part1`) is worse there in 14 of 16.
- It has a price. With the rule removed, 34 other excluded rows, one cell each, are 14 better, 20 the same, 0 worse. They stay as today, which the owner's rule allows.

## Blocking

1. **Install 969 gets worse** (`two tank + tanks 120/120/60 L`, two zones, 4-way layout). The user may set 10 to 120 minutes between solves; 30 is the default (`config_flow.py:1820`). One number per pair, stop less today:

   | Solve every 2 h | 50 °C, 3-way | 50 °C, 4-way | 65 °C, 3-way | 65 °C, 4-way | The row, today to stop |
   |---|---|---|---|---|---|
   | plant 11 | +6.0 | +26.9 | -3.6 | -49.0 | 1641 to 1621, better |
   | plant 12 | 0.0 | +9.8 | 0.0 | +44.5 | 1051 to 1105, worse |
   | plant 16 | 0.0 | +543.3 | 0.0 | +451.4 | 2082 to 3077, worse |
   | plant 23 | 0.0 | +43.2 | 0.0 | +57.1 | 917 to 1017, worse |

   | 65 °C, 4-way, other intervals | Today | Stop |
   |---|---|---|
   | 30 minutes, plant 16 | 1163.1 | 1389.0, worse |
   | 1 hour, plant 16 | 1164.6 | 1389.6, worse |
   | 1 hour, plants 11, 12, 14, 15, 23 | 986.5, 599.4, 305.5, 431.6, 518.1 | 727.9, 327.2, 282.7, 377.0, 292.7, all better |

   - The null control moves the 65 °C, 4-way cell by 0.01 in each of the four plants at 2 hours. Hot water missed is the same on both sides.
   - At 1 hour the 50 °C, 4-way cell is better in both plants played (12 and 16). In plant 16 the two 4-way cells together are still worse: 2036 to 2130.
   - **Cause, from a trace of plant 16, 65 °C, 4-way, hourly.** At 21:00 the room is at 23.3 °C, over its top. The plan with the stand ranks lower by 4.2 on 320, and it buys 6 to 7 kWh into the tank it has just closed. At 02:00 the buffer stands at 73 °C. The kept heat then comes out into rooms that are warm already: the peak goes from 1.38 to 1.69 K over the top.
   - **It comes from telling the plan (Part 2), not from the ranking.** In that cell at 1 hour the stop with an untold plan (`part1`) gives 655, against 1165 today and 1390 with this head. With the ranking switched off and the plan still told it gives 1419. At 2 hours `part1` gives 449, 284, 655 and 269 in plants 11, 12, 16 and 23, better than today in all four.
   - So the ranking compares two plans by a number that credits heat put into a shut tank with more than the house gets from it. One pair (plant 11, 50 °C, 3-way) is dearer by 6.0 although the pump never stood: the purchase alone did it.

   To clear it, the plan that is told of the stand must not gain by buying heat it can only let out into warm rooms. The reason should lie in how that heat is priced or walked, not in a limit for this row. Then play install 969 in several plants at the intervals a user can set.
   Carry: R12-OWNER-CIRCULATION-PLANNING

2. **The harness judges at an interval the product does not have.** `STEP_H` is 6 hours; the form's longest is 2. Every three-day figure in the body, and in the two earlier verdicts, was taken at 6. The interval decides the sign: install 489 with a fire into its buffer (`--fire`, 65 °C, 4-way) is worse by 728 on 417 at 6 hours and better by 153 on 354 at 2. The default should be one the product runs at, with the longest one played beside it.
   Carry: R12-OWNER-CIRCULATION-PLANNING

## The body's question: does the row decide, or one cell?

The row. Install 8, plant 16, 65 °C, 3-way misses 1.02 h of hot water against 0.92 in my play, while its other three cells miss the same or less, and the plant's four cells together go from 5.54 to 5.39 h. I do not block on it. Install 969 is judged the same way, by the row, and is worse.

## Mutation proof

13 mutants of this round's lines, one at a time on a copy: 13 of 13 red in `tests/features_actuation.py`; the copy without a mutant is green (439 checks). They cover the ranking always kept, a tie kept, a begun stand ranked again, the live stop deaf to the plan or ended by it, the exercise run left out, the wood tank let in, the answer always yes or never published, a refused stand's flow or solve state left behind, the repair with moving water, and the plan's own walk.

## What else was checked

| Item | Result |
|---|---|
| Matrix row 7, as it is | 4 pairs in plant 16, and 24 in plants 11 to 16 with the wood-tank rule removed: the pump never stands, the same number. The row names only a bottom thermometer, so the stop could not act there in any case |
| Installs 8, 655, 661 | 84 pairs at 6 hours, seven plants: 64 better, 19 the same, 1 worse by 0.032 on 28.7 (install 655; the null moves that install by more) |
| Hot water, install 655, plant 2, 65 °C, 4-way | 0.17 h against 0.00 in one draw, 0.00 on both sides in four more: noise |
| Reached rows in summer and shoulder climates | 116 rows, one cell each, 6 hours: 30 better, 85 the same, 1 worse (install 969, +175 on 517) |
| Reached rows in winter | 9 rows, one cell each: all the same |
| A fire into the buffer | 15 pairs at 6 hours: 3 better, 10 the same, 2 worse (install 489 above; matrix row 36, +0.5 on 98) |
| State after a refused stand | the shipped plan's own solve state is put back; the horizon a refused solve leaves is not read again |
| Release of the refusal | unchanged: the rooms, frost, the floor or the tank line end a stand; no person needed |
| Suites | `features_model` 672 checks green, `structure` passed |
| Protected files | `VERSION`, manifest, notes and golden files untouched in this delta; one budget row falls by 3 |
| Join with main | conflicts in the same 11 files as batch D's old head alone |

## Notes

- Note: body-stale: BODY.md on the handoff-body ref still describes ece754ae. The body for this head was refused by the lint and lies on `handoff-wip/r12-owner-circulation-planning-body`. I read both.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: body-figure: that newer body says 107 warm rows with 0 worse. Install 969 was played there in one cell only, at 6 hours.
  Carry: R12-OWNER-CIRCULATION-PLANNING

## Not checked

Plants beyond one at 30 minutes; every row but installs 969 and 489 at a supported interval; the architecture score; `golden`, `env_drift`, `entities` and the mutation table; the red history of the commits, which is not read in a box; the join with batch D2. The plant is the fixer's harness with other seeds, not a second one of my own. The trace, the two altered copies of the harness, the sampler and the mutant driver are mine and are not committed. A first try at removing the wood-tank rule played row 7 without its top thermometer and so showed nothing; the figures above are from the second.

RESULT matrix row 7: 4 pairs as it is, 24 with the wood-tank rule removed, 0 worse; with a top thermometer and the rule removed 16 pairs, 2 worse
RESULT install 969, a solve every 2 hours: 16 pairs, 8 worse; by row 3 of 4 plants worse
RESULT install 969, 65 C, 4-way, 1 hour: 6 pairs, 1 worse; 30 minutes: 1 pair, 1 worse
RESULT warm reached rows, 6 hours: 116 pairs, 1 worse
RESULT mutants: 13 of 13 red
