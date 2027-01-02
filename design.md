# R13-SEAM-OBJECTIVE: the day temperature pulls, heat in store has one price, the saving has one reference house

**State: ready for design review.** Ground: `7638c5c4005` (`handoff-wip/r13-solve-record-wip`, which holds COMFORT-MONEY). Every number is from that head against a prototype on it, 96 quarters, 34 kinds of house: one and two zones with no tank, 35 l, 500 l, 500 l behind a hand-set and a written valve; small pump, wood tank, gas, direct slab, combi, three zone groups; each with and without hot water (combi: with). Decisions ADR-R13-005 and -007. Every finding and carry: `carries.txt`. Rows: `loops.txt`.

**The rule used.** A tree is compared with itself first: the same plan asked again with the house 0.005 K warmer (or the target 0.01 K apart). That spread is the null. A change inside it is not built.

**Owner of each fact.** `optimizer.py`: what the comfort pull is measured from, and the reference house. `heat_price.py`: which stores count and what their heat is worth. `dhw_planner.py`: the reference tank's power.

## What is built, in this order

| commit | finding | plans moved | what it does to a home |
|---|---|---|---|
| 1. Every start inside its pins; refill price never below 0 | #5087, #5253 | 0 of 306 | a day of negative prices no longer books lost heat (1.62 SEK, 13.5 kWh to 0) |
| 2. The day temperature pulls | #4451, tvofi 2 January | 0 of 306 at 21 °C | 22 °C makes the rooms warmer, 20 °C cooler |
| 3. One list of stores, one surviving share | #5089 | 0 of 340 | the saving of houses with a tank moves, up to 16 points on a summer day with a bill of a few SEK |
| 4. One reference house, under its pump | #5234 | 0 of 340 | the saving moves, -2.8 to +2.1 SEK a day by kind; months restart (below) |

**1.** `_multi_start_minimize` clips its candidates to `bounds` before it ranks them; `_refill_price` returns at least 0.

**2.** The pull is the squared miss divided by the band between target and floor, so a higher target widened the band and weakened its own pull. The band is now counted from the shipped day temperature (`DEFAULT_COMFORT_TEMP_DAY`, 21) on the steps that follow a day temperature: everyday, weekend, and each group's own. Night, away and holiday steps keep theirs. One function beside `_comfort_bounds`, `_band_targets(config, h, targets) -> np.ndarray`, read in `_solve_objectives` alone. It is the general form of the trial's line (438fa1789eee), which told a day step by its value.

| rooms by day, cold and moderate day, 68 cells, each the mean of three targets 0.01 K apart | at 20 °C | at 22 °C |
|---|---|---|
| now: warmer / cooler by 0.05 K, mean | 8 / 43, -0.13 K | **5 / 7, -0.01 K** |
| commit 2 | **0** / 48, -0.15 K | 49 / **0**, +0.24 K |
| money paid, against 21 °C: now, then with commit 2 | +1.9 %, +0.1 % | -0.4 %, +2.8 % |

Null: median 0.015 K, 90 % under 0.11 K. At 21 °C all nine kinds of day give the same plans to the bit. Cold, missed hot water and heat over the ceiling do not change beyond 0.1 K h over 68 cells. A pump that runs flat out gives nothing (0.00). The day slider (R13-WHAT-IF-DAY-WARMTH) builds on this.

**3.** `heat_price.py` gets the one list of a house's stores (name, mass, what survives the plan's end), read by `_terminal_cost`, `_deferred_energy_cost` and `_stored_thermal_energy`. The surviving share (`_buffer_survival`) travels in `_settlement_caps`, so the finder's harness, which calls the settlement directly, reads it. A tank that is no store (under 100 l, or without a valve) is in neither: today the settlement charges 0.10 to 1.43 SEK per 5 K for it and the plan nothing. The settlement moves, no plan.

**4.** The reference walks from the state it would have kept and from the measured one, and the kWh between them are priced at `_refill_price`. `_start_gap_cost`, its three caps and `EndGap` go. Both walks take each step's hour; the wood side of both ends is the plan's (`_sharing_wood_side`; without it a wood house books its tank as a saving, up to 16 SEK). Beside hot water its rooms get what the pump has left: one function in `dhw_planner.py` for the reference tank's flat power, read by `_baseline_dhw_economics`, `_compute_baseline_power`, `_pump_unreachable` and `_thermostat_held_state`. The reference lives under the pump's own limit alone, as today (ADR "one reference house"); a limit from outside is R13-CAPS-AND-FLOORS'.
The solve's first guess stays today's thermostat under the whole pump: handing it the limited one moved 38 of 306 plans, 15 better and 20 worse, one by 3.0 SEK. A guess and a reference are two facts. One walk of the reference more, two beside hot water, no evaluation more.

| a house run by the reference's own thermostat has to save 0 | before | after |
|---|---|---|
| flat price, 34 kinds | median 0.83, worst 4.71 SEK | **0.00 in all** |
| cold day, 24 h of prices | median 2.43, worst 5.65 | median 2.13, worst 6.03 |
| finder's `saturated.py`: equal energy; over the pump | -27.91 %; 7.41 kWh | 0.00 %; 0.00 kWh |

