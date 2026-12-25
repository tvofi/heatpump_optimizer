Fix review: blocked 0d93479e41e951918029a19ceeeff418d6fd2c8e row-worse: matrix row 7 is dearer with the stop in 22 of 24 three-day pairs over six other plants, behind both valve kinds
pending-ci: gate

**Install 661 is cleared.** With the hot-water coil in the plant it misses no more hot water than today in any of 12 named pairs (both valves, both start tanks, three draws), nor in 12 more pairs in six other plants. Its number falls in all 24. Install 655 is cleared the same way, 24 of 24. The coil is the right correction: both installs have one, the plan counts on it, and the first harness left it out.

Second fix review. Judged: Part 2 in full (`ece754ae17...0d93479e41`), Part 1 against the block at ece754ae17, own diff from 4a44a6f34277cbe03b5208247b718418bf136c6e. I found no wrong behaviour in the code. One supported row is still worse, and it is worse than the body says.

## Blocking

1. **Matrix row 7 gets worse, and not only behind the 3-way valve.** One zone, `valve_upper_direct_slab`, 200 L buffer with a wood tank thermometer, warm summer. Harness: `dev/audit/harnesses/r12_circulation_tank_stop.py`, the fixer's, three days, `today` against `stop`; `part1` gives the same numbers as `stop` in every pair.

   | Plant | 50 °C, 3-way | 50 °C, 4-way | 65 °C, 3-way | 65 °C, 4-way |
   |---|---|---|---|---|
   | the harness's own | +5.9 on 376 | -18.9 on 1139 | +6.7 on 626 | -135.4 on 1589 |
   | seed 11 | +15.6 on 783 | -22.5 on 971 | +43.8 on 1042 | -108.7 on 1445 |
   | seed 12 | +10.0 on 527 | +8.5 on 639 | +25.1 on 754 | +18.1 on 932 |
   | seed 13 | +2.3 on 212 | +1.7 on 232 | +4.0 on 388 | +2.8 on 415 |
   | seed 14 | +6.0 on 661 | +5.1 on 701 | +11.1 on 892 | +7.5 on 994 |
   | seed 15 | +6.8 on 411 | +6.1 on 446 | +9.4 on 617 | +8.8 on 690 |
   | seed 16 | +11.4 on 811 | +9.2 on 953 | +26.8 on 1008 | +18.0 on 1225 |

   A seed redraws the plant's parameters within the harness's own 15 %. The harness always plays seed 1 behind the 3-way valve and seed 2 behind the 4-way one, so the body has seen one plant per valve.

   - **This answers the body's third question.** Judged by the cell, the row is worse. Judged by the row, all four cells are worse in five of the six new plants, so the sum does not save it either. The null control moves this row by less than 0.3.
   - **Cause, from a trace of seed 16, 3-way, 65 °C.** The tank stands at 32 °C, so there is almost no heat worth keeping. The pump stops at 21:15 with the room at 23.0 °C, stands 11 hours through the coolest part of the day, and starts at 08:15 when the room is back at 21 °C, just as the next hot day begins. The heat the slab would have taken at night arrives in the morning. The bill is the same 6.36. The room is over the band for as many hours, but deeper: the band terms go from 415 to 423 on day two and from 412 to 430 on day three.
   - **Part 2 cannot repair it.** This row buys no space heat, so no plan changes when the heat comes out.

   To clear it, the stop needs a general reason not to begin when the heat it holds back comes out into a warmer time than now. The solve already prices the band and knows the weather and the day's sun, so one judgement there would do, for example the plan's own number with the stand against the plan without it. A limit that names this row or this layout would break the owner's note on special cases. Then play row 7 in several plants, not one.
   Carry: R12-OWNER-CIRCULATION-PLANNING

2. **A name in the product's code that does not exist.** `pump_schedule.py:266` sends the reader to `circulation.planned_stop`; the function is `circulation.planned_flow_of`. One word, to be mended with item 1.
   Carry: R12-OWNER-CIRCULATION-PLANNING

## Install 8: not a block

