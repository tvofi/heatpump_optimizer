Fix review: blocked 3bc41d8795f8e2915d1b7391a74b34b5993dc996 product-tradeoff-regression: one of the four cells still ships the plan that heats the store to the end for nothing, 42.7 SEK where the same second descent, started a tenth lower, ships 28.2 SEK

R12-SEAM-solver-tank-credit, r4, stacked on 00adb22c. A delta review from d41af7ab: one commit, `dhw_charges.py`, `dhw_planner.py`, `optimizer.py`, `tests/features.py`, `tests/features_plan.py`, one survivor file, `tests/structure_budgets.json`. Three of the four cells are repaired. The fourth needs a few lines; nothing else has to move.

## The finding

300 l combi store, 12 hours, outlet limit 55 C, prices 0.5 and 1.5 SEK/kWh, read on macOS arm64 with Python 3.14:

| Ceiling | d41af7ab: objective, cost | this head | second start at 0.9 (below) |
|---|---|---|---|
| 21.2 C | 216.73, 42.68 SEK | 190.98, 28.58 SEK | 188.38, 28.36 SEK |
| 21.3 C | 146.37, 42.73 SEK | **146.37, 42.73 SEK, the same plan** | 120.84, 28.16 SEK |
| 21.5 C | 70.02, 42.74 SEK | 51.81, 28.64 SEK | 50.23, 28.09 SEK |
| 23.0 C | 51.51, 42.74 SEK | 39.42, 28.64 SEK | 39.15, 28.37 SEK |

At 21.3 C the pump runs 9.4 kWh after the last hot-water charge, and the store ends at 53.7 C.

**Cause** (ev/trace-21.3.txt). `descend_quietened` does start its second descent from the plan that is off after the last charge. That descent stops at 183.3 with `ABNORMAL`, L-BFGS-B's failed line search, on a corner of the ceiling's price. 183.3 is above the first descent's 146.9, so the first plan ships.

**It is not the order of equal prices.** The cell gives the same plan with the price-ranked start's ties in this machine's order, early first and late first. So the body's explanation holds for the ranked start, but this is a second difference between machines, in the line search. The new check in `tests/features_plan.py` ("a combi store is not heated on after its last hot-water charge") asks for less than 0.05 kWh late and an objective under 127 in this cell in both orders. Here it reads 9.40 and 146.37, so the check would be red on this machine. I ran the cell under the check's own conditions, not the script. Seven ceilings beside it (21.25, 21.35, 21.4, 21.6, 21.8, 22.0, 22.5 C) are all repaired, at 28.5 to 28.6 SEK, though the second descent also ends `ABNORMAL` in several cells. Which cell gets stuck is chance, so another machine may well have another one.

**What is asked for:** the second descent must not start on the corner where it gets stuck. The smallest form I found (ev/variants.py, `scaled`) is the same start times 0.9: `descend([0.9 * quiet])`. It gives the last column, and a lower objective than this head in all four cells and in all seven ceilings beside them (ev/variants.txt, ev/seven-ceilings.txt), at 28.1 to 28.4 SEK without a miss. It costs 24 descents for 20 and 6.3 to 7.6 s against 4.7 to 6.2 on a loaded machine. I tried only 0.9 and only these eleven cells; the fixer checks it on the other sixteen and on the 31 houses, against the time bar. A further descent from halfway between the quiet start and where the second one stopped (`again`) also repairs 21.3 C (123.04, 28.60 SEK, 22 descents) and changes nothing in the other three. No help at 21.3 C: the round's own two starts cut after the last charge, beside the quiet start or each alone (183.3 again).

A start off the corner lowers the chance of a stuck descent and does not exclude it. The four cells and the seven beside them are the test.

Carry: R12-SEAM-solver-tank-credit

## Accepted, not to be touched

- **Hot water:** no cell of the 20 misses any (ev/cells-head.txt).
- **Nothing else moved here.** Of the 20 cells four differ from d41af7ab: the three above, and 21.1 C at 0.1 and 6.0, better at 335.3 against 346.0 and 82.6 against 86.7 SEK. All ten cells without the limit ship the same plan to 0.0001 kW, also without the price-ranked start.
- **Time:** CPU per solve 3.8 to 7.4 s with the limit and 1.7 to 3.3 s without, against 3.3 to 6.9 and 1.3 to 2.8 for d41af7ab, on a machine that was more loaded this time. The body's paired table is the better reading and is inside the bar given.
- **The reused first hot-water build** (`first_build`): I compared what the build reads from the horizon with what changes between the solves of one `optimize`. Pins and valve targets change and are in the key. The space ceilings change and are not read. The planner lives for one `optimize`. The solve does not write into the kept build or the requirement it hands on.
- **The round without a lowered ceiling:** at most one, only for a plan of the serving arm with late heat, and the better plan ships.
- **Houses without a combi store** cannot reach the new code: `serve_from` is set only where a serving arm made the plan. Read in the code; the body's 19 houses and 54 scenarios were not repeated.
- **The body answers what was owed:** the shoulder day, the stress plans that move, #4871's five ids (none built), the backtest's thin margin, and the 48.7 C house, for which it gives a described house instead. The five ids stay open on the roster.

## For the join with batch C

`git merge-tree` with 18316ac1 stops in `dhw_charges.py`, `optimizer.py`, `features.py`, `features_plan.py`, `physics_metamorphic.py`, the claims and two budget files. `_relaxed_plans` calls `_descend` through a new inner function. When the join keeps `run_once` and drops `_descend` and `_DescentMemo`, that inner call has to change too, and the check that hands `_relaxed_plans` a stub `_descend` with it.

Carry: R12-SEAM-solver-tank-credit

## Not run

`tests/features_plan.py`, `tests/features.py`, `tests/entities.py`, `tests/stress.py`, `tests/backtest.py`, `tests/structure.py` and the mutation tables: pending-ci: gate. The fixer's 20 hand mutants were not repeated.
