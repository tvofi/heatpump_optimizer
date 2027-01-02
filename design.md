# R13-SEAM-OBJECTIVE: one descent stage, one price for stored heat, one reference house

**State: not ready for a fixer.** Commits 1 and 4 stand on what is measured below, 6 with one change of shape. Commit 2 makes one kind of day dearer, 5 is not yet alike for every tank. Peak smoothing and the end-of-plan credit are refused on their readings. Still to do: the shape drawn again on R13-SEAM-SOLVE-RECORD's head (F1, F4 below).

Measured on 7d8f81fc2e (`handoff-wip/r13-comfort-money-wip`) against a prototype with one switch per change (`design/r13-seam-objective-wip`, `DOB=...`). Decisions ADR-R13-005 and -007. Findings and carries: `carries.txt`. Rows: `loops.txt`.

**Owner of each fact.** `optimizer.py`: where a descent starts, what it is smoothed by, which ends it keeps (`_descend`); and the reference house (`_compute_baseline_power`), under the pump's own limit, hot water included. `heat_price.py`: what heat left in a store is worth.

## Shape

1. **Starts inside the pins.** Every start is clipped to its bounds before it is ranked; `_refill_price` is never under zero.
2. **One smoothed stage** (`_smoothed`) replaces `_with_continuation`, for the room path and the hot-water path alike, in a house of several zones. The exact objective judges the ends, and the best start goes on beside the two moved ones. What it smooths is a value: corner width for two floors, floor price for zone groups. `_with_group_continuation` then goes too; the prototype still has it, so the three-group houses are owed a reading.
3. *(refused: peak smoothing)*
4. **Four on/off plans refined, not two** (`_RESOLVED_CANDIDATES`), under the same work meter.
5. **One price of stored heat.** `_deferred_energy_cost` counts a buffer tank's heat at the share that survives (`_buffer_survival`), as the objective does, from one list of stores in `heat_price.py` read by `_terminal_cost`, `_deferred_energy_cost` and `_stored_thermal_energy`. A tank that is modelled but is no store (under 100 l, or no valve) is in neither: the settlement drops it, so no plan moves and the booked saving of those houses does.
6. **One reference house.** Its start is settled by walking it from the held and from the measured start and pricing the difference; `_start_gap_cost`'s three caps and `EndGap` are deleted. Its room heat gets what the pump has left beside hot water: one function in `dhw_planner.py` for the reference tank's flat power, read by its economics, `_compute_baseline_power`, `_pump_unreachable` and `_thermostat_held_state`.

No stored data, option or text changes: after an update from v12.0.0 or a restart the first solve makes the new plan. Commits 1, 2 and 4 move plans; 5 and 6 only the published saving.

## Does the gain hold in practice?

**The plan's own score** (one day, one solve, 32 kinds of house, lower is better):

| change | cells | better / worse | score | CPU, all / worst |
|---|---|---|---|---|
| 2, second descent, two zones with hot water | 20 | 17 / 1 (+0.013) | -7.0 | +5 % / x1.40 |
| 3, peak smoothing, tariff day | 32 | 29 / 2 (at most +0.003) | -105.1 | +7 % / x2.39 |
| 4, four refined, a start costs | 32 | 14 / 0 | -13.0 | +1 % / x1.26 |

**Money paid** over one day replanned every 4 h (electricity and the day's peak; the month's peak carried between plans). "Settled" takes off the heat left at the end. Cold below the floor and missed hot water: 0 in every row, before and after.

| house | day | paid before | peak smoothing and the rest: paid, settled | without peak smoothing: paid, settled |
|---|---|---|---|---|
| 1 zone, no tank | tariff | 99.1 | **+8.59, +4.48** | 0, 0 |
| 1 zone, no tank, hot water | tariff | 120.7 | **+5.40, +3.52** | 0, 0 |
| 1 zone, 500 l, valve | tariff | 100.4 | +0.13, +0.61 | 0, 0 |
| 2 zones, no tank | tariff | 167.5 | +0.86, -1.01 | 0, 0 |
| 2 zones, no tank, hot water | tariff | 185.0 | -0.16, -0.81 | +0.99, +0.34 |
| 2 zones, 500 l, valve | tariff | 132.1 | -4.62, -3.23 | not run |
| 2 zones, 500 l, valve, hot water | tariff | 152.3 | +0.80, +0.90 | not run |
| 2 zones, 500 l, valve, hot water | cold | 77.3 | -1.91, -1.35 | the same plan |
| 2 zones, no tank, hot water | cold | 97.7 | -1.38, -0.55 | the same plan |
| 2 zones, no tank | cold | 80.7 | 0, 0 | the same plan |
| 1 zone, no tank, hot water | cold | 58.0 | 0, 0 | the same plan |

- **Peak smoothing: no.** It wins 105 on its own score and loses 11.0 in money over seven houses (4.5 settled, 4 of 7 worse). On the one-zone hot-water house it takes 0.19 kW off the peak (4.75 saved) and buys 9.9 more of electricity, with the room as warm. #5088 is a true finding about the score, and a dearer day at home: not built.
- **Second descent: small.** Cold day 2 better, 2 unchanged; tariff day 1 of 5 slightly worse. Too few days to carry it alone.
- **Four refined:** no start was priced in the replanned days, so its gain is the score's only.

## The finders' harnesses, both ends

