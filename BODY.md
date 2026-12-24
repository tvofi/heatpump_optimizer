A tank's stored heat is priced at the COP of the temperatures it spans, the savings reference of a two-floor house starts where the plant holds its floors, the solver no longer stops on the comfort floor's corner, and a combi store's plan serves its hot water. Stacked on 00adb22ce8 (#4871 merged with 1a9285d3). Approved shape: ADR-R12-052; the last two parts are the orchestrator's ruling and carry.

**`tests/backtest.py` is green, and its storage check is not re-based.** It reads 1.234 SEK on Haswell, 1.033 on SkylakeX, 1.170 on Nehalem and 1.059 on Sandybridge against its 1.0 (0.959, 0.833, 0.794 and 0.544 before this repair). **The margin is thin**, because the check's own quantity lies there: with about twenty descents per arm the typical day settles near 2.19 and the flat null near 1.16, so near 1.03. The base's 1.25 to 1.82 held solver error in the 99 L arms. A later change can turn it red without a fault.

- **Tank price.** `heat_price.tank_span_per_cop` integrates 1 / `marginal_cop(T)` between two tank temperatures. `_terminal_cost` (objective) and `_deferred_energy_cost` (saving) both read the same curve, for the buffer. The scalar and batch terminal costs still share one per-plan function.
- **Hot-water row**, same rule. Measured first: the settlement over-credited a warmer tank by up to 1.17 SEK at a flat 1.5 SEK/kWh (35 to 50 C, -10 C outdoors). It now credits what the charge costs.
- **Held state.** `_thermostat_held_state` opens a two-floor reference at the steady state its own step keeps (`valve_store.settled_floors`): no valve, valve or slab shunt, one circuit capped or idle, and past the pump's rating. It opened with both floors at the target, which one pump cannot hold.
- **Plans do not move through the held state.** The solver's starts were anchored on the booked reference, so a new reference would have moved plans. They keep the level-floor schedule (`_start_anchor`), one more reference run per two-floor solve.
- `REFERENCE_BASIS` goes from 5 to 6, once for both parts.

### The time a solve takes (the last two commits, on batch D's 72bbd506)

The cap repair's rounds had made some combi houses three to five times slower than 00adb22ce8. Four things change, and none reads a clock:

- **A hot-water build is made once for the same inputs** (`dhw_charges.known_build`). Its key is everything the build reads: the horizon's, the planner's and the call's own values. A check changes each of them.
- **The tank walk ends at the first shortfall** (`walk_to_shortfall`), eight steps at a time. Every greedy pass buys the same: 2838 passes of 51 rows compared with a run that reuses nothing.
- **A space search is made once for the same inputs**, across the rounds. Beside a combi store the key also holds the flux and the requirement the objective binds (`_beside_key`).
- **The best round ships**, all rounds judged by the objective plus the hot-water miss. The last one shipped before and could miss water an earlier one served: house 22 missed 387, now 0.

**The limit (`CAP_REPAIR_WORK`, 3.8 times the evaluations spent before the repair) is a backstop, not the saving.** It saved more at 1.5, but the measured houses end their rounds from 1.27 times on without a clear gap, so a limit in there let a price's last digit choose the plan: house 3 shipped a plan of objective 98.8 or 108.1 (SEK with penalties, not seconds) by the machine. What 3.8 stops: pending-ci: job-solver-tank-credit-r8-stops, each of the 51 rows at 3.8 and without a limit. The saving that remains is the reuse and the short walk.

Seconds on the r6 machine (Xeon, 2.10 GHz), 51 rows, 00adb22ce8 / 72bbd506 / this head: pending-ci: job-solver-tank-credit-r8-set, at this head

Measured before that, in seconds, on the same machine type at an earlier head without a limit, 00adb22ce8 first: house 3 7.4 and 37, house 6 7.6 and 24, house 7 2.6 and 6.4, house 17 3.6 and 11, house 18 7.0 and 16, house 22 3.9 and 13, house 27 5.4 and 23. **For this head, about 37 s for house 3 is a projection from that measurement until the table above is in; the seconds with lockstep are not measured yet.** No release is stamped until every house reads 30 s or less with lockstep in the batch.

**What a long solve does to a running house**, read from the code:

