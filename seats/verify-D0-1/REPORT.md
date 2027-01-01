# verify-D0-1: votes on six D0 findings, round 13

Machine: 4 vCPU Linux container, 15 GB. Every figure is a deterministic count or cost, no timing is claimed; runs shared the box (load1 1.0 to 5.1, thread_factor 1.00).
Harnesses: v2_open.py (races), v2_loop.py and v2_credit.py (closed loop), v2_dhw.py (01), v2_pins.py (73); v2common.py and arms.py are shared. Logs: logs/. Each header says how to run it.
My first perturbation runs of 71, 72 and 74 set the variable on the wrong command and were stopped; logs/p_f71, p_f72 and p_f74 are the valid ones, and the second half of logs/v1_f71, v1_f72_73 and v1_f74 is not a perturbation.
dbg.py is a leftover trace script, not evidence.

| finding | vote | severity | my number |
|---|---|---|---|
| D0-s1-01 | weaken | low | 1.0789 |
| D0-s1-02 | verify | low | 0.2648 |
| D0-s1-71 | verify | medium | 1.1289 |
| D0-s1-72 | weaken | low | 1.5143 |
| D0-s1-73 | verify | low | 7.6881 |
| D0-s1-74 | verify | medium | 9.28 |

## D0-s1-01: weaken, low

- **My number**: 1.0789
- **Metric**: SEK per 24 h plan the shipped hot-water schedule costs above the best plan local moves (drop, trim, move a charged step) reach on the production tank walk, space plan fixed, every floor, ceiling, end temperature, 0.6 kW least block and 6 kW limit kept
- **Method**: V1: dhw_dp.py evidence, null, --floor-power 0.17 and 2.0, and dhw_loop.py on three cells. V2: v2_dhw.py, a local search of my own (no dynamic program), 42 cells open loop (7 prices, 3 weathers, 1 and 2 zones), 6 cells at minimum power 0.17, and 5 cells in closed loop (v2common.loop, 30 min re-planning, day 2 of 2).
- **Attacks and outcomes**: What does the house do wrong, how often, what stops it: on most priced days the 24 h plan holds blocks that a cheaper equal-comfort plan drops or moves, but they lie mostly in later hours and re-planning every 30 min removes much of it before it is played. Closed loop with my search: +0.0000 SEK/day in winter_extreme, winter_typical, winter_narrow and winter_moderate (all winter_mild); flat +1.53, which comes through the space plan and is not a price effect. Finder's own closed loop with the stronger DP plan re-run: hot-water part +0.60 (extreme), +0.27 (typical), +0.20 (flat); whole bill +0.13, +0.76 and -3.82 SEK/day, so the whole-bill sign is not stable. Null: my search finds 0.000 to 0.005 SEK at flat prices, so the 0.21 flat residue is the DP's finer fill, not price. Shortfall half of the claim: reproduced from raw_dp as a count (309 of 1200), but the summed shortfall is small (median 0.47 K-steps, maximum 1.93 over the horizon; worst single step in my cells 0.78 K beyond the 0.05 K tolerance), which no household notices; the cells I saw short are all summer_cool weather (flat, shoulder, summer_typical). Aggregate recomputed from raw_dp: 393 cells, mean 0.283, median 0.198, 43 negative (the bound loses there), 60 above 0.5. My walk prices the production loop at 37.287 SEK/day, the same as the finder's.
- **V1 reproduced**: 1.2489 (null 0.2118; --floor-power 0.17: 0.0514; 2.0: 4.8992), load1 1.65, thread_factor 1.002
- **V2 independent**: 1.0789 SEK in the evidence cell (finder 1.2489; mine is a lower bound); flat twin 0.0000; minimum power 0.17: 0.0000 in 6 of 6 cells; realised 0.0000 SEK/day in 4 of 4 priced cells
- **V3 reachable**: yes: dhw_planner runs in every hot-water solve, no stub symbol is involved; the evidence house is golden.py's 300 l tank with a 1 kW minimum
- **V3 class**: new (nearest P4, but the cause is a rounding pass with no cost test, not the seed set)
- **V3 seam rule**: partly: it lists the min-run, greedy and floor-repair seams in dhw_planner.py (run), but not _ctx_clamp, _plan_dhw_min_cost (where the trickles arise) nor dhw_charges.py, which the finding itself names

## D0-s1-02: verify, low

