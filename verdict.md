Design review: revise a951c0ef3532f40bca8d3c2140b8b07d481f6523: admitted houses come out worse than today at half-hour cycles, all 120 extra matrix rows were played on the wrong house, and a refused house gets fewer full plans than it does today

Measured at the note's base 6664c6cbdda3 with `spike.patch` and `cure.patch`, in the note's own plant (`proto/cycles.py`, `loop.py` at 853350e6, rows at 48ec9c61). Control: `matrix row 4` gives the stored 16.1799 and 16.4631 exactly, and the refusals split the 1185 rows into 375 and 810 as the note says. The budget, the lift, the drop order and the linprog charge are sound: keep them.

## The six points of the verdict on a3d9d10c

| point | state now |
|---|---|
| 1, a machine that finishes is kept on short plans | **Resolved for admitted houses.** Played by this review at half-hour cycles, a full solve of 1500 s with spread 1.36, today against the rule on one kill pattern: 9 of 10 rows the same, 1 dearer (`install 876`, 25.17 to 25.97, noise 0.02 from one null run). The refused houses have a new fault of the same kind: point 3 below |
| 2, missed hot water | **Resolved for the reported miss**: recomputed, 22 of 24 rows to 0. A forecast miss remains: point 4 below |
| 3, D12 rows missing | **Not resolved**: points 1 and 2 below |
| 4, no independent plant | **Resolved**: the plant is not `ThermalModel`, and runs a closed loop |
| 5, no what-if would ever run | **Resolved**: a job asks for its own number of solves, and the tile says why it waits |
| 6, `linprog` outside the meter | **Resolved**: charged, with its share measured |

## Revise points

1. **harness. All 120 rows of `extra.json` were played on the default house** (design.md section 5, the axis table; `proto/cycles.py`, `play1`). Their config is wrapped twice (`w["config"]["config"]`), while `problem()` and `House` read `w["config"]`, so every setting is ignored.
   - The stored rows show it: "minimal", "two tank + valve smart_write" and "minimal + tanks 120/120/60 L", each with pins, all give 37.4734. The 35 stored plays of admitted extras hold 22 different results.
   - So the rows for power tariff, start price, grid fee, pins, quiet hours, away, two days, own solar and pump off its model show one house, not the layouts they name. The count of 112 holds repeats.
   - Unwrapped, 23 of the 93 admitted extras are combi stores and are refused, so 375 and 810 are wrong as well.
   - Fix wanted: unwrap the config, make the harness fail on a config it cannot read, replay the extras, and correct every count that uses them.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

2. **product-tradeoff-regression. Admitted houses come out worse than today** (design.md section 4, "0 of 112 worse"). Minimum budget (18750) against the pump alone, solved every half hour:

   | admitted row | pump alone | short plan | what got worse |
   |---|---|---|---|
   | two tank, 3000/3000/1500 L, pins, shoulder | 3447.59 | 46307.47 | over the top 21.5 to 83.7 K h; the full plan gives 46312.66 |
   | the same tanks, own solar, shoulder | 3447.59 | 75644.23 | over the top 21.5 to 106.4 K h |
   | the same tanks, learned tight and pump better, winter cold | 42.88 | 1845.41 | over the top 0 to 10.4 K h |
   | the same tanks, quiet hours, winter mild | 815.54 | 816.03 | end heat; comfort is equal |
   | two tank, own solar, winter mild | 23.93 | 37.63 | over the top 0 to 0.25 K h, bill 21.05 to 22.24 |
   | no valve, two zones, own tank, start price, winter cold | 68.31 | 89.85 | over the top 0 to 0.66 K h |
   | the default house, quiet hours, winter cold, winter typical | 60.17 | 106.40 | cold 0 to 0.56 K h; the full plan gives 106.02 |
   | the default house, power tariff, shoulder | 14.44 | 14.50 | starts 0 to 5, bill 0 to 0.95 |

   - The first six use the unwrapped config; the last two are what the file as it stands plays. None falls under one of the five refusals. The null run was made for the quiet-hours house only (0.03); the other rows are held to the note's floor of 0.02 or 0.1 % of the bill.
   - A 2 h cadence is not a safe stand-in. At 2 h, `install 836` and `install 908` were also worse (+24.60 and +692.80); at half an hour both are better (36.95 against 76.52, 148.85 against 269.47). They are not held against the design, but the note's rows at 1 h and 2 h can be wrong the other way too.
   - In the quiet-hours row the harness lets the pump alone run through the quiet hours. If the product also keeps them when no plan is in force, repair the baseline and show it; if not, the row stands under the owner's one number.
   - Fix wanted: find what these rows share and refuse it by name, or cure it. Then play every admitted row at half-hour cycles before approval, not in the fixer's hands: 263 of the 375 had not been played, and the losses above came out of the 33 unwrapped extras and about 50 other rows this review played.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

