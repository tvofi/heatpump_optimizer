# R13-SEAM-OBJECTIVE: the day temperature pulls, heat in store has one price, the saving has one reference house

**State: ready for its second design review; only commit 2 is redrawn.** Ground: `7638c5c4005` (`handoff-wip/r13-solve-record-wip`, which holds COMFORT-MONEY). Every number is from that head against a prototype on it, 96 quarters and the 34 kinds of house of `lived.py`'s `houses()`. Decisions ADR-R13-005 and -007. Every finding and carry: `carries.txt`. Rows: `loops.txt`.

**The null** is a tree's own spread: the same plan with the house 0.005 K warmer, or the target 0.01 K apart. A change inside it is not built.

**Owners.** `optimizer.py`: the comfort pull, the reference house. `heat_price.py`: which stores count and their heat's worth. `dhw_planner.py`: the reference tank's power.

## What is built, in this order

| commit | finding | plans moved | what it does to a home |
|---|---|---|---|
| 1. Every start inside its pins; refill price never below 0 | #5087, #5253 | 0 of 306 | a day of negative prices no longer books lost heat (1.62 SEK, 13.5 kWh to 0) |
| 2. The day temperature pulls | #4451, tvofi 2 January | 0 at 21 °C and below | 22 °C and more makes the rooms warmer |
| 3. One list of stores, one surviving share | #5089 | 0 of 340 | the saving of houses with a tank moves, up to 16 points on a summer day with a bill of a few SEK |
| 4. One reference house, under its pump | #5234 | 0 of 340 | the saving moves, -2.8 to +2.1 SEK a day by kind; months restart (below) |

**1.** `_multi_start_minimize` clips its candidates to `bounds` before it ranks them; `_refill_price` returns at least 0.

**2.** The pull is the squared miss over the band from floor to target, so a higher target weakened its own pull. In `_solve_objectives` the band is now counted from at most the shipped day temperature: `np.minimum(comfort_targets, DEFAULT_COMFORT_TEMP_DAY)` in place of `comfort_targets`. No test of hour or kind of day; 21 or less gives today's number.

| rooms by day against 21 °C: warmer / cooler by 0.05 K, mean; money | at 20 °C | at 22 °C | at 23 °C |
|---|---|---|---|
| now, 68 cells | 8 / 43, -0.13 K; +1.9 % | **5 / 7, -0.01 K**; -0.4 % | 20 cells: 4 / 7, -0.01 K |
| commit 2 | as now | 49 / **0**, +0.24 K; +2.8 % | 15 / 0, +0.52 K; +7.4 % |

A cell is a house on a cold or moderate day, the mean of three targets 0.01 K apart; null: median 0.015 K, 90 % under 0.11 K. On SOLVE-RECORD's newest head `393ba9020ca8`, 20 cells: 22 °C again 15 / 0, and the same plans to the bit at 20, 21, a weekend day of 19.5, a holiday at 18, away with a return and without. Cold, missed hot water and over-ceiling heat move by at most 0.1 K h.
**Its price: the fault below 21 stays.** At 20 °C 8 of 68 cells are 0.06 to 0.14 K warmer than at 21. The two-sided form (day steps counted from 21 both ways) cures that and is refused by the review's rows: an empty house without a return came out 0.27 K warmer, a weekend day of 19.5 0.10 K warmer, so a lower wish pulled less.

**3.** `heat_price.py` gets the one list of a house's stores (name, mass, what survives the plan's end), read by `_terminal_cost`, `_deferred_energy_cost` and `_stored_thermal_energy`. The surviving share (`_buffer_survival`) travels in `_settlement_caps`, where the finder's harness reads it. A tank that is no store (under 100 l, or without a valve) is in neither: today the settlement alone charges 0.10 to 1.43 SEK per 5 K for it.
`_stored_thermal_energy` has a second reader: `_settlement_schedule`'s `stored_at`, whose `stored_kw_th` the ledger books as the month's stored line. It passes no caps, so a real store keeps its whole heat there (the steps must add up); a tank that is no store will book 0, for 5 K today 0.20 kWh at 35 l, 0.52 at 90 l, 2.90 at 500 l without a valve in two zones.

**4.** The reference walks from the state it would have kept and from the measured one, and the kWh between them are priced at `_refill_price`. `_start_gap_cost`, its three caps and `EndGap` go. Both walks take each step's hour; the wood side of both ends is the plan's (`_sharing_wood_side`; without it a wood house books its tank as a saving). Beside hot water its rooms get what the pump has left: one function in `dhw_planner.py` for the reference tank's flat power, read by `_baseline_dhw_economics`, `_compute_baseline_power`, `_pump_unreachable` and `_thermostat_held_state`. The reference obeys the pump's own limit alone, as today; a limit from outside is R13-CAPS-AND-FLOORS'.
The solve's first guess stays today's thermostat under the whole pump: the limited one moved 38 of 306 plans, 20 for the worse. One walk of the reference more, two beside hot water.

| a house run by the reference's own thermostat has to save 0 | before | after |
|---|---|---|
| flat price, 34 kinds | median 0.83, worst 4.71 SEK | **0.00 in all** |
| cold day, 24 h of prices | median 2.43, worst 5.65 | median 2.13, worst 6.03 |
| finder's `saturated.py`: equal energy; over the pump | -27.91 %; 7.41 kWh | 0.00 %; 0.00 kWh |