- **My number**: 0.2648
- **Metric**: ranking score of the shipped plan minus the score with six starts of the verifier's own added to every multi-start, same inputs, SEK-equivalent
- **Method**: V1: race.py evidence, null and --drop-seeds. V2: v2_open.py 02, 40 cells drawn with seed 99 (7 prices, 2 weathers, zones, hot water, 3 plants, all 24 h), starts price-ranked at 0.1, 0.5, 0.8 and 1.3x the guess energy, level, and the cheapest half. Closed loop (v2_loop.py): re-planned every 30 min, days 2 and 3 of 3 scored, slab and buffer end stores credited at COP 3 and the mean price (v2_credit.py). Two cells, v2_loop.py 02.
- **Attacks and outcomes**: What does the house do wrong, how often, what stops it: 1 of 40 random 24 h cells improves by more than 0.1 (35 priced cells: mean 0.0120; 5 flat: mean 0.0183, maximum 0.0916), so the effect is rare and no larger on priced cells than on flat ones: descent coverage, not price. Closed loop: +0.14 SEK/day of 119 in winter_narrow/winter_cold/two-zone/dhw/750 l buffer, and +0.20 at flat prices: not a price gain. Aggregates recomputed from raw/: 24 h maximum 0.8296, mean 0.0097, 16 of 800 above 0.1 when a cell that fails the finder's own parity test counts as zero (the finding says 17); 48 h 39 of 800, maximum 2.1113. The product plans 24 h, so the 48 h half is outside what a house meets. The challenger drops move_starts and keeps the lower of two arms; mine adds starts to one call and still finds the effect. Same class of missed basin as D0-s1-71 on two-zone hot-water cells, which may explain part of it.
- **V1 reproduced**: 0.8296 (null 0.0000; --drop-seeds 3.6604), load1 2.92, thread_factor 1.000
- **V2 independent**: 0.2648 maximum, 1 of 40 cells above 0.1; realised +0.137 SEK/day priced, +0.204 flat
- **V3 reachable**: yes at 24 h: the same multi-start runs in every solve; the 48 h cells are not reachable, no setting sets the horizon
- **V3 class**: P4
- **V3 seam rule**: partly: it lists the two start builders, the ranked-start helper and both call sites (run), but not _multi_start_minimize, where the finding is hooked, nor h.extra_starts

## D0-s1-71: verify, medium

- **My number**: 1.1289
- **Metric**: ranking score of the shipped plan minus the score when _descend's starts are also moved over the 0.1 K rounded comfort corner, production's own starts kept, SEK-equivalent, same inputs
- **Method**: V1: f1_dhw_twozone_continuation.py, then DESCEND_WITH_CONT=0. V2: v2_open.py 71, 20 cells (5 prices; winter_cold and winter_mild plain, 750 l buffer, single zone) with three arms: continuation beside the starts, continuation replacing them, and a control that makes the same extra descents on the sharp corner. Closed loop (v2_loop.py): re-planned every 30 min, days 2 and 3 of 3 scored, slab and buffer end stores credited at COP 3 and the mean price (v2_credit.py). Four cells, v2_loop.py 71.
- **Attacks and outcomes**: What does the house do wrong, how often, what stops it: in 11 of 12 priced two-zone cells the shipped plan is 0.1 to 1.1 dearer on the production score, mean 0.50. Control: the same extra descents without rounding gain 0.0000 in 20 of 20, so the missing continuation is the cause, not search effort. Single zone: 0.0000, as the code says. Re-planning does not hide all of it: credited +1.55 SEK/day of 82 (winter_typical) and +0.77 of 123 (winter_narrow), rooms 0.04 and 0.15 K warmer; winter_extreme -0.02 (the raw bill is 1.19 higher, the slab ends 0.9 K warmer relative to production). The finder's own 6 h loop shows winter_extreme dearer by 2.29 without crediting stores. Null: flat prices do not vanish, +1.45 SEK/day realised with the room 0.13 K colder and +0.09 open-loop mean, so this is a poorer descent, amplified by price, not pure price optimality. The fix must keep the original starts: replacing them loses 0.2352 (plain/flat) and 0.0953 (single zone, flat). f1's feasibility test covers power bounds only; my loops show no more than 0.001 K*h/day of extra under-temperature. D0-s1-02 meets the same cells from the start set's side.
- **V1 reproduced**: 1.068326 maximum, mean 0.566745, drop-best 0.483149; DESCEND_WITH_CONT=0: 0.000000; flat null mean 0.106220; load1 3.53, thread_factor 1.0001
- **V2 independent**: maximum 1.1289, mean 0.4983 over 12 priced two-zone cells; control 0.0000; realised +1.55, +0.77, -0.02 SEK/day priced, +1.45 flat
- **V3 reachable**: yes: every two-zone house with hot water runs _descend at shipped defaults, no stub symbol is involved
- **V3 class**: P2 (the continuation guards one of two sibling descents); P4 by its effect
- **V3 seam rule**: yes: it lists _descend and the three _multi_start_minimize call sites (run with an equivalent grep); only _descend lacks the continuation on two zones