- **It does not run in Home Assistant's event loop.** `_await_optimize` sends it to a separate worker process (`_await_process`, `_run_in_process`). Only where that process cannot carry the job does it run on an executor thread, at most three cycles in a row (`WORKER_FALLBACK_CAP`), and **that thread has no time limit**.
- **The last plan stays published and keeps steering.** The cycle writes its own command only after the solve (`_actuate_plan`), but the step tick runs every minute beside it and writes each new step of the plan in force (`pump_arbiter.supply_tick`), unless that plan is stale or the mode is not a plan's. The guards that listen on their own (early cut-off, peak guard, the arbiter's ticks) go on. A solve that crosses a quarter is cut again at the step in force (`pump_arbiter.recut_late`).
- **Solves do not pile up.** One runs at a time; whatever is asked meanwhile becomes one re-run (`solve_gate.begin_solve`, `end_solve`), which takes that time once more. Home Assistant counts the next interval from the end of the cycle, so a long solve stretches the interval by its own length.
- **Past 1800 s** (`PROCESS_REPLY_TIMEOUT_S`) the worker is killed, the job is not run again on a thread, the last plan is applied and the log says so. The third failure in a row raises the repair notice `solve_failures`.
- **A machine five to ten times slower than the r6 one**, at 37 s for house 3: about 3 to 6 minutes, a projection. That is well inside the default interval of 30 minutes and inside the shortest one a user can set, 10 minutes, by less than a factor of two at the slow end. The factor is an assumption; no solve of this head was timed on a Raspberry Pi. A comment in `coordinator.py` names 426 s as the longest seen on one Pi 4 before this change.

**A finding that stands: house 16 ships a worse plan than one it could have.** 250 L, 5 C outside, 12 hours. On the r6 machine this head ships an objective of 187.6; the plan of 00adb22ce8, judged by this head's own requirement and objective, reads 138.7 and misses no hot water. The loss is comfort: the room peaks at 21.65 C instead of 21.58. The bill is no higher, 19.35 against 19.45 SEK. The cause is in both trees: the room heat is chosen beside a first hot-water plan that the exchange then replaces, and 0.14 kWh of room heat moved by an hour decides between the two. Given the same 28 room-heat plans, this head ships the better plan all 28 times. House 24 moves the same way with a price's ninth digit: 188 to 307 here, 278 to 292 at 00adb22ce8, its bill lower here each time. The repair is carried below.

**The "late" column misleads.** It counts all room heat after the last hot-water charge. Houses 17 and 27 read 38.6 and 61.4 there because their last charge falls in the day's first two hours; in the last three hours they buy less than 00adb22ce8 does (6.2 against 8.8 kWh, 7.6 against 12.5).

### The solver's starts

A comfort bound's price has a corner at the bound, and a cheap plan rides the floor for hours. L-BFGS-B stopped on that corner, at another place from each start. So the start set was not what was missing.

- Every start of a two-floor space-only solve is first refined with the corners rounded over 0.1 K (`batchmath.rounded_hinge`). The two lowest then descend on the true objective, which alone judges what ships. This replaces the half-price continuation of the first start (R9-F2.1).
- 18 two-floor houses it was not tuned on (200, 500, 1000 L; three price days; two tank starts): 15 cheaper than with the half price, 0.090 SEK on average, the worst 0.017 dearer. Against no continuation all 18 are cheaper, by 0.48 on average.
- Two starts lose nothing: on all 18 the plan costs what it costs when every start descends, to 0.001. CPU per solve 12.1 s, against 16.1 with every start and 11.3 with no continuation. With every start three rows of `tests/stress.py` passed their cost budget; now none does.
- The 750 L house from 25, 35, 45, 55 and 58 C on four kernels: cheaper than without the continuation in 20 of 20, by 0.18 to 1.88. The kernels agree within 0.014 SEK. #3881's low-tank loss is gone, so the fixture of R9-F2.1 is back at 25 C.

Measured and rejected: one more energy fraction (0.10 to 0.70 of the reference: each wins on 2 or 3 of 18 houses, so the 0.15 that suits this day would be fitted to it); a first descent on hourly blocks (1 of 14); widths 0.2 K (cheaper by 0.071) and 0.5 then 0.1 K (0.095, at 41 % more time).

### Hot water from a combi store

A plan without a miss exists in every cell of the carry, with the 55 C outlet limit too: the hot-water leg alone ends at 51.2 C, and space heat beside it holds the store at 55 C. All 20 cells (ceilings 21.1 to 23 C, both price pairs, limit entered or not) now ship with `dhw_breach_cost` 0 on all four kernels, 80 of 80. Three causes:

- the exchange between the space and the hot-water plan stopped at four rounds while the plan still moved; it gets twelve
- it then shipped its last round; it now takes the round that misses least on the joint walk, the entry plan among them
- the space solve does not see the requirement, though it fills the same store. Where the shipped plan misses the hot water, an arm from that plan prices the shortfall and competes. Where a miss is still left, a second arm solves the space side again beside the exchanged hot water: the planner behind the exchange misreads the shared store (its own walk ends a step at 60.0 C where the joint walk reads 53.6)