What is left on a day of prices is the hour the heat was bought in against the refill price. On the cold day it understates the saving, and 9 of 34 kinds read further from 0 than before (two zones without a valve; wood tank, direct slab and combi with hot water): their reference now stays under its pump. In spring it overstates it (direct slab with hot water +2.16, was +1.77). In the review's 16 further kinds the cold day's sum off 0 falls from 98 to 34 SEK, at a part-load derate of 0.3 from 205 to 62, most of it in 4 undersized pumps; the other 12 go from 36 to 28, at the derate from 47 to 56, worst 8.9 (5.2 without). The flat day is 0 by the formula: it guards the code.

## What is not built, and why

| change | the plan's own score, before / after | a day lived, planned every 30 minutes, settled | verdict |
|---|---|---|---|
| peak smoothing (#5088) | 68 plans: 64 better, 0 worse, -234 | 6 houses x 3: **+4.6 ± 1.0 SEK dearer**, 13 of 18 | dearer |
| second descent for hot water, two zones (#5086, #5328) | 180 plans: 90 better, 4 worse, -0.21 each; evaluations +23 % | 26 pairs: cold +0.3 ± 0.3, tariff +0.6 ± 1.4 | not told from noise |
| four on/off plans refined (#5329) | 136 plans: 26 better, 11 worse (to +1.5, null 0.3) | not run | some kinds worse |
| one descent rule for floors, groups and both paths (F1); the groups' stage in the floors' form | 198 plans: 61 better, 73 worse (to +4.5); 36: 8 and 7 | not run | as good as a coin |
| one judge of missed hot water, by the hot water's own draw (carries 6, 9), at a derate of 0.2 | 192 plans: 1.3 % cheaper | not run | **73 plans miss more hot water, none less: 0.7 to 223 K h in all** (null 0.05) |

- The pinned day (112.82 to 115.54) is cured in the prototype's `late`, with no gain in a lived day (`loops.txt`).
- **What SOLVE-RECORD gives up** (`393ba9020ca8`): 11 to 30 % of its gain in the score over v12.0.0, 8 to 12 % more solver rows, and one two-zone house 0.42 K h colder.
- **None of it belongs in these commits:** they touch no descent. The cure, the smooth first descent, takes 1.9 to 2.2 times v12.0.0's work, and smoothed peaks cost 4.6 SEK a lived day above. Score: #5088; rows: R13-SEAM-SPEED; the one house: no kind is colder in the mean.

Open with this table or `carries.txt`: #4658, #5086, #5088, #5328, #5329, #5331, #5332.

## What a home sees on updating

- Day temperature 21 °C or less, and away: the same plans. Above it: warmer rooms at the next plan, +2.8 % at 22, +7.4 % at 23. The release note says so first.
- The saving: `REFERENCE_BASIS` in `ledger.py` goes from 7 to 8 with commit 4. Booked months and the open one keep their two columns and state no saving; a new month does. Commit 3 goes out with 4, never alone. No option, no migration.
- **R13-SAVING-HOUSE** (own design, queued) decides whose house the month is measured against and meets this group in `_compute_baseline_power`'s start and `REFERENCE_BASIS`: in the same release it shares the step to 8, later it takes 9. So does R13-THERMOSTAT.

## For the fixer

Failing tests first, by commit:
1. A pinned day hands no start outside its bounds; a day of negative prices has a refill price of 0.
2. 22 or more by day: the steep cold day, one zone without a tank, gets at least 0.05 K warmer from target 21 to 22 and from 22 to 23, each the mean of five targets 0.01 K apart (against 21: now -0.04 and -0.07, then +0.12 and +0.27). Null, green before and after, one check each, the plan to the bit: away without a return; a weekend day of 19.5; 20 and 21; a group of 18 beside one of 21.
3. One end state has one price in plan and settlement, per kind of tank, 35 and 90 l included; `finding_deferred_survival.py` reads 0. In `tests/features_model.py`, `_sh_readers`' "settlement row": 5 K more in a tank that is no store books 0, in a 500 l store behind a valve its 2.90 kWh.
4. On a flat day a house run by the reference saves 0 within 0.01 SEK, every kind; the reference with its hot water never passes the pump; a month stamped 7 states no saving; `saturated.py`.

Mutants: the clip, the `max`, the `np.minimum`, the survival factor, the wood side, the pump's rest, the basis. Goldens: none of 21 or below may move with 2, `away_setback` included; the saving fields move with 3 and 4; no schedule may move with 1, 3 or 4. Claim in `tests/golden/claimed_drift.txt`. The solver's work (`spent` in `lived.py`'s rows) is the same to one at 21. Sibling sites: `rg "_refill_price|buffer_modelled|buffer_is_store|_compute_baseline_power|comfort_targets - temp_min"` over the integration.

Hot files: `optimizer.py` after QUICK-SOLVE and before SEAM-PINS; `dhw_planner.py` after HOT-WATER-STEP; `heat_price.py`; `ledger.py` after HONEST-SAVING. Before dispatch, re-read how SEAM-SPEED, HOT-WATER-STEP and QUICK-SOLVE changed `_settle_horizon` and `_framed`, then run `lived.py --mode plan` at both ends: commits 1, 3 and 4 must read "the same to the bit". `tests/structure.py` and `tools/audit/archscore/` were not run here; the shape removes `EndGap` and a function of eleven parameters and adds one.
