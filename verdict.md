Fix review: blocked d41af7ab64ecc2bb7847adb74166d82e39d1beaf product-tradeoff-regression: four cells of the group's own table still ship a plan that heats the tank to the end for nothing, 42.7 SEK where the same solver holds one at 28.0 SEK without a miss

R12-SEAM-solver-tank-credit, r3, stacked on 00adb22c (#4871). A delta review from 7877bed3: one commit, `optimizer.py`, `tests/features.py`, `tests/features_plan.py`, `tests/structure_budgets.json`. The time of the last review is repaired. One finding stands, and the next head should touch nothing else.

## The finding

A combi store of 300 l, 12 hours, outlet limit 55 C, prices 0.5 and 1.5 SEK/kWh. At the ceilings 21.2, 21.3, 21.5 and 23 C the plan runs the pump at 2.7 kW for the last three and a half hours, after the last hot water is served, and leaves the tank at 53.7 C. No end credit pays for that.

| Ceiling | shipped: objective, cost, saving | with one other start: objective, cost, saving | 7877bed3: objective |
|---|---|---|---|
| 21.2 C | 216.73, 42.68, -15.34 SEK | 190.80, 29.64, -4.38 SEK | 216.73 |
| 21.3 C | 146.37, 42.73, -15.38 SEK | 120.99, 28.30, -3.05 SEK | 120.37 with a priced miss of 126 |
| 21.5 C | 70.02, 42.74, -15.40 SEK | 53.48, 29.78, -4.52 SEK | 70.02 |
| 23.0 C | 51.51, 42.74, -15.40 SEK | 40.34, 29.56, -4.30 SEK | 51.51 |

No plan in the table misses hot water, but for the one named. At 21.1 C the solver itself ships 28.04 SEK with the tank ending at 26.4 C. Given that plan as the previous one, it keeps it at 23 C: objective 38.82 against 51.51, so the better plan is allowed there and the search does not reach it. The cell at 21.1 C with prices 0.1 and 6.0 has the same fault in small: 345.97 shipped (342.86 at 7877bed3), 335.87 with the other start.

**Cause** (ev/trace.txt, 23 C). The serving arm has one start, the ordinary plan, whose priced miss is 869,000. The first descent raises the whole day against that miss, also the 14 steps after the last hot-water need: 12.4 kWh late, objective 60.4. Once the miss is gone the descent stops there. The cap round then takes that plan, clipped, as a start (52.0) beside the ordinary plan and the price-ranked one, and stops at 52.05 with 9.4 kWh late. **No start anywhere shows the search a plan that serves the hot water and is off after the last need for it.**

**What is asked for:** the serving arm's descents get such a start, in the cap rounds as well as in the first solve. As a proof of the cause only, I put the first start's steps after the last hot-water charge at their lower bound. In place of that start, it gives the table above with 26 descents for 20; as a further start, the same plans with 32; in the first solve alone, nothing changes. In the other cells with the limit nothing rises by more than 0.08; those without it were not run with it. Another form is as good if the four cells come down. The test: the four cells' late heat after the last hot-water need, and their objective, on more than one processor.

## Accepted, not to be touched

- **Hot water:** all 20 cells ship without a miss. At 00adb22c 15 of them miss, at 7877bed3 one (21.3 C).
- **One solve a round, and the serving arm alone where it made the plan.** Read as a change of behaviour: against 7877bed3 18 of the 20 plans are the same to 0.0001 kW. One is the 21.3 C cell, now served. One is 21.1 C at 0.1 and 6.0, 3.1 higher in the objective and 2.8 SEK cheaper. `tests/features.py`'s check now asks for one seeded solve a round, which is what the code does.
- **Time**, CPU per solve here, this head against 00adb22c: with the limit 3.3 to 6.9 s against 2.2 to 4.7 (7877bed3: 3.4 to 21.9), without it 1.3 to 2.8 against 1.1 to 3.4. Two cells stand at twice or over, both at 0.1 and 6.0 and timed again in ev/two-cells-time.txt: 21.1 C at 6.2 against 3.2 (1.9 times) and 21.2 C at 4.6 against 1.9 (2.4 times). In seconds that is small, and quality goes first: the finding's repair may add descents, with the table given. My 24-hour house, 500 l, takes 57 and 79 s for its first two cycles, 115 and 65 before.
- **Shoulder day** ("cheaper than holding the setpoint", 4.76 against 3.96 at 00adb22c in the cloud). 3.96 is the thermostat's cost in the same run and no earlier plan. Here the plan costs 4.68 at this head, at 7877bed3 and at 00adb22c, and 4.67 on main 4230235a: this group does not move it. The plan leaves 2.5 kWh more heat in slab and room than the thermostat, worth about 0.68 SEK at the day's mean price, which the check does not count. With it the two are about even. Whether the check should count stored heat is not this group's question. Main passes it in the cloud and fails it here.
- **The backtest's storage check** (`storage pays where the spread is wide`) is not re-based: `tests/backtest.py` has no line changed against 00adb22c.
- **Reuse of descents:** this tree has one form, #4871's `_descend` memo. `fd_gradient.run_once` is not in it; it comes with batch C. The join has to keep `run_once` alone and drop `_descend` and `_DescentMemo`.

## Not run

`tests/features.py`, `features_plan.py`, `stress.py`, `backtest.py`, `entities.py`, structure, mutation, other processors. No sweep of houses without a combi store over the single solve a round: by reading, a round's starts hold every ordinary start, and in a two-floor house only the two best go on. The cloud measurements of the forms are not in yet, and nothing above rests on them. `pending-ci: gate`.

## Notes

- The body of this head is not on origin yet. It owes what became of #4871's D0-s1-02, D0-s1-03, D0-s3-02, D2-s3-06 and D7-s2-06; the away store with a disinfection due (48.7 C reached), before and after, with the cause; and which change of behaviour moves 40 of 54 stress plans. Ids of these groups without a published section stay open carries on the roster.
  Carry: R12-SEAM-solver-tank-credit (item body-answers)
- One descent reuse at the join with batch C.
  Carry: R12-SEAM-solver-tank-credit (item one-reuse)
- The shoulder check leaves out the stored heat.
  Carry: R12-CLASS-CLOSE-PRODUCT (item shoulder-stored-heat)
- Objective before and after on houses without a combi store whose tank reaches its cap, one floor and two, for the single solve a round.
  Carry: R12-SEAM-solver-tank-credit (item single-solve-null)