**The store heated on for nothing (the last review's block).** Four cells (0.5/1.5, limit 55 C, ceilings 21.2, 21.3, 21.5 and 23 C) ran the pump for 9.4 kWh after the last hot water and spent 42.7 SEK. They now stop there and spend 28.6, hot water served.

- The serving arm raised the whole day against the missed hot water and nothing took the late heat back. A cap round's descent now runs once more from its own plan, off after the last hot-water charge, and the lower ships (`dhw_charges.descend_quietened`).
- **The last block, 21.3 C on the reviewer's Mac (146.37, 42.73 SEK): the second descent was not stuck, its result was misread.** It ended on a plan that scores 124.78, but its line search failed there, and L-BFGS-B then returns one point and the value of another, 183.3. `descend_quietened` compared by that value and kept the first descent's plan, 146.9. `_multi_start_minimize` scores every end itself; its result now carries that score. The cell reads 122.93 and 28.57 SEK on that Mac. No start moves, and nothing else in the solver reads the field, so no solve without a serving arm's cap round can change. Tried and not taken: the start times 0.9, which repairs the cell because that descent's line search happens to report a value nearer its own point; and a descent with the comfort corner rounded first, which ends on the same 124.78, since no step of the start lies on the ceiling.
- A serving plan with late heat for which no ceiling is lowered gets one such round, and the better of the two ships. That is the first solve's half: a 1000 L store went from 30.2 to 27.9 SEK. The second descent inside the first solve itself was measured and not taken: it left a 750 L house 0.106 K short in one step, and one cell 8.3 higher.
- **Why it showed on some machines only.** `np.argsort` is not stable, and on a day of two prices nearly every step ties, so the price-ranked start of a cap round followed the processor's sort. `OPENBLAS_CORETYPE` does not reach it, which is why the four kernels of the last round all read these cells as good. With `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512_ICL AVX512_SPR X86_V3"` this box repeats the reviewer's cells, the plan hash at 23 C included. A serving round no longer uses that start. With the second descent in place it is not needed: without it the ten limited cells sum to 1639.1 against 1640.6 in the late order and 1636.7 against 1635.6 in the early one, where three cells read 0.4 to 2.6 higher and three 0.5 to 2.6 lower. `_price_ranked_start` still orders the ordinary arms' starts.
- A round reuses the ordinary solve's first hot-water build, which reads no space ceiling (`dhw_charges.first_build`, keyed by what else can differ). The plans are the same with and without it.

The reviewer's `cells.py`, all 20 cells, in the sort order that shows the fault. Seconds are the median of three paired runs, 00adb22ce8 and this head side by side:

| cell | s, before | s, here | ratio | objective (cost, SEK) at d41af7ab64 | here | priced miss, before then here |
|---|---|---|---|---|---|---|
| limit 55 C, 0.5/1.5, 21.1 C | 3.4 | 4.9 | 1.44 | 284.90 (28.06) | 284.90 (28.06) | 13265, 0 |
| limit 55 C, 0.5/1.5, 21.2 C | 2.5 | 3.4 | 1.36 | 216.72 (42.68) | 190.98 (28.57) | 21996, 0 |
| limit 55 C, 0.5/1.5, 21.3 C | 2.2 | 4.1 | 1.86 | 146.39 (42.75) | 123.16 (28.65) | 19709, 0 |
| limit 55 C, 0.5/1.5, 21.5 C | 2.7 | 4.2 | 1.56 | 70.02 (42.74) | 51.80 (28.63) | 21257, 0 |
| limit 55 C, 0.5/1.5, 23.0 C | 2.7 | 3.9 | 1.44 | 51.51 (42.74) | 39.42 (28.64) | 19709, 0 |
| limit 55 C, 0.1/6.0, 21.1 C | 2.6 | 4.6 | 1.77 | 341.10 (84.81) | 335.29 (82.60) | 66236, 0 |
| limit 55 C, 0.1/6.0, 21.2 C | 1.6 | 3.5 | 2.19 | 242.25 (83.27) | 242.25 (83.27) | 58098, 0 |
| limit 55 C, 0.1/6.0, 21.3 C | 2.2 | 4.4 | 2.00 | 174.82 (83.30) | 174.82 (83.30) | 58098, 0 |
| limit 55 C, 0.1/6.0, 21.5 C | 2.1 | 4.0 | 1.90 | 104.18 (83.37) | 104.18 (83.37) | 58098, 0 |
| limit 55 C, 0.1/6.0, 23.0 C | 2.3 | 4.2 | 1.83 | 92.25 (83.22) | 92.25 (83.22) | 58098, 0 |
| no limit, 0.5/1.5, 21.1 C | 2.4 | 2.0 | 0.83 | 286.12 (29.64) | 286.12 (29.64) | 5508, 0 |
| no limit, 0.5/1.5, 21.2 C | 1.7 | 2.4 | 1.41 | 178.19 (27.91) | 178.19 (27.91) | 478, 0 |
| no limit, 0.5/1.5, 21.3 C | 1.6 | 2.1 | 1.31 | 107.11 (27.92) | 107.11 (27.92) | 440, 0 |
| no limit, 0.5/1.5, 21.5 C | 1.8 | 2.1 | 1.17 | 48.92 (27.92) | 48.92 (27.92) | 139, 0 |
| no limit, 0.5/1.5, 23.0 C | 1.5 | 2.4 | 1.60 | 40.12 (27.92) | 40.12 (27.92) | 3457, 0 |
| no limit, 0.1/6.0, 21.1 C | 1.4 | 1.8 | 1.29 | 243.09 (88.80) | 243.09 (88.80) | 0, 0 |
| no limit, 0.1/6.0, 21.2 C | 0.9 | 1.4 | 1.56 | 244.68 (86.44) | 244.68 (86.44) | 780, 0 |
| no limit, 0.1/6.0, 21.3 C | 1.2 | 1.7 | 1.42 | 178.04 (86.69) | 178.04 (86.69) | 0, 0 |
| no limit, 0.1/6.0, 21.5 C | 1.3 | 1.7 | 1.31 | 107.55 (86.69) | 107.55 (86.69) | 0, 0 |
| no limit, 0.1/6.0, 23.0 C | 1.3 | 1.7 | 1.31 | 96.04 (86.69) | 96.04 (86.69) | 0, 0 |

- **One cell stands above twice 00adb22ce8's time**: 21.2 C at 0.1/6.0, 2.19 times, 3.5 s. The bar is the larger of twice and 5 s on the Mac, which is 4.2 s here (that cell's 1.6 s against 1.9 there), so all 20 are inside it. Single readings scatter by 30 % on this box.
- In the other sort order (this box's own) no cell with the limit misses hot water, and all four spend 28.6 SEK.
- 31 houses it was not chosen on, in the late sort order (250 to 1000 L, heat loss 0.18 to 0.22, -3 to 9 C, five price days, 12 and 24 h), against d41af7ab64: none scores higher, none misses hot water. 16 of them sum to 1855.7 against 1949.2 in the objective and 456 against 525 SEK. The 750 L house at 5 C takes 35 to 37 s against 56 to 69.
- Read at d41af7ab64 and not retaken: in closed loop, 300 L with the 55 C limit, four cycles of three hours, 0.04 kWh of hot water missed against 0.64 before the repair, and 21.89 SEK against 35.77.

Forms measured for the round's start, on the ten cells and 16 houses: the price-ranked start cut after the last charge (the reviewer's proof; leaves 4.3 kWh late in the 0.18 houses), the shipped plan cut before its descent (209 against 207 at 1000 L), the cut at the last hot-water need in place of the last charge (never better), and the shipped plan as the only start (42.7 SEK again).

