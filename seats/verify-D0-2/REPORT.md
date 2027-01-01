# verify-D0-2: the verifier's report, dimension D0, round 13

Tree 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894, 4 vCPU cloud container; four runs side by side, and every number is money, not time.

| finding | vote | severity | number |
|---|---|---|---|
| D0-s2-01 | verify | low | 1.02 |
| D0-s2-71 | weaken | low | 0.244 |
| D0-s2-72 | verify | low | 0.095656 |
| D0-s2-73 | refute | low | -4.587 |
| D0-s2-74 | weaken | low | 0.821 |

Own harnesses: `vlib.py` (my fix arms), `vopen.py` (open loop), `vloop.py` and `vloop2.py` (closed loop; the second adds the executed-day score), `v01.py`, `v73stage.py`. Logs are in `out/`.
`vloop.py`'s J includes a follow-up solve whose hot-water breach cost can swamp it (one +808 row in `out/loop74_*`); no vote rests on J.
Each closed loop is one day per cell, so single cells are noisy; the votes rest on signs across cells. `tests/ha_contract.py` was not run: the solver path has no stub symbol in it.

## D0-s2-01: verify, low

- **metric_definition**: Energy money of the shipped hot-water schedule minus after greedy drops or moves of whole steps to cheaper steps, requirement (0.05 K), end temperature (0.1 K), maximum and zone cold hours held on my own tank walk; the objective is not consulted
- **method**: Finder's dhwmove.py on the cited cell, flat, pinned and one shard; own v01.py on the cited cell, 36 distinct winter cells (45 draws) and 14 flat (15 draws); finder's mpc.py --arm dhw for the closed loop
- **reproduced**: 1.0200 SEK (flat 0.0000, --perturb pinned 0.0000); shard 0/20: 13 of 29 cells over 0.05 SEK, max 1.02 (one 48 h cell stopped by me after 20 min); flat shard 0 of 30. load1 2.03, thread_factor 1.001
- **independent_value**: 1.02 SEK on the cited cell (2 moves, no drops); 25 of 36 distinct random 24 h cells at 0.05 SEK or more, mean 0.225, 0.202 without the best cell; flat 0 of 14
- **attacks**: Household: the published plan and its predicted cost are up to 1 SEK a day dearer than needed; the bill is not, as the re-planned day changes by -0.10 SEK (the moved plan slightly worse), which the finding states itself. Grid artefact: no, holds over price, weather, zones and plants; 6 h cells show none. The finder's aggregate prints 236 objective gaps whose mean (2.18) is carried by breach-cost outliers up to 169 SEK; the 240-cell money count is the honest one. Flat null holds. My first v01 version read only the final tank temperature and overstated savings; corrected, and its numbers are not used. No twin finding names this fault.
- **reachable**: Yes: the solver modules carry no Home Assistant stub in their path (pure numpy, run in an executor). Plant and horizon limits: hot water at any non-flat price, every plant; production solves 24 h always: OptimizationConfig.horizon_hours defaults to 24.0, no config key sets it, _forecast_arrays pads to n_steps
- **class**: P4 nearest (the search after the linear program does not bracket the cheaper placement); the finder's 'new' is defensible, as the loss comes from repair stages, not seeds
- **seam_rule_enumerates**: Yes for cells: it walks the 600 winter hot-water cells (I ran 1/20 and re-aggregated the finder's saved 600 rows: 240 money cells, max 1.155). It does not list the code stages (_apply_dhw_min_run, _repair_dhw_floor, hold_to_the_hour)

## D0-s2-71: weaken, low

- **metric_definition**: Production's own 24 h objective of the EXECUTED day (money, comfort, starts, terminal credit, executed valve targets), production minus my hold fallback, planned over production's real 24 h horizon, re-planned hourly
- **method**: Finder's f1 open-6h, mpc non-flat and mpc flat; own hold fallback (vlib.py hold71) open loop on 24 non-flat and 6 flat 24 h cells (vopen.py) and in closed loops (vloop2.py)
- **reproduced**: 0.560968 SEK-eq max, 2.1472 %, pert_residual 0; mpc +7.0481, +1.2432, +1.9345, +1.1330; flat 0/4 and 0.0000. All exact. load1 3.79, thread_factor 1.0763 (money, not time)
- **independent_value**: 24 h closed loop, hourly re-plan: +0.507, +0.267, +0.249, +0.108, +0.091 SEK-eq/day (mean 0.244, 0.179 without the best; 0.08-0.80 %), bill mean 0.51 SEK/day lower; at the finder's 30 min cadence winter_extreme/winter_cold turns to -0.203. 24 h open loop: 8 of 24 cells over 0.01, max 0.690, 7 of the 8 at shoulder weather; flat 0 of 6
- **attacks**: What the house does wrong: on a shoulder or cold day it lets the store leak into the rooms before the peak, for about 0.1-0.5 SEK-eq a day, and never leaves the comfort band by it. What stops it today: with 24 h in view the first solve mostly does charge, so production proposes and adopts holds itself (12 of 24 re-plans at winter_cold). HORIZON, decisive: the headline 0.56 and the whole +7.05/+5.26 % evidence are taken at 6 h; production solves 24 h always: OptimizationConfig.horizon_hours defaults to 24.0, no config key sets it, _forecast_arrays pads to n_steps. My loop at 6 h also gives +4.68, so the size is the horizon's, not my method's. At 24 h all winter_cold and all but one winter_mild open-loop cells read 0. Flat null holds. 'Nor where the plan never charges' is a documented, tested refusal (tests/features.py), a deliberate heuristic that is too strict rather than a slip. Not the same fault as 72, 73 or 74.
- **reachable**: Yes: the solver modules carry no Home Assistant stub in their path (pure numpy, run in an executor). Plant and horizon limits: needs smart_write with a write entity, a real buffer store and start_price > 0 (flow set-point install whose levels are clamped, or a cycling cost); the 6 h horizon is not reachable
- **class**: P4
- **seam_rule_enumerates**: No: it names the harness, whose default run is the unreachable 6 h grid (75 cells). The one code seam is the single call in optimize()

## D0-s2-72: verify, low

- **metric_definition**: value(production plan) minus value(plan with my arm), my arm offering _run_plans the plan with all sub-floor free runs removed and with the smallest alone removed; one whole optimize() each
- **method**: Finder's f2 quick and the 20-cell open run; own vlib.py zero72 in vopen.py, vloop.py and vloop2.py
- **reproduced**: 0.096120 SEK-eq max (0.3465 %); 0.095656 (0.5609 %), 0.077072; 3 of 16 non-flat over 0.01; flat 0 of 4 (max 0.007287); pert_residual 0. load1 3.94, thread_factor 1.0000
- **independent_value**: 0.095656 SEK-eq on winter_typical/shoulder/single-zone (0.5609 %, bill 4.99 to 4.68, starts 2 to 1); closed loop, executed-day objective: 0.000 there and -0.036 on winter_extreme/winter_cold/two-zone
- **attacks**: Household: nothing measurable. The published plan carries one needless short run, and re-planning removes the gain (0.000 and -0.036 SEK-eq/day), so only the plan is wrong, never the bill. Rare: 3 of 16 cells, and dropping the best leaves two of similar size. Flat null holds. Same candidate stage as 73 but another function and another fault.
- **reachable**: Yes: the solver modules carry no Home Assistant stub in their path (pure numpy, run in an executor). Plant and horizon limits: only engaged installs (start_price > 0), here the flow set-point plant; production solves 24 h always: OptimizationConfig.horizon_hours defaults to 24.0, no config key sets it, _forecast_arrays pads to n_steps
- **class**: P4
- **seam_rule_enumerates**: Partly: it names the harness, whose default grid is 80 cells of the two plants that can be engaged; I ran the 20 cited ones. It does not list code seams

## D0-s2-73: refute, low

- **metric_definition**: Sum over the harness's own 24 non-flat cells of objective(production) minus objective(headroom freed); beside it stage_gain, the same difference for _resolved_runs alone on identical candidates, hot water and scope
- **method**: Finder's f3 --quick and its full 30-cell default grid, which the finding does not report; own vlib.py free73 open loop and closed loop; own v73stage.py isolating the stage
- **reproduced**: 0.040478 SEK-eq (0.0304 %, step 0 +6.0 kW, dhw_same false), flat 0.012100; exact. Full grid, finder's own harness: 3 non-flat gains over 0.01 (max 0.059), 5 losses (worst -2.741 = -2.26 %), sum -4.587, -1.847 without the worst. load1 3.74, thread_factor 1.0002
- **independent_value**: Stage alone, cited cell: 8 calls, best gain 0.0002 SEK-eq. All 30 cells: 108 calls, 15 gains and 25 losses over 0.001, largest gain 0.213, largest loss -1.442. Closed loop, executed-day objective: -0.020 on the cited cell, -0.159 flat
- **attacks**: The code reading is right: _run_bounds does not look at the hot water beside the plan, unlike _run_plans. The claim that this costs money is not. On the cited cell the pin itself costs at most 0.0002 SEK-eq; the 0.0405 appears because the changed stage sends the solve to another hot-water plan (dhw_same false). On the finder's own grid freeing the pin raises the objective by 4.59 in sum. Household: nothing it would notice, and the proposed fix as written would make some plans up to 2.26 % worse. The null control fires, as the finding says. I did not re-run m6_masking_10 (the 0.0853 fixed-hot-water polish). For the judge: flat/winter_cold/two-zone does show a stage gain of 0.096.
- **reachable**: Yes: the solver modules carry no Home Assistant stub in their path (pure numpy, run in an executor). Plant and horizon limits: only engaged installs with hot water, here the flow set-point plant; production solves 24 h always: OptimizationConfig.horizon_hours defaults to 24.0, no config key sets it, _forecast_arrays pads to n_steps
- **class**: P2 by its shape (sibling predicates), without the consequence claimed
- **seam_rule_enumerates**: Yes for cells (run in full, 30 cells), and that run contradicts the claim; the code seams are the two predicates named

## D0-s2-74: weaken, low

- **metric_definition**: Production's own 24 h objective of the EXECUTED day, production minus an arm whose hot-water space multi-start also gets its two best starts moved over smoothed comfort corners beside its own starts; hourly re-plan
- **method**: Finder's f4 on wood and on plain,valve-storage; own vlib.py cont74 open loop on 16 non-flat and 4 flat cells and in 10 closed loops (vloop2.py)
- **reproduced**: 1.410879 SEK-eq (0.9649 %), 0.718034, flat wood 0.521024; 0.351355, 0.674559, 0.335510, 0.278646, flat plain -0.045258, flat valve-storage 0.121453; pert_residual 0. All exact. load1 3.84, thread_factor 1.0001
- **independent_value**: Closed loop: 6 of 7 non-flat cells gain, mean 0.821 SEK-eq/day, 0.382 without the best (range -0.324 to 3.459); bill mean 0.38 SEK/day lower; flat +0.094, +0.104, +1.064. Open loop: 11 of 16 over 0.01, max 1.307 (1.44 %), mean 0.255, 0.184 without the best
- **attacks**: The strongest of the twin's four: it is realised after re-planning. Household: a two-zone house with hot water pays or discomforts itself about 0.4 SEK-eq a day too much in cold weather, with no band breach; nothing stops it today. Medium is not earned: under 0.5 % without the best cell, two cells' bills RISE (-0.76, -2.33 SEK/day), and the cited maximum itself raises the plan's bill from 77.85 to 82.54 SEK while lowering the objective. NULL FAILS: it survives flat prices (up to +1.06), so it is solver search quality, not price optimality. The finder's fix replaces the starts and loses 0.045 on flat/plain; keeping the original starts beside them, as my arm does, has no open-loop loss. The harness header's command does not run (--mode does not exist); the finding's evidence command does.
- **reachable**: Yes: the solver modules carry no Home Assistant stub in their path (pure numpy, run in an executor). Plant and horizon limits: every two-zone install with hot water and no zone groups (two_zone_mode auto with any floor key), all five plants; mainly cold weather, nothing at shoulder; production solves 24 h always: OptimizationConfig.horizon_hours defaults to 24.0, no config key sets it, _forecast_arrays pads to n_steps
- **class**: P2 (the continuation is present in _solve_space_only and missing in _descend); its effect is P4's
- **seam_rule_enumerates**: Partly: its default grid is winter_cold only and leaves out valve-storage, one of its own cited plants. The code seams are two, and the finding names both
