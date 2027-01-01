# D0-s2, round 13: price optimality, winter cells (M4, M5, M6)

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. One finding (low), 11 non-findings. Machine: cloud container, 4 vCPU x86_64, 15 GB, Linux 6.18, Python venv-ci.

## Method

- **M4, space heating** (`race.py`): every winter grid cell solved whole by `HeatPumpOptimizer.optimize`, then twice more with
  seeds added to `_multi_start_minimize`'s candidates: six structured seeds, then the best plan so far with two block swaps at
  ftol 1e-9. Plans are ranked by production's own objective plus hot-water breach, and only an arm no worse on feasibility counts.
- **M4, hot water** (`dhwmove.py`): the seeds above cannot move the planner's hot-water schedule, so its whole steps are moved to
  cheaper steps on the planner's own walk, under its requirement, set-point, end temperature and comfort band.
- **M5**: the same two races at the flat price.
- **M6** (`mpc.py`): one re-plan from both plans' next state on all 82 space gap cells, then closed loops at 30 min and 2 h.

A gap cell has more than 0.05 SEK and 0.25 % of its bill. Both arms' end state is valued at ftol 1e-9.

## Finding

### D0-s2-01 (low, bug): Hot-water plan keeps minimum-level top-ups in the price peak that a cheaper hour could hold

In 240 of the 600 winter hot-water grid cells the shipped plan's energy costs 0.05 SEK and 0.25 % or more above the same plan with whole hot-water steps moved to cheaper hours, every requirement held; re-planned in closed loop the loss is not realised.

- Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/dhwmove.py --cells winter_extreme/winter_mild/two-zone/dhw/plain/24h` gives 1.0200 SEK of a 44.1 SEK bill; at `--price flat` it gives 0.0000.
- Grid: 240 of 600 cells, median 0.232 SEK and 1.06 % of the bill, largest 1.155 SEK; mean over all 600 cells 0.133 SEK,
  0.132 with the best dropped. 0 of 150 flat counterparts.
- Mechanism (`dhwstage.py`): The linear program places fractional charges; _apply_dhw_min_run, _repair_dhw_floor and hold_to_the_hour each raise or add a whole 0.6 kW step, and no stage afterwards removes or moves a step that a later one made unnecessary. In the cited cell the program's hot water costs 10.42 SEK (fractional, not runnable as it is), the repair's 11.85 and the shipped plan's 12.94: the repair buys step 68 at 7.4 SEK/kWh, the hold then adds step 67 at the same price, and step 68 stays.
- Not realised: 13 closed loops average -0.029 SEK at 30 min and -0.011 SEK at 2 h. No moved step lies before step 68, so the
  house re-plans before it gets there. What is wrong is the published plan and its predicted cost, hence `low`.
- dhwmove.py's own `gap_sek` also counts the breach price, so its largest values (up to 169 SEK) are fractions of a kelvin. The
  money figures above use the energy difference `dE`.

## Non-findings

- No space-heating price gap is realised in closed loop: the challenger's gain is no smaller at the flat price, so it is the refused stop-tolerance effect (#1293, #2612), not price optimality. 2 h re-plan, 1 day: winter mean +0.244 SEK (n=8, -0.312 to +0.821), flat +0.458 SEK (n=3); 30 min: winter +0.297 (n=4, -0.731 to +1.098, best dropped +0.029), flat -0.073 (n=1) (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/m6_agg.py`)
- Open loop, the space descent is near its best over the whole winter grid. 1200 cells: mean gap 0.0417 SEK with the best cell dropped (flat null 0.0317); 82 gap cells, 16 of whose flat counterparts also have one; 0 at the 6 h horizon; largest money gap 2.18 SEK (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/analyse.py`)
- The 156.6 SEK gap of winter_typical/winter_cold/single-zone/dhw/flow-setpoint-behind-valve/48h is not money: the two plans miss the tank requirement by amounts that differ by 0.04 K-steps, priced at shortfall_price, 3850 SEK per K and step here; energy differs by 0.29 SEK. gap 156.582 SEK of V 618.590, dE 0.29 SEK (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/race.py --cells winter_typical/winter_cold/single-zone/dhw/flow-setpoint-behind-valve/48h`)
- A tighter stop alone closes four of the six ablated space gaps (ftol 1e-9, no new seed). see results/ablate.log and REPORT.md: the stop, not the seed set, leaves them (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/ablate.py --cells winter_moderate/winter_cold/two-zone/dhw/valve-storage/48h,winter_narrow/winter_cold/two-zone/dhw/valve-storage/24h`)
- One re-plan at 30 min closes or reverses most space gaps. 82 gap cells: median 0.340 SEK before, 0.000 after; 40 closed, 19 reversed, 23 left open; the step-0 action differs in 27 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/m6_agg.py`)
- The hot-water gaps of D0-s2-01 are not realised in closed loop. 13 winter cells: mean -0.029 SEK at 30 min, -0.011 SEK at 2 h; no moved step lies before step 68 (17 h ahead) in any of the 240 cells (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/m6_agg.py`)
- The coordinator captures hold no gap at the four winter prices. 20 of 20 cells, largest 0.034 SEK, 0 gap cells (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/race.py --set coord`)
- The flow-setpoint-behind-valve plan leaves the minimum level where the price spread pays. 110 heating cells, 0 never above minimum; share of on-steps above it 0.904 against 0.762 at the flat price (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/plant_props.py`)
- The manual-valve-buffer plan differs from the plan with no buffer. 141 heating cells, 0 identical; median 4.66 kWh apart (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/plant_props.py`)
- Hot-water shortfalls in shipped plans are small. 168 of 600 cells carry a breach cost; at most 2.08 K summed over a plan's steps (in the cell inspected, the 55 C readiness step before a window) (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/analyse.py`)
- Removing the challenger's seeds and tolerance removes the gap (harness control). 0.0000 pct (1.72 pct with them) (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s2/race.py --perturb noseeds --cells winter_moderate/winter_cold/two-zone/dhw/wood/24h`)

