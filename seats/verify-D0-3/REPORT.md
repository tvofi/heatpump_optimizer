# verify-D0-3: D0, seat s3, 4 findings

Harnesses: `v01_73.py` (01, 73), `v71.py`, `v72.py`, `v73b.py`, shared `vlib.py`; run each from the tree's root with `PYTHONPATH=tests/hastub`. Outputs, and the finders' harnesses re-run, in `results/`. The box was shared by this unit's own runs; no vote rests on a timing.
A container restart cut two runs; finished cells were kept and the rest completed. An earlier version of the 73 search, without global jumps, was stopped and replaced before its grid ran.

| finding | vote | severity | number |
|---|---|---|---|
| D0-s3-01 | verify | low | 0.139 SEK/day open loop; 0.026 SEK/day executed (mean of 35 priced cells) |
| D0-s3-71 | weaken | low | 0.000 SEK at the shipped 24 h horizon on every repository price profile |
| D0-s3-72 | weaken | low | 0.124 SEK mean change of the published saving (max 1.112), no change to any plan or bill |
| D0-s3-73 | refute | none | 0.000000 SEK/day on both headline cells once the challenger obeys the pump's limit |

## D0-s3-01: verify, low

- **value**: 0.139 SEK/day open loop; 0.026 SEK/day executed (mean of 35 priced cells)
- **metric_definition**: Open: money saved by deleting single hot-water steps of the shipped 24 h plan while the tank's window minimum stays >= min(own, 45) - 0.05 C, less the lost end heat at the P25 price / COP 2.5. Executed: bill of a 24 h closed loop (30 min re-plan) minus the same loop with redundant steps taken back inside ship_charges, end heat valued alike. SEK/day.
- **method**: Re-ran minrun.py and --prune as headed; then own harness v01_73.py over all 40 price x weather cells, open and closed loop.
- **reproduced**: 5.0823 SEK/day over 29 cells; --prune 1.6609; flat 0.0000 (load1 3.77 / 7.08, thread_factor 1.003 / 1.006)
- **independent_value**: open 0.1391 SEK/day mean of 35 (4.87 summed, drop-best mean 0.1079, flat -0.0142); closed loop 0.0259 (drop-best 0.0081, flat 0.0227); load1 2.45, thread_factor 1.0004
- **attacks**: (1) Reproduction exact, perturbation moves as stated (5.0823 -> 1.6609). (2) Grid artefact: the best cell, winter_extreme/winter_cold, holds 25 % of the 5.08 sum; 3.8135 without it. The sum is over 29 separate days: 0.175 SEK/day per cell. (3) Null: own open-loop net is -0.014 SEK/day on flat, so the gain is price optimality. But --prune also lowers the flat cells' hot-water bill (flat/shoulder 5.622 -> 5.262) by ending the tank colder, so the perturbation partly moves heat out of the day; the finder's admitted-move metric is not affected. (4) Masking: with the shipped 30 min re-plan the executed gain is 0.026 SEK/day of a 15.96 SEK mean bill (0.16 %), 9 cells better and 10 worse by more than 0.02 SEK, 0.008 without the best cell; the hot-water window minimum is unchanged. What the house does wrong: almost nothing measurable, because the next re-plan drops or moves most of the surplus; the visible part is a published plan with a needless, sometimes peak-priced, hot-water block. Low is earned, no more.
- **reachable**: Yes: ship_charges runs in every hot-water solve at the production horizon (24 h) and step (15 min); no stub symbol is involved.
- **class**: new (nearest P4, an optimum not bracketed; here a staged heuristic never revisits its own additions)
- **seam_rule_enumerates**: Yes: it lists the call sites of every stage that adds charge (_plan_dhw_cheapest_first twice, _apply_dhw_min_run, _repair_dhw_floor, _apply_dhw_pins, ship_charges, hold_to_the_hour), plus definitions and one docstring line.

## D0-s3-71: weaken, low