3. **architecture-unsound. A refused house gets fewer full plans than today** (design.md section 4, "only after four kills running on the schedule above"). The section says such a house stays as today; today it tries a full solve every cycle.
   - After five kills in a row the wait is 48 cycles, a whole day (`WAITS[3]` in `proto/pace.py`). The schedule counts shortened plans, and a refused house has none, so read literally it never tries again. The figures below count cycles, the kinder reading.
   - A week, mean of 50 draws, spread 1.36:

   | a full solve takes | full plans, today | full plans, the rule | hours without a plan |
   |---|---|---|---|
   | 1700 s | 200 | 145 | 11.4 to 54.3 |
   | 1800 s | 170 | 79 | 20.7 to 98.6 |
   | 2000 s | 113 | 22 | 48.5 to 143.6 |

   - In the plant, one day at 2000 s on a day when the wait starts (192 of 200 drawn days): 8 of 9 refused rows worse. Examples: `install 310` 52.73 to 57.96, `matrix row 61` 93.76 to 110.14, `install 274` 2.12 to 8.58, `matrix row 64` 10966 to 22092.
   - Fix wanted: under a refusal the full solve is tried every cycle, always. Add the refused machine that finishes sometimes to `pace.py` and to the test list.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

4. **harness. With weather 2 K colder than forecast, the cured plan still misses hot water that the pump alone does not** (design.md section 4, "The miss is 0"). The note's own `cells_cure.jsonl` has it in `after_cold`: 22 of 24 rows, for example 5765 priced against 0 (8270 before the cure). The note does not say so. That walk is open loop, and new solves may repair it, but the closed loop gives plan and plant the same weather, so nothing shows that they do.
   - Fix wanted: state the figure, and play own-tank rows in the closed loop with a forecast error. Missed hot water is a hard line in the owner's rule.
   Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

## Notes for the fixer

- A plan is let go after three optimisation intervals, at least 90 min (`coordinator.py:805`), and the interval runs from 10 to 120 min. The waits count cycles, so 48 of them are 8 hours or 4 days. Test both ends.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- `refusal.py` asks for `dhw_wood_coil_active`, which does not exist; the property is `dhw_coil_active` (`thermal_model.py:361`). It also works out the need at a fixed 21 C, not at the house's target.
  Carry: R12-OWNER-SLOW-DEVICE-FALLBACK
- `extra.json` belongs to the shared `d12_no_worse` set. Any other group that played it has the fault of point 1.
  Carry: R12-OWNER-CIRCULATION-PLANNING

## Checked and in order

- Null control: the 51 stored houses are equal in plan, cost and objective with and without the spike.
- 22 install rows the note never played, at 2 h cycles: 20 better, none short of hot water, and the 2 worse ones clear at half an hour.
- Seam: one new pure module, and the solver reads no clock. Of the design notes searched (solve-frame, solve-pipeline, solver-objective, nzone-solver, circulation-planning), none claims the budget or `admit_background`.
- Sibling sites: `linprog` has one call, both `SolveLimits` builders are named, and `minimize` is reached only through `_scoped_minimize` and `fd_gradient.py`.
- No card layout is drawn anew beyond one line of tile text; its preview is due with part 2.
- `decision: owner`: none open.
- Not done: the product suites, the 75000 budget on the rows of point 2, and a second kill pattern.
- Token count: not reported by this harness.