**A false tank peak is not settled.** The review's 500 L store with 200 L of potable water at -15 C, two cycles: the plans promise 60.4 and 59.0 C, here and at 7877bed351 alike, and the tank reaches 52.0, its start. Before the repair they promise 52.0 and 39.7. The planner's walk reads above the joint one, as under Forward-carry.

**A disinfection while away** (combi store, floors at 20 C, overdue, 24 h at 0 C, 100 L of potable water). Peak of the store and hot water still missed, 00adb22ce8 then this head:

| store, pump | limit | before | here |
|---|---|---|---|
| 300 L, 3 kW, from 30 C | none | 40.6 C | 59.9 C |
| 300 L, 3 kW, from 40 C | none | 40.3 C | 59.9 C |
| 300 L, 5 kW, from 30 C | none | 57.2 C | 57.9 C |
| 300 L, 3 kW, from 30 C | 55 C | 37.7 C | 36.1 C |
| 300 L, 3 kW, from 40 C | 55 C | 40.6 C | 40.0 C |

The cause of the low peak has two parts. The space solve did not see the disinfection's requirement and drew the store down, which the serving arm repairs. With the limit entered the target of 60 C is above what the pump can deliver, and no plan reaches it. The review's house that read 48.7 C is not described on any ref and none of these 16 set-ups reads it, so its own before and after are not given.

### Three readings of `tests/stress.py`

**"shoulder: cheaper than holding the setpoint" is red here, and the comparison is what is wrong.** The check is unchanged. It is not the tank credit: this house has one floor and no tank in play, and 00adb22ce8 ships the same plan. The check sets a plan's spending against the hold's and does not count the heat each leaves behind:

| | spent, SEK | end of slab | end of room | the solver's objective |
|---|---|---|---|---|
| main 4230235afb | 3.72 | 22.56 C | 21.00 C | 5.7309 |
| 00adb22ce8 | 4.76 | 23.46 C | 21.00 C | 5.7072 |
| here | 4.76 | 23.46 C | 21.00 C | 5.7072 |
| the hold, on all three | 3.96 | 22.02 C | 21.04 C | 6.7028 |

The three trees score main's plan and the hold to the same figures, so the objective did not move here. The new plan spends 1.04 more, keeps 0.9 K more in the slab and scores 0.024 lower than main's and 0.996 lower than the hold. The published saving, which settles the end, is 6.22 SEK against 6.24.

**No scenario costs three times main's solve on this box.** `winter/tariff+cycle` takes 6.0 s against 5.0 and `winter_extreme/2z/space` 2.5 against 4.0, the least of three runs each. All 54 together take 116 s against 112, the dearest ratio 1.6.