- **value**: 0.000 SEK at the shipped 24 h horizon on every repository price profile
- **metric_definition**: Executed 48 h bill of production minus that with _refill_price floored at 0, both re-planned every 30 min at a 24 h horizon, less the end-heat difference at the mean price / COP 3, SEK over 2 days; and the number of 24 h windows with a negative refill price.
- **method**: Re-ran finding_neg_refill_price.py and --perturb-clamp-zero as headed; then own harness v71.py: a window census of the 8 profiles at 24 start hours, and closed loops on summer_negative as it is and with its lowest price held 7, 9 and 12 h.
- **reproduced**: vs_09h_energy_lost 13.5000 kWh, bill 1.6200 SEK, LOO 8.2500, MPC 0.0000, flat 0.000000; --perturb-clamp-zero 0.0000 (load1 3.816, thread_factor 1.1866 / 1.1850)
- **independent_value**: 0.0000 SEK/2 d as shipped (4 cells); made-up days: 7 h +0.1205 (-0.571..+1.018), 9 h -0.2247 (-1.122..+0.894), 12 h +0.4885 (0..+1.110); flat 0.000000; load1 1.00, thread_factor 1.0000
- **attacks**: (1) Reproduction exact and the perturbation goes to zero. (2) Reach: all 7 evidence cells use a 6 h horizon. Production builds OptimizationConfig.from_mapping, which sets no horizon_hours; the default is 24 h and there is no option for it. At 24 h the refill price is negative in 0 of 24 start hours on summer_negative (min 0.300) and on every other profile; it needs a quarter of the window, 6 h, below zero. (3) The finder's own closed loop is 0.000 SEK even at 6 h. (4) On made-up days with 7 to 12 negative hours the path is live (every solve reads a negative refill price), but the floor at 0 is no clean gain: it gains 0.22 to 1.11 SEK per 2 days in shoulder weather and costs 0.29 to 1.12 SEK in winter_cold at 7 and 9 h (at 12 h: +0.63 and 0.00). Means +0.12, -0.22 and +0.49, drop-best -0.18, -0.60 and +0.28. So 'must never turn negative' is not established as the right law: if the next window can also buy at a negative price, a deficit is worth something. (5) Flat null 0.000000. What the house does wrong: nothing on a day with under 6 negative hours; on longer ones it may buy less paid-for heat, worth at most about 0.55 SEK/day here, and the saving shown shifts. Only the missing decision about the sign stands.
- **reachable**: Only when at least a quarter of the 24 h window is priced below zero with fees and tax in; the 6 h horizon of the evidence cannot be configured in Home Assistant.
- **class**: N-wrong-law (nearest; a missing sign rule rather than a contradicted law)
- **seam_rule_enumerates**: Yes: the definition and both callers (_terminal_cost, _deferred_energy_cost).

## D0-s3-72: weaken, low

- **value**: 0.124 SEK mean change of the published saving (max 1.112), no change to any plan or bill
- **metric_definition**: predicted_savings as shipped minus predicted_savings with the buffer's survival applied to the end gap inside _deferred_energy_cost, SEK per 24 h plan, valve-storage plant.
- **method**: Re-ran finding_deferred_survival.py and --perturb-apply-survival as headed; then own harness v72.py on the shipped figure over 35 price x weather cells, with a continuation test of what the end gap is really worth over the next 48 h on 8 cells.
- **reproduced**: max gap 3.437679, min 0.221190, LOO 1.402575, flat 0.927120, plain 0.000000 SEK; --perturb-apply-survival all 0.000000 (load1 2.242 / 2.463, thread_factor 1.0097 / 1.0101)
- **independent_value**: end gap only: mean |d| 0.1240, max 1.1122, drop-best 0.0949 SEK; every settlement call: 0.3682, 1.8145, 0.3256; plain null 0.000000; load1 4.65, thread_factor 1.0000
- **attacks**: (1) Reproduction exact, perturbation to zero, plain null 0. (2) The finder's metric is not the published error: it prices the whole deficit from a full tank, while the settlement prices plan end minus thermostat end, two tanks that mostly end within a few kelvin. At the finder's largest price and weather, winter_moderate/shoulder (3.44 SEK there at 6 h), the published 24 h figure moves 0.014 SEK. (3) Over 35 cells: mean |change| 0.124 SEK, 0.095 without the best, 6 cells above 0.1. The large ones are summer days where the tank ends hot with no use for the heat: winter_extreme/summer_warm shows 1.685 SEK where 0.573 is earned, summer_negative/summer_warm 1.750 against 0.967. (4) Applied to the start gap as well, the mean signed change is -0.205 SEK and the largest 1.81, so the proposed fix moves the figure both ways depending on where it is placed. (5) Which law is truer: against the real worth of the gap over the next 48 h the error is 0.959 SEK as shipped and 0.939 with survival, no useful difference over 8 cells; only the no-demand summer cell separates them (worth 0.000, booked -0.260 shipped, 0.000 with survival). (6) tests/physics_metamorphic.py pins the settlement without survival and the objective with it, so the divergence is known to the suite, while _terminal_cost's docstring says both agree. (7) It survives flat prices, so it is not price optimality. What the house does wrong: nothing; a sensor overstates the saving, mainly in summer on a valved 500 l tank.
- **reachable**: Yes, on plants where buffer_is_store holds (a mixing valve and a large tank): predicted_savings and savings_percentage sensors. The energy ledger does not read it and no plan depends on it.
- **class**: P2
- **seam_rule_enumerates**: No: it lists only the four lines that already apply survival. The faulty seams (_deferred_energy_cost, _stored_thermal_energy, _settle_horizon, _start_gap_cost) do not match it; grep '_deferred_energy_cost\|_stored_thermal_energy\|_terminal_cost' would.