| finding | before | after |
|---|---|---|
| #5234 reference past the pump, `saturated.py` | equal energy saves -27.91 % on average; hot water passes the pump by 7.41 kWh | 0.00 %; 0.00 kWh. With a large pump the saving moves too: 5.31..36.63 % to 2.86..38.36 % |
| #5329 two refined, `f2_resolved_candidates_cap.py` | gap 0.52 mean, 1.96 max | 0, 0 |
| #5086 hot-water path, `f1_dhw_twozone_continuation.py` | gap 0.69 mean, 1.28 max | 0, 0; no first step moves. Its challenger is now what the code does, so this shows the change is in, not that it pays |
| #5087 starts outside the pins, `f3_unclipped_pin_start_ranking.py` | 24 outside, 3 inversions | the same reading: it counts before the prototype clips. Commit 1 clips where the starts are built, so the count reads 0; alone it moved no plan |

**The blocker, from the same harness.** With hot water pinned off, commit 2 makes the plan dearer by its own score: 112.82 to 115.54 on the winter day, 108.45 to 108.75 on the flat one. Commits 1 alone and the refill price alone leave both as they were; adding the second descent does it, and keeping the best start beside it did not prevent it. The other hot-water cases gain 0.6 to 2.0. The cause is not read; the harness shows 13 evaluations dropped by the work meter where 3 were before, and only one unmoved start goes on. First to try: descend the unmoved starts first, smooth on what is left. **Commit 2 is built only when no pinned day is dearer; otherwise it is dropped and #5328 and #5086 stay open with this table.**

## The end of the plan (#4658)

Tried once: the house's own heat under its floor plus 1 K bought back at the day's median price. `tests/backtest.py` passes 25 of 25 before and fails 1 of 25 with it: storage no longer pays more on a day of wide prices (+0.72) than on a flat one (+1.18). By the ruling of 30 December it ships without, and the issue stays open. The set alone is being read, so this is the credit and the set together.

## The live review's objections, answered

- **F1, two continuations stay:** right, taken into shape 2. **F4, the ground is SOLVE-RECORD:** right; the numbers here are of the older descent, and commit 2 is measured again there before it is built. With peak smoothing gone there is no second answer beside `_peaks_can_tie`.
- **F2, the peak in the loop:** the rows above carry the month's peak and its charge. The day's own (`peak_today`) is not set yet; owed. It cannot bring commit 3 back unless the one-zone houses turn.
- **F3, one owner of the reference tank's power:** right, taken into shape 6. Its test allows 1.5 % of the reference's bill, by the reviewer's 36 cases.
- **F5:** the walk takes each step's hour, and one walk is added, not two.
- **F6, stored heat not alike in five kinds of tank:** right; the settlement moves (shape 5). Not measured.
- **F7:** 96 quarters a day and `tests/work_budgets.json` per kind are owed, before commit 2.
- **F8:** #4932 (combi tank as one temperature) is now in `carries.txt`: not touched here, stays open.
- **F9:** peak smoothing warmed the two-zone gas house by 0.104 K h over its ceiling; it is not built.

Also refused: the floor-zeroed plan (#5332) moved 1 house of 32 and the price-only tank hold (#5331) 1 cell of 7; neither is in until read beside the set.

## For the fixer

Failing tests first: (1) no start outside its bounds, refill price at least 0; (2) a two-zone hot-water day no dearer than the finder's challenger, **and a pinned hot-water day no dearer than before**; (4) the start-cost day of `f2`; (5) objective and settlement price one end state alike, per kind of tank; (6) equal schedules publish a saving of 0 on a house the pump cannot hold, and the reference never passes the pump. Mutants: the clip, the kept best start, the kept count, `max(0, ...)`, the survival factor, the pump limit. Goldens: two-zone hot-water and start-cost scenarios move, claimed with direction in `tests/golden/claimed_drift.txt`; one-zone days without a start price or pins must not drift.

Hot files: `optimizer.py` after COMFORT-MONEY, ONE-ENGINE-END, SOLVE-RECORD, SPEED, HOT-WATER-STEP, QUICK-SOLVE; `dhw_planner.py` after HOT-WATER-STEP. Only COMFORT-MONEY was in the measured head. Re-read what SPEED did to `_descend` and how SOLVE-RECORD carries the smoothing, then run `kinds.py` again: the CPU columns hold only here.

## Owed

| what | command, in `dev/audit/harnesses/r13_objective/` unless named |
|---|---|
| the rest of the replanned houses (wood tank, gas, set valve, small pump, combi, direct slab, groups) | `kinds.py --mode loop --days tariff,cold --list ...`, then `lshow.py` *(running)* |
| small tank, solar panels, pinned hours, euro prices | `kinds2.py --more --days cold,tariff` *(running)* |
| the backtest of the set without the credit | `tests/backtest.py` with `DOB=clip,refill,cont,hinge,keep0,runs=4` *(running)* |
| #5253 and #5089 at both ends | `finding_neg_refill_price.py`, `finding_deferred_survival.py` *(queued)* |
| four refined, replanned with a priced start | `kinds.py --mode loop --days starts` |
| 15-minute steps; `peak_today` in the loop; three groups with one stage | not written: `kinds.py` needs the three switches |
| the pinned day's cause | `f3_unclipped_pin_start_ranking.py` with `DOB=clip,refill,cont` against `DOB=clip,refill` |
| #5331, #5332 beside the set; #5328's race | `kinds.py --days spring,starts` with `hold`, `zero`; finder's `race.py` |
| the score's regret, both trees | `tools/audit/regret_oracle.py grid` |
| structure and architecture score, both ends; the 60 s rule per kind of house | `tests/structure.py`; `tools/audit/archscore/` |
