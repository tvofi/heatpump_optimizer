Design review: revise 853350e6f2b362047bb14d9a3379c612daa2a6e6: product-tradeoff-regression and class-open: Part 1 makes three combi-store rows worse than today by the note's own rule, and it makes houses worse whose curve range starts at 0, where today's pump does stop

Second round. Reviewed: `design.md` and `proto/` at 853350e6f2b362047bb14d9a3379c612daa2a6e6. Base: dc1c212439389e7d4ab7e29e49026b847fb2b64c (v11.0.8). Paths are under `custom_components/heatpump_optimizer/` unless they start with `proto/`.

Two points are left, both in Part 1's table (section 2). Each has a small fix. The idea, the owner module and the order of the parts are sound.

## The five earlier points

| Point | State |
|---|---|
| 1. One number, recount, order of the parts | Method resolved: the number is the admission measure, the parts are ordered, and the lost hot rows are explained. The result does not hold for combi stores: point 1 below |
| 2. Frost look-ahead, unread zone | Resolved: both as today |
| 3. "Tank between" from the layout | Resolved: `buffer_is_store` and a stored volume. See the quick-setup note |
| 4. 4-way valve told apart, law, emitter group | Resolved: law on the stores' bottoms, told apart by the outlet or the stored layout, else as today by name; carry ocp-4 has its test. The emitter design is still at the head the note read, f92d238c |
| 5. D12 rows in the closed loop, planted control | Resolved in the method: 441 rows from the no-worse harness, the rows without a mask are counted, and the planted pump that stands all day comes out worse in 17 cases. Every row is still owed by the fixer |

**The figures on the base.** `proto/driven.py` prints `driven.out` line for line. I did not rerun the note's two samples; I played a third with `proto/loop.py` unchanged (every 4th row, tanks 65 and 50: 111 rows, 222 cases, some of them shared with the note's). Its overall picture is the same: better 83, same 135, over the limit 4, more hot water missed 1.

## Revise

1. **product-tradeoff-regression: Part 1 is worse than today in combi-store rows** (`design.md` "In short", section 6 row "Combi store", section 7). The note reports one house that leans worse inside the noise. My sample has four cases over the limit and one with more missed hot water, all five with a combi store. Solved again, six solves a side, judged by `proto/judge.py`:

   | Row, 3-way valve unless named | Today | Part 1 | Verdict |
   |---|---|---|---|
   | install 119: one zone, combi, wood, tank 65, mild winter | 29.17 to 30.46 | 32.51 to 32.83 | **worse** |
   | install 407: two zones, combi, no wood, tank 50, shoulder | 26.96 to 27.11 | 28.37 to 28.58 | **worse** |
   | install 513: one zone, combi, no wood, tank 50, mild winter | 23.91 to 24.00 | 24.98 to 25.04 | **worse** |
   | install 353: one zone, combi, wood, tank 50, 4-way, mild winter | 173.37 to 220.05 | 175.07 to 221.30 | leans worse |
   | install 855: two zones, direct slab, combi, tank 50 | 11387 to 11557 | 3450 to 5284 | better; hot water inside today's spread |

   The ranges of the first three do not meet. In the first solve the loss is in the bill (+1.0 to +2.9), not in comfort. The kind the note sends to the fixer (one zone, combi, wood) is too narrow: rows 407 and 513 have no wood, and 407 has two zones.

   | Store, my sample | Better | Same | Over the limit |
   |---|---|---|---|
   | Combi, 96 cases | 59 | 33 | 4 |
   | All others, 126 cases | 24 | 102 | **0** |

   Fix wanted: Part 1 leaves every combi store as today, by name in the matrix, and goes ahead for the rest. Or find why the bill rises there, change the rule, and show these four rows and the note's row 117 not worse. Combi stores also gain the most, so the cause is worth finding, but it need not hold up the rest. Correct "one house leans worse" in the summary.
   Carry: R12-OWNER-CIRCULATION-PLANNING

2. **class-open: a supported setup is missing, and Part 1 makes it worse: the curve range that starts at 0** (`design.md` "In short", section 2's last line). The note says the computed curve value is never zero, so today's pump never stops. That holds for the default range of -20 to 20. The form accepts a lower end from -30 to **0** (`config_flow.py:1829`). With 0, a step without heat gives a value of 0 once the smoothing has run out (`optimizer.py:6614-6634`), `curve_driven` is false (`coordinator.py:4652`), and today's pump does stop when idle and warm. Section 2's last line, "Nothing above: run", takes that stop away behind a proven tank.

   Measured with the product's own curve value in place of the "today" rule. With the default range (6 rows) the pump is forced on in 96 of 96 steps, as the note says. With the lower end at 0 (17 rows): worse 5, better 5, same 7. Four of the five solved again, four solves a side:

   | Row, lower end at 0 | Today | Part 1 | Today's stop kept, plus the new stop |
   |---|---|---|---|
   | install 657: two zones, wood, coil | 1527 to 1538 | **3239** | 1000 |
   | matrix row 35 | 285 to 298 | **536** | 224 |
   | install 535: one zone, wood | 1.15 to 1.40 | **1.63 to 1.83** | 0.11 to 0.36 |
   | install 45: one zone, wood coil | 14.34 to 14.39 | 14.42 to 14.50, leans worse | 14.39 to 14.45 |

   In the first two the rooms go further over the top of the band (peak 1.96 to 2.57 K, and 0.91 to 1.18 K), which is the harm the owner reported.
   Fix wanted: the last line becomes "as today" for a proven tank too, so that Part 1 can only add a stop, never remove one. For the default range this changes nothing. In the four rows above it is clearly better than today in three, and level within a few hundredths in the fourth. Add the matrix row "curve range starting at 0", with a play and a write test, and correct "never stops" and "always on is what today means".
   Carry: R12-OWNER-CIRCULATION-PLANNING

## Notes for the fixer (not revise points)

- The closed loop's "today" is the constant "always runs". Let it use the product's own curve value and `space_pump_should_run`; point 2 stayed hidden because it does not. The loop's rule "today's other rules" also contains the new stop, so its label is not exact.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- "A stored number is an answer" is not quite so: quick setup stores 500 L when the user says yes to a buffer tank (`quick_setup.py:87`). The question does ask for a tank "large enough to store heat", so a tank stands between; only its size is a guess. Name it in section 3 and in the matrix, with a write test.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Part 2 misses more hot water in 18 re-solved cases by `proto/judge.out`, not 14 as the note says twice. The refusal stands.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- `circulation.py` is also a hot file of R12-SEAM-cycle-lifecycle, whose design (3dfeec06) makes the pump's send wait for its call and gives the shutdown one wait. Section 9 does not name it. Go serial with it, and build the hand-back at Home Assistant's stop on that wait. `off_restore.py` says that a stop changes nothing, so that text moves too.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- The coordinator has `_delivered_floor` for the bottom of the band now, but nothing for the target or the top. Take both from the plan's own step, not from a second derivation.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- The note says `custom_components/` on main 78ae7f5d is the same as the base. It is not: 69 files differ. The pump's decision (`_async_drive_pumps`, `pump_schedule.py`, `circulation.py`) is unchanged, also at 4c839452, so nothing measured here depends on it.
  Carry: dismissed: no effect on the design

No owner decision is open.

Not checked: any product test suite; the rows of the 441 that no sample played; a solve every hour; the fifth worse row of point 2 (install 167) in repeated solves; why the bill rises for combi stores; the learner table, the 24 h run and the hand-back in code; Part 3's telling apart in any plant. The plant is the note's own. The scripts for point 2 are described here and not attached. No seat token count is reported by this harness.