## D0-s3-73: refute, none

- **value**: 0.000000 SEK/day on both headline cells once the challenger obeys the pump's limit
- **metric_definition**: The finder's regret with its two challengers held to space + hot water <= max_electrical_power at every step, SEK/day; and the peak of space + hot water over that limit in the winning challenger, kW.
- **method**: Re-ran finding_closed_loop_regret.py and --perturb-horizon-48h as headed; then v73b.py (the finder's loop and challengers over all 40 cells, with and without the shared limit) and an own search in v01_73.py (global jumps plus pairwise descent, no worse on bounds, end stores and production's objective) at 30 min and 2 h re-plans.
- **reproduced**: 0.286550 and 0.266256 SEK, d_obj 0.338815 and 0.213561, flat 0.000000; 48 h: 0.0150 and 0.7585 (load1 4.137 base, thread_factor 1.0001); 40-cell mean 0.02007
- **independent_value**: regret with the shared limit 0.000000 on both headline cells; 40-cell mean 0.00625, drop-best 0.00001; own search 0.0019 (30 min) and 0.0010 (2 h) mean of 35; load1 6.35 / 2.45, thread_factor 1.0008 / 1.0004
- **attacks**: (1) The winning challengers are not runnable. regret_oracle.Loop.in_limits checks space and hot water separately against the pump's limit, never their sum. summer_typical/winter_cold's greedy winner draws 4.8 kW over a 6 kW pump in 7 steps; summer_negative/winter_mild's perturbed winner 2.54 kW over in 1 step. All 4 winners on the plane break the limit; the executed plan breaks it in 0 of 40 cells. (2) With the shared limit the same challengers give 0.000000 on both headline cells. (3) The one cell that keeps a large money regret, summer_typical/winter_mild 0.2497, is the one the finding itself excludes because it worsens the objective. (4) The perturbation fails its direction: 48 h lowers one headline cell (0.2865 -> 0.0150) and raises the other (0.2663 -> 0.7585). (5) The evidence re-plans every 2 h; the shipped default is 30 min. (6) Leave-one-out: the 40-cell mean 0.0201 becomes 0.0062 with the limit and 0.00001 without its best cell. (7) Own search finds one small feasible gain on money with an objective no higher: summer_typical/winter_mild, 0.068 SEK/day at 30 min and 0.034 at 2 h, of a 6.99 SEK bill; 0 in the other 39 cells. What the house does wrong: nothing shown.
- **reachable**: No: the cheaper schedules need more power than the pump has.
- **class**: I-type instrument fault in tools/audit/regret_oracle.py (nearest P3, a capacity limit applied inconsistently); the production claim would be P4
- **seam_rule_enumerates**: No: it runs the oracle over the price-weather cells and names no code seam; its cells inherit the limit fault.

## Same fault twice?

None of the four is the same fault as another. 71 and 72 both touch `_deferred_energy_cost`, but one is the price's sign and the other the tank's mass.

## Lead (instrument)

`tools/audit/regret_oracle.py` `Loop.in_limits`, `greedy` and `perturbed` hold space heating and hot water to the pump's limit separately, not their sum. On the price-weather plane this raises the mean regret from 0.00625 to 0.02007 SEK/day, and all 4 winning challengers exceed the limit. It feeds decision 0018's `regret` term. Measured by `v73b.py`.