The named cell reproduces: 3-way valve, start tank 65 °C, missed hot water 0.78, 0.32 and 0.33 h today, 0.48, 0.17 and 0.03 h with Part 1, 0.75 h in all three draws with both parts. Today's own figure moves by 0.46 h when the price moves by a millionth, so 0.75 lies inside today's own spread. In six other plants, start tank 65 °C, 12 pairs: both parts together miss more in one (1.02 against 0.92 h, 3-way) and the same or less in eleven. The sum over the four named cells falls in every draw: 5.19 to 3.88, 3.13 to 2.33, 4.49 to 3.99 h.

Part 2 does take back some of what Part 1 gains behind the 3-way valve: against Part 1 alone it misses more in 3 of those 6 plants. See the note on the stand hours.

## Mutation proof

18 mutants of Part 2, mine, one at a time on a copy of the head: 18 of 18 red in `tests/features_actuation.py` or `tests/features_model.py`; the copy without a mutant is green in both. They drop the flow from the single-zone law, the two-zone law, each of the three batch laws, the joint walk and the stepped walk; the listed room's target; the wrap into the next day; the stop that holds now; the fired store; the telling itself; the gates for a pump that is not driven, an override, hand pins and an unread zone; the second solve's horizon; and the full tank's repair.

## What else was checked

| Item | Result |
|---|---|
| Named cases, 48 pairs | Part 1 alone: more hot water missed in 0, dearer in 6. Both parts: 3 (install 8) and 6. The 6 are matrix row 7. As the body says |
| Other plants, installs 661, 8, 655 | 36 pairs at a 65 °C start: 36 better on the number, 1 with more hot water missed |
| New sample | 37 rows from the summer and shoulder climates, by position, one cell each: the stop acts in 16, 12 better, 25 the same, 0 worse, 0 with more hot water missed |
| Null control | 16 three-day pairs with the price moved by a millionth: largest rise 0.137. Hot water missed moves by more than 0.05 h in 2 of them, both install 655 |
| Every walk of the plan | step, joint walk and batch, one and two zones, direct slab and second source carry the flow. The savings reference and the what-if pair keep today's pump on both sides. Zone groups and combi stores never get a flow, since `tank_between` refuses them |
| Hand pins, overrides, a reading lost, no pump driven | the solve is told nothing; read in the code, and covered by the mutants above |
| Special cases | Part 2 adds no constant, threshold or branch for a row. The stand comes from the live rule itself |
| Release of the refusal | unchanged from Part 1: the stop ends by itself, no person needed |
| Protected files | `VERSION`, manifest version, notes, golden files, claim files and `features_frozen_budgets.json` untouched by this diff. No budget row rises |
| Join with main | conflicts, and the same list of files conflicts at batch D's old head, so none is this change's |

## Notes

- Note: body-figure: the body gives matrix row 7 as +5.2 on 399 and +7.8 on 660, and 42 and 153 better behind the 4-way valve. This head gives +5.9 on 376, +6.7 on 626, 18.9 and 135.4, the figures of the first review.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: known-limit: the stand hours are read once, on a plan whose rooms were warmed by moving water, so late in the day they are too many. The body says so (95 steps against 24). The second plan is taken without being compared with the first. The comparison asked for in item 1 would also catch this.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: solve-time: where the plan holds a stand the house is solved once more. In a day of install 8 the four solves took 1.6, 2.3, 7.3 and 1.3 s of processor time untold and 2.4, 3.4, 13.1 and 1.1 s told; install 655 did not change. Measured on a box that was running other plays, so only the ratio means anything. The body gives no figure for a small computer.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Note: harness-one-plant: the harness has no option for the plant's seed. One would have shown item 1 before the handoff.
  Carry: R12-OWNER-CIRCULATION-PLANNING

## Not checked

The wide three-day play of every case where the stop acts, which the body says is owed on the joined head; the one-day run of 988 pairs; the architecture score; `golden`, `env_drift`, `entities` and the mutation table; the red history of the commits, which is not read in a box; the join with batch D2. The plant is the fixer's harness with other seeds, not a second one of my own. The wrapper that sets the seeds, the sampler, the trace and the mutant driver are mine and are not committed.

RESULT three-day named cases: 48 pairs, 6 worse on the number, 3 with more hot water missed
RESULT install 661: 24 pairs, 0 worse, 0 with more hot water missed
RESULT matrix row 7 in six other plants: 24 pairs, 22 worse
RESULT three-day new sample: 37 pairs, 0 worse, 0 with more hot water missed
RESULT mutants: 18 of 18 red