What is left on a day of prices is the hour the heat was bought in against the refill price, and it understates the saving. Three kinds (combi, direct slab and wood tank, two zones with hot water) read further from 0 there than before (at most 6.03): their reference no longer draws more than its pump.

## What is not built, and why

| change | the plan's own score, before / after | a day lived, planned every 30 minutes, settled | verdict |
|---|---|---|---|
| peak smoothing (#5088) | 68 plans: 64 better, 0 worse, -234 | 6 houses x 3: **+4.6 ± 1.0 SEK dearer**, 13 of 18 | dearer at home |
| second descent for hot water, two zones (#5086, #5328) | 180 plans: 90 better, 4 worse, -0.21 each; evaluations +23 % | 26 pairs: cold +0.3 ± 0.3, tariff +0.6 ± 1.4 | not told from noise |
| four on/off plans refined (#5329) | 136 plans: 26 better, 11 worse (to +1.5, null 0.3) | not run | some kinds worse |
| one descent rule for floors, groups and both paths (F1) | 198 plans: 61 better, 73 worse (to +4.5) | not run | as good as a coin |
| one judge of missed hot water, by the hot water's own draw (carries 6, 9), at a derate of 0.2 | 192 plans: 1.3 % cheaper | not run | **73 plans miss more hot water, none less: 0.7 to 223 K h in all** (null 0.05) |
| the groups' stage in the floors' form | 36 plans: 8 better, 7 worse (to +2.5, null 0.6) | not run | the same |

- **The pinned day, read.** The work meter gives the descents to the best-ranked starts. Moved starts rank first, so the unmoved start that led to 112.82 was never descended, and the day ended at 115.54. Run after the first descent, from its two lowest ends, the pinned days come out at 112.42 and 107.97 (flat: 108.45). So the blocker is solved, the optimality cell reads 0 (105.84 to 105.17), and the lived day still shows no gain. The prototype keeps it as `late`.
- A better score is no cheaper day: the solver buys heat in dear hours for a tomorrow the next plan decides again. Whoever takes up the plan's end (#4658) starts there.
- **The lived second-descent rows** compare two processors, which adds to the null; the plan rows do not.
- The end credit (#4658) fails `tests/backtest.py` 1 of 25: open by the ruling of 30 December. The hold (#5331, 1 of 7 cells moved) and the floor-zeroed plan (#5332, 1 of 32) show no effect to build on.

These findings stay open with this table: #5086, #5088, #5328, #5329, #5331, #5332. `_descent_pair` and both continuations stay as SOLVE-RECORD leaves them, so no second rule arises beside `_peaks_can_tie`.

## What a home sees on updating

- Day temperature 21 °C: the same plans. Another one: warmer or cooler rooms at the next plan, +2.8 % at 22. The release note says so first.
- The saving: `REFERENCE_BASIS` in `ledger.py` goes from 7 to 8 with commit 4. Booked months and the open one keep their two columns and state no saving; a new month does. One step for the release: commit 3 goes out with 4, never alone. No option, no stored plan and no migration.
- **R13-SAVING-HOUSE** (own design, queued) decides whose house the month is measured against. It meets this group in `_compute_baseline_power`'s start and in `REFERENCE_BASIS`. In the same release it shares the step to 8; later it takes 9. R13-THERMOSTAT's wish changes the targets that walk reads, by the same rule.

## For the fixer

Failing tests first, by commit:
1. A pinned day hands no start outside its bounds; a day of negative prices has a refill price of 0.
2. Rooms 19 to 22 °C: the slope of the pull does not fall from target 21 to 22. The steep cold day: 22 is at least 0.05 K warmer than 21 and 20 no warmer, each the mean of five targets 0.01 K apart. Null: at 21 the plan is the same to the bit, for weekend, away, holiday and groups too.
3. One end state has one price in plan and settlement, per kind of tank, 35 and 90 l included; `finding_deferred_survival.py` reads 0.
4. On a flat day a house run by the reference saves 0 within 0.01 SEK, every kind; the reference with its hot water never passes the pump; a month stamped 7 states no saving; `saturated.py`.

Mutants: the clip, the `max`, the day-step test, the survival factor, the wood side, the pump's rest, the basis. Goldens: `away_setback` has another day temperature and moves with 2; the saving fields move with 3 and 4; no schedule may move with 1, 3 or 4. Claim in `tests/golden/claimed_drift.txt`. No row of `tests/work_budgets.json` may rise: the evaluations are the same to one. Sibling sites: `rg "_refill_price|buffer_modelled|buffer_is_store|_compute_baseline_power|comfort_targets - temp_min"` over the integration.

Hot files: `optimizer.py` after QUICK-SOLVE and before SEAM-PINS; `dhw_planner.py` after HOT-WATER-STEP; `heat_price.py`; `ledger.py` after HONEST-SAVING. Before dispatch, re-read how SEAM-SPEED, HOT-WATER-STEP and QUICK-SOLVE changed `_settle_horizon` and `_framed`, then run `lived.py --mode plan` at both ends: commits 1, 3 and 4 must read "the same to the bit". `tests/structure.py` and `tools/audit/archscore/` at both ends were not run here; the shape removes `EndGap` and a function of eleven parameters and adds two functions.