## D0-s1-72: weaken, low

- **My number**: 1.5143
- **Metric**: ranking score of the plan shipped with two re-solved run masks minus the score with more re-solved, SEK-equivalent, clamped levels, same inputs
- **Method**: V1: f2_resolved_candidates_cap.py, then RESOLVED_CAP_PERTURB=2. V2: v2_open.py 72, 30 cells (5 prices, plain and 750 l buffer, start price 0.1, 0.5, 1.5) at caps 3, 4 and 99. Closed loop (v2_loop.py): re-planned every 30 min, days 2 and 3 of 3 scored, slab and buffer end stores credited at COP 3 and the mean price (v2_credit.py). Four cells, v2_loop.py 72.
- **Attacks and outcomes**: What does the house do wrong, how often, what stops it: the path runs only where a start has a price or the pump cannot modulate. Shipped cycling cost is 0, so the setting an on/off pump meets is a start price of 0.1, where 3 of 8 priced cells gain over 0.1 (mean 0.159, maximum 0.8315); the finder's 1.956 needs a start price of 1.5, which a user must enter or wear pricing must produce. Closed loop, stores credited: +0.34 (winter_moderate, start 1.5, one start a day fewer), +0.24 (winter_typical, 750 l, 1.5), -0.38 (the same house at 0.5, one start a day more, although the open-loop gap there is the largest, 1.5143) and +0.22 at flat prices. The realised sign is not stable and flat gains as much as priced, so money is not shown. Work: cap 99 re-solves every candidate against two; cap 3 alone closes nearly all of the gap at start prices 0.1 and 0.5, but almost none at 1.5 (0.0158 of 0.4556), so the cheap fix covers the shipped setting. D0-s1-02 is the same kind of thin coverage one stage earlier. My winter_moderate/plain cells show 0 where the finder's shows 1.956, because mine has winter_cold weather and the finder's winter_mild: the largest value rests on that one cell.
- **V1 reproduced**: 1.955966 maximum, mean 0.830552, drop-best 0.642983; RESOLVED_CAP_PERTURB=2: 0.000000; flat null mean 0.124196; load1 3.39, thread_factor 1.0001
- **V2 independent**: maximum 1.5143; mean over 8 priced cells 0.159 at start price 0.1, 0.384 at 0.5, 0.456 at 1.5; flat 0.047, 0.137, 0.050; realised -0.38 to +0.34 SEK/day, flat +0.22
- **V3 reachable**: yes, on a minority of installs: a pump that cannot duty-cycle, or a start price the user entered or wear pricing set; not at the shipped defaults of a modulating pump
- **V3 class**: P4
- **V3 seam rule**: yes: it lists the constant, its one use and both callers of _resolved_runs (run); _served_space at line 776 re-solves one plan and is not a cap seam

## D0-s1-73: verify, low