Closed-loop rows are in `results/m6_loop.jsonl`. At plant error 1.25 the challenger gains 0.454 SEK (n=4) in winter and 0.632 at
flat; over two days 0.027 (n=4) and 0.408. Those loops have one flat cell each, so they support the reading, not a rate.

Ablation, V in SEK (production / race's best / tighter stop alone / best plan added as a seed), from `results/ablate.log`:
winter_moderate two-zone dhw valve-storage 48h 222.906 / 221.178 / 221.580 / 221.178; winter_extreme winter_mild two-zone dhw
plain 48h 104.041 / 102.619 / 102.619 / 102.613; winter_narrow two-zone dhw valve-storage 24h 166.834 / 165.893 / 165.893 /
165.893. On winter_moderate winter_mild two-zone no-dhw flow-setpoint-behind-valve 48h an added seed made the shipped plan worse
(88.748 against 88.537, `ablate.py` on that cell): the run-commit stage re-solves only its two best candidates.

## Coverage

Enumerator `python3 tools/audit/enumerate.py d0-grid | grep '^winter_'`, 1200 lines; 1200 examined in M4, M5 and M6.
- D0.M4: race.py over all 1200 winter cells plus the 20 winter coordinator captures, 0 errors; dhwmove.py over all 600 hot-water cells. D0-s3-02 (known open) needs negative prices and none of these profiles has one, so it was not met.
- D0.M5: Every winter cell has its flat counterpart raced (300 distinct, plus 5 coordinator nulls); dhwmove.py's null on all 150 distinct hot-water counterparts.
- D0.M6: The step-0 read and the gap are on all 1200 cells; one re-plan on all 82 space gap cells. Of the 240 hot-water gap cells all have the step-0 read, 13 a closed loop. C1-C9 are summer, shoulder and flat cells, held by D0-s3. C10: see unfinished. C11: this seat's 20 coordinator cells hold no gap, so nothing was left to mask.

## Unfinished

- D0.M6: C10, depth: the 2-day loop, the 1.25 plant-error loop and the 30 min loop of the space challenger ran on 4 winter cells and 1 flat cell each, the 2 h one-day loop on 8 winter and 3 flat cells, not on all 82 gap cells. The valve-target harness limit is removed: mpc.py executes the plan's own valve_target_schedule.
- D0.M6: Closed loops of the hot-water exchange (D0-s2-01) ran on 13 winter cells and 1 flat cell, 24 h horizon and plain plant only; the 48 h horizon and the storage plants have the open-loop number and the step-0 read.

## Harness notes

- Full re-run: `race.py --set all --shard I/4`, `chain.sh`, `chain2.sh`; about six and a half hours on four cores. The aggregators read `results/`.
- `results/loop_dhw_r*.jsonl` were written before `mpc.py` split the end-state breach from J and tightened the end solve.
- `mpc.py --mode mask` still counts the breach price in V: one cell reads 893 SEK left for that reason, so the median is quoted.

## Exposure

Round 11 D0-s2 analyse.py and D0-s3 d0s3_lib.py (harness code left in the export) were read for reuse; no earlier report or register.