**The plans that move against main.** 28 of the 54 differ by more than 0.0001 kW; the sweep's own rule counts 41. The changes that move them: the comfort ceiling is priced like the floor (#4450, in #4871), so a plan no longer banks heat above it for a small price; a one-floor solve with hot water gets one more start (#4570, in #4871), seen as 12 descents for 10; and this group's rounded corners in two-floor solves without hot water, 10 for 15. This round's change moves none: no scenario has a combi store.

### Five finding ids of #4871

None of the five is built in this branch. #4871's body leaves them by name, and a search of its commits, its tree and the round-12 roster agrees.

- D0-s1-02 and D0-s1-03: left. No claim, harness or reading was found on any ref.
- D0-s3-02: left in round 12. Round 11's finding of that id, the all-off start, is built and on main (`_lowest_arm`); this round's cap rounds skip that arm only where the serving arm made the plan.
- D2-s3-06: left in round 12. Round 11's finding of that id, on `peak_cost`, was merged into D7-s3-07.
- D7-s2-06: left. It waits for the barrier of #4839.

### One solve a round, on houses without a combi store

19 houses whose buffer reaches a lowered cap or not (one and two floors, hot water off and on, 35 to 300 L, two price pairs): the plan and the objective are the same bit for bit at 7877bed351 (18 of them read there), d41af7ab64 and here. The single solve costs 98 objective walks for 155 in the 300 L house, 128 for 208 and 130 for 212 in the two with hot water. d41af7ab64 and this head take the same walks and descents in all 19. Two floors with four rounds and hot water were cut off by the run's time cap and are not read.

### Two floors at a flat price

The published saving goes from -2.1699 to -0.5971 at 0 C. The plan's own script read -0.2352 with the reference opened at the plant's steady state for an upper floor at 21 C. The plant can hold that state but the thermostat does not ask for it: its own steps leave it by 0.35 K in 8 h. This head opens where those steps stay.

The rest has a cause: the settlement's caps. With every stored kWh settled at both ends, the saving is 0.0454, and the envelope loss the plan avoided is 0.0454. The caps take the other 0.6425:

- the plan's end heat above the target and the slab cap is not credited (1.1979 against 0.5554);
- the start's is debited in full, by `_start_gap_cost`'s rule for a warmer start (#2492).

A cap at what a two-floor plant holds would close it, and would also move plans through `_terminal_cost`. This group's null control forbids that, so it is not built. The strict expected failure stays on the published figure, beside a bounded check (-0.65 to 0.05) and a check of the uncapped identity.

### A price spread still charges the tank

One floor, manual valve, 12 h, peak tank temperature, 00adb22ce8 then this head:

| day | 100 L | 500 L |
|---|---|---|
| cheap window before a dear one | 70.00, 70.00 C | 59.24, 59.24 C |
| sine day | 35.33, 35.25 C | 52.31, 40.65 C |
| flat price | 56.34, 35.00 C (its start) | 46.52, 35.00 C (its start) |

### Setups

00adb22ce8 with this group's first commit merged, against this head, so the starts and the combi store alone:

| setup | plan |
|---|---|
| one floor, no valve or manual valve, hot water off or on | byte-identical, 4 of 4 |
| two floors, hot water on, no valve or manual valve | byte-identical, 2 of 2 |
| two floors, hot water off, no valve or manual valve | cheaper by 0.26 and 0.60 |
| separate hot-water tank, outlet limit entered or not | byte-identical, 8 of 8 |
| combi store that missed no hot water | byte-identical |
| combi store that missed it | moves; served |

The tank price's own table (67 cells, 12 h) was read at eacf481480 against a1a4c839 and is not retaken: no valve or a 35 L tank keeps its plan; a valve with 100 or 500 L moves in most cells.

A two-floor solve with hot water has no continuation, before or after. A held-start what-if (`SolveInputs.held_start`, #2257) starts from the held state, so its two-floor plan moves.

### Checks that changed

- #234's check on the cap re-solve pinned a seeded and an unseeded solve and kept the better. It now pins one seeded solve a round, the ruled repair: the seeds join the ordinary starts, and no golden and no random house without a combi store moved.
- R9-F2.1 and #3881: the rounded corner in place of the half price; every start is moved, not the first alone.
- The exchange's cap is pinned at twelve, was four. The all-off null of D0-s3-02 holds the cap at four, where the arm it needs is still cheap. #4183's ranking check leaves the new arm out, which would serve its house; a check beside it says so.
- The outlet check's combi cell takes a heat loss of 0.3, was 0.2: its uncapped null no longer passed 55 C.
- The combi flux's derate probe reads the level 1 kW down, was up: at full load a higher level reads the same.
- From the first commit: the held state of two floors, the span's COP in the settlement checks, and #4586's write-entity day.

Alternatives considered: the COP of the end temperature over-credits at 7 C outdoors (ADR-R12-052). A reference with both floors kept level needs two controls the plant does not have. Pricing the miss in every combi space solve shipped dearer plans where nothing was missed (286 against 187 in one cell).

## Head

39aa1f390602e6e5540bc6e2ac4917821837a937, on batch D's 72bbd506fb82a6de13ddf0c3c8f19e3e35a40bc1, which holds this group's 7bb1af11c7bee4de57977c09d6748de45ac2b7f6, 2026-12-24T22:41:00Z. To read the last part alone: `git diff 72bbd506 39aa1f390602`.

The last commit changes one line of `_multi_start_minimize` and adds one check. "This round" below is the round before it, at 3bc41d8795, unless a line says otherwise. The first commits' own figures are as reviewed at 7877bed351.

Prepr, scoped (the code and closure steps skipped by ruling).

## Mutation proof

The last two commits: at 72bbd506 the slow house of the new check takes 106 hot-water builds and 647 000 tank steps and misses 387 of hot water; here 67 and 167 000 on the same Mac, and none. Eleven checks of one section hold the parts apart: each input of the build's key changed in turn, each input of the search's key, the best round shipped first, middle and by the miss, and the limit just under and at 3.8.


- PROOF custom_components/heatpump_optimizer/optimizer.py:3683 LINE_REVERT: killed by tests/physics_metamorphic.py, which the diff changed; green on the head and on an inert edit
- PROOF custom_components/heatpump_optimizer/optimizer.py:6473 LINE_REVERT: killed by tests/physics_metamorphic.py, which the diff changed; green on the head and on an inert edit
- the starts, by the tree before the repair: with the corner left sharp the storage check reads 0.544 to 0.959 and is red on four kernels
- the drawn mutants of this repair's lines, `tools/audit/seat/mutant_run.py`, first against the group's quick checks, then what lived against its solved cells: drawn once on this repair before the two kept starts went in, with the quick checks extended for those since. The quick checks left 24 alive and the cells killed 6 of them; 3 do not parse and prove nothing; 15 lived. The cap at 13 is pinned by `tests/features.py`; the early return of `_at_exo` acts off a combi store only, which these cells do not solve. Five save time or carry a memo and move no plan. The arm's start and the second arm's solve move a plan only in some cells: without that solve two kernels miss 0.28 K in one cell and the 504 L house 1.9 K, but no single cell is asserted, by the orchestrator's note. The last four are a default no caller uses, a clamp on realized levels, a neighbouring series and the co-optimiser's ranking, for `mutation-autofix`
- the first commit's mutants, by hand and drawn, are as reviewed at eacf481480 and were not run again

- the last commit, failing test first: at 3bc41d8795 two checks of `tests/features_plan.py` are red on macOS arm64, the four cells (9.40 kWh late, 146.37, 42.73 SEK at 21.3 C) and the new one, "the lower plan ships whatever value a failed line search leaves beside it", which needs no particular machine; both are green on this head. Its one changed line taken back is that red
- this round, by hand, 20 edits of its added lines (guards off, bounds and constants moved, starts dropped, the better plan not kept): all 20 are killed by the combi section of `tests/features_plan.py`. The four cells' check fails on d41af7ab64 in the late sort order: 9.4 kWh late and 216.72, 146.39, 70.02 and 51.51
- the cap round of the round before, by hand, 16 edits of its added lines (guards off, returns deleted, bounds and constants moved, the carried plan dropped): all 16 are killed by the combi section of `tests/features_plan.py`, which is green on the head. Two lived at first and got a check. The new checks fail on 7877bed351

## Null control

Before the repair the storage check reads 0.959, 0.833, 0.794 and 0.544 on the merged base, and nine of the ten combi cells without a limit miss hot water. Held fixed: the setups named byte-identical above; at width 0 the hinge is the old one bit for bit. Of 57 goldens, none moves unclaimed against 00adb22ce8 or main; every one-floor and coordinator fixture is byte-identical. The over-credit check's worst cell reads +1.9041 on a1a4c839 and below zero in every one of its 18 fixed charges here.

## Figures

- the last two commits, suites: pending-ci: job-solver-tank-credit-r8-suites, at this head
- the last two commits: `python3 tests/structure.py` reads class_excess_loc 15460, methods_over_150 11, module_excess_loc 20074 and no complexity above batch D's; 72bbd506 alone reads 15462, 11 and 20077, and batch D records those. The archscore rows tests/ci_ratchet.py reads: 24 of 25 within budget; `coordinator_private_reach`, 6 of 2, is the same at 72bbd506
- after 4566a0cc51 only tests change. "combi flux exchange null control" in `tests/features.py` solves its day without the serving arm, with the exchange's rounds and without: the store falls 28.1 K short without them and not at all with them (0.79 K above), the same on 72bbd506 and here. Its old bar of 1 K was met by a repair round that made the plan worse (4.7 K short; 0.54 K before that round), and the best round ships now. With the exchange on, the shipped plan of that day is the same on both trees (objective 96.667). A stand-in in `tests/features_model.py` carries the kept builds
- the last two commits: `tests/guard_pins.py`, 656 checks, all pass on this Mac

- the storage check and the rest of the backtest: `python3 tests/backtest.py`, 25 of 25; the four kernels with `OPENBLAS_CORETYPE` set
- the continuation's gain and #3881: `python3 tests/features.py`, `python3 tests/optimality.py` (116 of 116)
- the combi cells, the served house, the exchange's rule, the rounded corner: `python3 tests/features_plan.py`
- the tank price, the residual's identity and the held state: `python3 tests/physics_metamorphic.py`, 38 of 38 on four kernels
- the claimed goldens: `python3 tests/env_drift.py --all 00adb22ce8`
- structure, two more rows lower (`class_excess_loc` 16096 to 16068, `module_excess_loc` 21288 to 21287) and none raised: `python3 tests/structure.py`
- the solve-cost budgets: `python3 tests/stress.py`, red as named under Red checks
- this round's golden comparison, no fixture moved: `python3 tests/env_drift.py --all 7877bed351`
- this round's other scoped suites, green one by one: `features.py` (one of 6488 checks was red, #234's as above, and is green alone since), `features_plan.py`, `features_model.py`, `features_inputs.py`, `features_surface.py`, `optimality.py`, `backtest.py`, `entities.py`, `finite_boundary.py`, `guard_pins.py`, `manual_plan.py`, `edge.py`, `validate.py`
- this round's cells and times: the reviewer's cells harness (blob 03c3d05bb238, on the probe ref of the d41af7ab64 review), unchanged, with and without `NPY_DISABLE_CPU_FEATURES`
- this round's golden comparison, no fixture moved: `python3 tests/env_drift.py --all d41af7ab64`
- the 54 scenarios of `tests/stress.py`'s sweep against d41af7ab64: plan, objective and descents the same bit for bit in all 54, 133 s against 135
- structure this round, `class_excess_loc` 16068 to 16066 and none raised: `python3 tests/structure.py`
- the last commit, the reviewer's 20 cells on macOS arm64: 19 of 20 read the figures the review gives for 3bc41d8795; cap55 0.5/1.5 21.3: 146.37 to 122.93, 42.73 to 28.57 SEK; no cell misses hot water
- the last commit, 20 cells and 31 houses in the late sort order in the cloud: pending-ci: job-solver-tank-credit-r5-houses
- the house grids, the kernel table, the solve times and the setups: one-off drivers, kept out of the tree by the instrument freeze
- Architecture score: dS +0.0000: `python3 tools/audit/archscore/score.py --diff 00adb22ce8 HEAD`

## Unpinned sites

- `custom_components/heatpump_optimizer/batchmath.py:73 CMP_BOUND`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:73 GUARD_OFF`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:74 CLAMP_DROP`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:75 CLAMP_DROP`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:76 CLAMP_DROP`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/batchmath.py:76 RETURN_DEL`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:277 GUARD_OFF`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:279 RETURN_DEL`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:289 CMP_BOUND`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:290 GUARD_OFF`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:292 CMP_BOUND`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:293 RETURN_DEL`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:300 CLAMP_DROP`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_charges.py:300 RETURN_DEL`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:39 CLAMP_DROP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:45 CLAMP_DROP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:47 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:49 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:60 CLAMP_DROP*2`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:61 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_price.py:71 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/ledger.py:87 CONST`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:290 GUARD_OFF`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:292 RETURN_DEL`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:300 CLAMP_DROP`: this round's checks in the combi section of `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:375 GUARD_OFF`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:378 RETURN_DEL`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:384 GUARD_OFF`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:386 CLAMP_DROP`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:387 RETURN_DEL`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1092 BOOLOP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1130 GUARD_OFF`: a line of the stack below (#4871, #4908), disposed in its own body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1144 BOOLOP`: a line of the stack below (#4871, #4908), disposed in its own body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1144 CMP_BOUND`: a line of the stack below (#4871, #4908), disposed in its own body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1144 GUARD_OFF`: a line of the stack below (#4871, #4908), disposed in its own body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1147 RETURN_DEL`: a line of the stack below (#4871, #4908), disposed in its own body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1153 GUARD_OFF`: a line of the stack below (#4871, #4908), disposed in its own body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1155 CLAMP_DROP`: a line of the stack below (#4871, #4908), disposed in its own body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1156 GUARD_OFF`: a line of the stack below (#4871, #4908), disposed in its own body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1160 RETURN_DEL`: a line of the stack below (#4871, #4908), disposed in its own body; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1172 BOOLOP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1172 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1432 CONST`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1434 CONST`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1821 RETURN_DEL`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:1960 CONST`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2011 RETURN_DEL`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2020 CLAMP_DROP`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2021 GUARD_OFF`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2023 GUARD_OFF`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2039 BOOLOP`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2039 CMP_BOUND`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2039 RETURN_DEL`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2077 GUARD_OFF`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2081 CMP_BOUND`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2081 RETURN_DEL`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2115 BOOLOP`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2115 CMP_BOUND`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2115 GUARD_OFF`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2119 RETURN_DEL`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2126 GUARD_OFF`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2130 GUARD_OFF`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2132 RETURN_DEL`: the cap round's checks in `tests/features_plan.py`, which kill it by hand (Mutation proof); pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:2143 RETURN_DEL`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3676 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3712 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3720 CLAMP_DROP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3721 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:3862 RETURN_DEL`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5234 RETURN_DEL`: the solver's fallback, unchanged but for its layout; `tests/features.py`'s failed-solve checks read it; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:5944 GUARD_OFF`: the starts and combi checks of `tests/features_plan.py` and `tests/features.py`; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6280 BOOLOP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6280 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6282 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6284 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/optimizer.py:6416 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:491 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:493 CLAMP_DROP*2`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:495 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:512 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:516 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:518 GUARD_OFF`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:519 CLAMP_DROP`: the span-price and held-state checks; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/valve_store.py:525 RETURN_DEL`: the span-price and held-state checks; pinned by `mutation-autofix`

## Red checks

- `tests/stress.py` at this head: the six reds below, with `winter/pv` (157 times the reference against a budget of 138.5, read while `tests/features.py` shared the box) in place of `light_new/winter`. Every scenario's plan and work is the one d41af7ab64 ships, so none is this round's. Cheaper detector: none; the sweep is the detector.
- `tests/features.py` on this round's first commit: its stub horizons lacked `serve_from`, which `_solve_space` now reads. The four stubs carry it and all 6488 checks pass. Cheaper detector: none; the script is the detector.
- `tests/typing_ruler.py` on the same commit: one untyped call, removed. Cheaper detector: the script itself, a few seconds, run here before the handoff.
- `tests/entities.py`: one of 3295 is red here and the same one at d41af7ab64, the null control on the frozen-script manifest's budget entry. This diff does not touch the manifest. Cheaper detector: none; the script is the detector.
- `tests` / `tests/backtest.py` at eacf481480: repaired here, as above. Cheaper detector: none; the backtest is the detector.
- `mutation` / `tests / mutation`: the added lines carry no pin yet; each is listed under Unpinned sites. Cheaper detector: the ledger prediction in `tools/pr/prepr.sh`, which names them before the handoff.
- `tests / briefs` at 9b6c9be995 and `governance / wave-script` at da424242e6: #4871's own earlier heads in this ancestry. On this head `node tools/policy/brief_lint.mjs` and `node tools/policy/check-wave-script.mjs` both pass; those two commands are the cheaper detectors.
- `arch-score / arch-score`: red on an earlier head in this ancestry. This diff scores dS +0.0000 against 00adb22ce8. Cheaper detector: `python3 tools/audit/archscore/score.py --diff`, run here.
- `tests/stress.py`: six reds on this box, none from this round, whose change moves no scenario's plan. (1) The shoulder comparison, as above. (2) `light_new/winter` reads 59.9 times the reference against a budget of 55. It takes 1.65 s here, 1.67 at 7877bed351, 1.65 at 00adb22ce8 and 1.50 on main, so main itself would read about 54 on this machine. (3 to 6) The four coverage floors: 13 of 54 scenarios are judged, because 41 are re-planned against main. Cheaper detector: none; the sweep is the detector.
- `tests/golden.py` read against main: it refuses `tests/golden/card_claimed_drift.txt`, which the stack below changed and this group does not touch. Against 00adb22ce8, this branch's base, and against 7877bed351 the golden comparison is clean. Cheaper detector: `python3 tests/env_drift.py --claims-only origin/main`.

## Forward-carry

- **To R12-SEAM-solver-objective: descend the room heat once more after the hot water has settled, and keep the better plan by objective plus miss.** Acceptance: the 28 given room-heat plans end close together; houses 16 and 24 stop jumping over the price changes; none of the 51 rows is worse; seconds per house named. Scripts: `combi_room_heat_first/room_heat_given.py` on `probe/r12-combi-room-heat-first` (8ab56ac4) for the 28 plans, `tank_credit_cross/run.sh` on `probe/r12-solver-tank-credit-cross` (35137eb9) for one tree's plan judged by another, with its result at `ciproxy/job-solver-tank-credit-cross` (58e1ea75).

- The settlement's caps cut a two-floor house's end heat; the strict expected failure in `tests/physics_metamorphic.py` turns red when that is closed. Carry: R12-NZONE-SOLVER
- The hot-water planner's walk of a combi store under the exchanged flux reads up to 6 K above the joint walk, as above. Carry: R12-SEAM-solver-dhw-legs

- `_price_ranked_start` orders equal prices by the processor's sort, so ordinary plans can differ between machines on a day with ties. A stable sort moves plans in every house, so it is not in this group. Control: the same solve with `NPY_DISABLE_CPU_FEATURES` as above. Carry: R12-CLASS-CLOSE-PRODUCT
- `_descend` and `_DescentMemo` stay here: #4590's check forbids repeated descents, and without batch C's `run_once` nothing else holds them. The join keeps `run_once` and drops both. Carry: R12-SEAM-solver-tank-credit

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