- **My number**: 7.6881
- **Metric**: ranking score of the shipped plan minus the score of the plan solved with every start clipped to its bounds, SEK-equivalent, same inputs and work budget
- **Method**: V1: f3_unclipped_pin_start_ranking.py as its header says; its perturbation and null are arms of the same run. V2: v2_pins.py, 16 random manual pin patterns (seed 7), at no budget, 75000 units (the first budget after a killed solve) and 18750 (the least budget).
- **Attacks and outcomes**: What does the house do wrong, how often, what stops it: without a work budget nothing, 0.0000 in 16 of 16, because L-BFGS-B clips and every start runs. At 75000 units one of 16 moves (+0.046). At 18750 three of 16 move: +7.69, +1.05 and -0.87 SEK, because dropped starts are chosen on distorted scores. So the finder's 'final objective delta 0.000000' holds for its seven cases at 25000 only; the fault does reach the plan, in either direction. A budget exists only after the worker was killed at its 1800 s deadline, and manual pins must be set as well, which keeps it low. The 55906 SEK is a score of an infeasible point, not money. The finder's 'dhw_pins' cases pass space_pins; the labels mislead, the numbers do not.
- **V1 reproduced**: 24 unclipped -> 0, 3 inversions -> 0, 1 top-1 swap, 55906.629266 -> 0.0; null 0; load1 3.56, thread_factor 1.0005
- **V2 independent**: +7.6881 max, 3 of 16 patterns moved at 18750 units; 1 of 16 at 75000 (+0.0461); 0 of 16 without a budget
- **V3 reachable**: yes: manual pins come from the manual plan, the budget from work.budget after a killed solve; both are needed for an effect
- **V3 class**: P2 (the guess is clipped at one seam, its sibling starts are not); the finder's P4 fits less well
- **V3 seam rule**: yes: it lists the two start builders and the one ranking seam (run); _with_continuation and h.extra_starts feed the same seam and are reached through it

## D0-s1-74: verify, medium

- **My number**: 9.28
- **Metric**: SEK/day the followed house pays under production's plans minus under plans descended on the 0.002 kW softened tariff threshold as well and re-polished on the exact one, days 2 and 3 of 3
- **Method**: V1: f4_peak_tariff_hinge.py, then PEAK_HINGE_PERTURB=0. V2: v2_open.py 74, 30 cells (5 prices, with and without hot water, tariff 25, 15 and 0) with smoothing alone, polish alone and both. Closed loop (v2_loop.py): re-planned every 30 min, days 2 and 3 of 3 scored, slab and buffer end stores credited at COP 3 and the mean price (v2_credit.py). Seven runs, v2_loop.py 74. This is the realised money the finding says was not measured.
- **Attacks and outcomes**: What does the house do wrong, how often, what stops it: with the capacity tariff on and no start price, the plan is stuck on the threshold's corner and buys heat at dear hours; re-planning does not repair it. Two-zone house without hot water, winter_cold: winter_extreme +9.32 SEK/day of 147.8 at tariff 25 and +9.28 of 128.7 at 15, the shipped 45 over 3 peaks (stores credited +10.99 and +8.73), room 0.12 to 0.14 K warmer; winter_typical +1.37 of 97.7 and +1.84 of 94.4. With hot water, winter_extreme +2.24 of 190.2. Flat null +0.58 of 89.0 (credited +0.44), a sixteenth of the extreme-price gain. The mean of the three highest hours rises by up to 0.31 kW (4.78 to 5.09, extreme, tariff 25), once per month about 8 SEK at 25 per kW, against 9 SEK every such day; at 15 it does not rise in the extreme cell. Cause: smoothing alone realises +8.35 of the 9.32, so it is not the polish that #2612 refused. Without a tariff all three arms gain 0.000 to 0.001 in 10 cells, so nothing but the tariff's corner is involved. Correction to the claim: with hot water, smoothing gains at most 0.0011 in 8 priced cells; the gain there (up to 1.61) is the exact polish, so 'matching engaged descents' alone does not fix those houses. f4 has no feasibility test; my loops show under-temperature no worse (0.009 to 0.008 and 0.026 to 0.023 K*h/day). Not high: the tariff is off by default and the large figure needs the extreme price profile; on a typical winter day it is 1.4 to 1.9 %.
- **V1 reproduced**: 2.956378 maximum, mean 0.641991, drop-best 0.311364; PEAK_HINGE_PERTURB=0: 0.000000; flat null mean 0.071014; load1 3.45, thread_factor 1.0001
- **V2 independent**: realised +9.28 (extreme, tariff 15), +9.32 (extreme, 25), +1.84 and +1.37 (typical), +2.24 (extreme with hot water), flat +0.58 SEK/day; open loop maximum 2.9564 at 25 and 2.4015 at 15, 0.0001 without a tariff
- **V3 reachable**: yes: capacity tariff enabled by the user or the grid-company catalogue, cycling cost at its default 0, a pump that can duty-cycle; tariff.marginal_price_per_kw passes 45/3 = 15 per kW
- **V3 class**: P2 (the softened threshold is given to engaged descents and not to unengaged ones); P4 by its effect
- **V3 seam rule**: yes for the smoothing: it lists _descent_pair and both tariff closures (run); it does not reach the polish step that the hot-water houses need
