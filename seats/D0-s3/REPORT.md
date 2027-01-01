# D0-s3, round 13: price optimality

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. One finding, 10 non-findings.

## Method

Every cell is solved by production's `HeatPumpOptimizer.optimize`, its calls captured at `_multi_start_minimize` and `_commit_runs`.

- `race.py` (M4, M5) descends from structured, all-off and differential-evolution starts on the captured objective, commits each result as production does, and keeps only plans no further outside the comfort bounds.
- `loop.py` (M6) follows the plan on the plant for one or two days. `realised` is the executed bill plus the refill price of heat the arm ends short of production.
- `decomp.py` (M7) repeats the hot-water/space pass, moves single hot-water steps and switches the terminal credit off.
- `minrun.py` is the finding's harness.
- `tools/audit/regret_oracle.py` and `oracle.py` (M8) price the executed day against the cheapest admitted rearrangement of it.

The round 11 builder library did not run at this baseline: its patch lacked `free_batch`, and `optimize()` then publishes its fallback plan. The copy here passes it and refuses a solve with no captured call.

## Finding

### D0-s3-01 (low): Hot-water repair stages leave redundant charging steps in the plan, some at the peak price

On the 29 priced price-by-weather cells at single-zone/dhw/plain/24h whose plan holds its requirement, moving single charging steps lowers the hot-water bill by 5.08 SEK/day (2.9 %) at an objective no higher and a tank held to the same tolerance; at flat prices the same moves save 0.

The last stages of `_build_dhw_requirements` each add charge for a shortfall in turn: `_repair_dhw_floor` places a run-floor block, then `hold_to_the_hour` inside `ship_charges` adds a block at the missed step, and nothing afterwards takes back a step the later block made unnecessary. At winter_extreme/winter_mild the plan keeps 0.6 kW at step 68 (17:00, the peak price) beside the step 67 block that already holds the window. Re-planning every 30 min hides most of it.

| arm | surplus, SEK/day over 29 priced cells |
|---|---|
| production | 5.08 |
| `--prune` (perturbation) | 1.66 |
| flat null (4 cells) | 0.00 |
| production, best cell dropped | 3.81 |

4 flat cells. Closed loop, one day, 14 priced and 2 flat cells (loop.py, arm `moved`): saves 0.90 SEK of a 161 SEK bill at a 30 min re-plan and 1.23 SEK at 2 h; flat 0.00 and 0.00. Winter cells realise nothing: the redundant step lies past the next re-plan, which does not plan it. That bound is why the severity is low.

Fix scope: One pass after the last stage that adds charge, dearest step first, dropping a step whose removal leaves the requirement held to the planner's tolerance; whole charges where runs are planned.

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D0.M4 | 1200 | 1200 | none |
| D0.M5 | 1200 | 1200 | none |
| D0.M6 | 83 | 83 | none |
| D0.M7 | 2400 | 2400 | none |
| D0.M8 | 2401 | 1482 | */*/single-zone/dhw/flow-setpoint-behind-valve/24h (17 cells); */*/single-zone/dhw/flow-setpoint-behind-valve/48h (40 cells); */*/single-zone/dhw/manual-valve-buffer/24h (17 cells); */*/single-zone/dhw/manual-valve-buffer/48h (40 cells); */*/single-zone/dhw/valve-storage/24h (17 cells); */*/single-zone/dhw/valve-storage/48h (40 cells); */*/single-zone/dhw/wood/24h (17 cells); */*/single-zone/dhw/wood/48h (40 cells); */*/single-zone/no-dhw/flow-setpoint-behind-valve/24h (17 cells); */*/single-zone/no-dhw/flow-setpoint-behind-valve/48h (40 cells); */*/single-zone/no-dhw/manual-valve-buffer/24h (17 cells); */*/single-zone/no-dhw/manual-valve-buffer/48h (40 cells); */*/single-zone/no-dhw/valve-storage/24h (17 cells); */*/single-zone/no-dhw/valve-storage/48h (40 cells); */*/single-zone/no-dhw/wood/24h (17 cells); */*/single-zone/no-dhw/wood/48h (40 cells); */*/two-zone/dhw/flow-setpoint-behind-valve/24h (17 cells); */*/two-zone/dhw/flow-setpoint-behind-valve/48h (40 cells); */*/two-zone/dhw/manual-valve-buffer/24h (18 cells); */*/two-zone/dhw/manual-valve-buffer/48h (40 cells); */*/two-zone/dhw/valve-storage/24h (17 cells); */*/two-zone/dhw/valve-storage/48h (40 cells); */*/two-zone/dhw/wood/24h (18 cells); */*/two-zone/dhw/wood/48h (40 cells); */*/two-zone/no-dhw/flow-setpoint-behind-valve/24h (18 cells); */*/two-zone/no-dhw/flow-setpoint-behind-valve/48h (40 cells); */*/two-zone/no-dhw/manual-valve-buffer/24h (18 cells); */*/two-zone/no-dhw/manual-valve-buffer/48h (40 cells); */*/two-zone/no-dhw/valve-storage/24h (18 cells); */*/two-zone/no-dhw/valve-storage/48h (40 cells); */*/two-zone/no-dhw/wood/24h (18 cells); */*/two-zone/no-dhw/wood/48h (40 cells); install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7 |

Redispatched: C14 examined, C15 examined, C1 examined, C2 examined, C3 examined, C4 examined, C5 examined, C6 examined, C7 examined, C8 examined, C9 examined, C10 not_reached, C11 examined, C16 examined, C17 examined, C12 not_reached, C13 not_reached, C18 not_reached.

## Non-findings

- The space solver is within 0.1 % of the best feasible challenger on all but 64 of 1,224 cells (59 grid, 5 coordinator): gap sum 13.56 objective units; 3 cells above 20 % (summer_negative/summer_cool/two-zone at 48 h), 1.8-2.0 units each, where the cheapest-hours starts at 0.5x-1.5x the shipped energy reach a basin production's starts miss. Cut to one start, the harness's gap on 20 cells goes 0.005 -> 0.349 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/race.py`)
- Those plan gaps are not realised: re-planning reaches the same money: 83 loops, production 1292.2 SEK, challenger saves +3.32 SEK, of it +1.66 in flat-price cells. The three largest plan gaps over 2 days at 30 min: +0.00, +0.01, -0.01 SEK (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/loop.py --cells dev/audit/rounds/round13/D0/s3/results/gap_cells.txt`)
- Nor on a house 25 % leakier than the model: 54 loops, production 1216.2 SEK, challenger saves -0.55 SEK, of it -0.17 in flat-price cells (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/loop.py --cells dev/audit/rounds/round13/D0/s3/results/gap_cells.txt --replan 120 --plant-error 1.25 --arms prod,aug`)
- Nor over 2-day loops: not run (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/loop.py --cells dev/audit/rounds/round13/D0/s3/results/gap_cells.txt --days 2 --replan 120 --arms prod,aug`)
- known open D0-s3-02 does not reproduce in these cells: the all-off plan never beats the shipped one: 0 of 1,224 cells; `_lower_bound_start` is in the start set at the baseline (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/race.py`)
- One hot-water/space pass is enough: repeating `_co_optimize` to its fixed point moves 7 of 800 cells that plan hot water; in closed loop: 7 loops, production 132.3 SEK, challenger saves -0.55 SEK, of it +0.00 in flat-price cells (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/decomp.py`)
- The terminal credit does what its docstring says: cells whose room ends up under its floor without -> with the credit: 24 h 256 -> 43, 48 h 261 -> 71, 6 h 32 -> 0 of 800 each; the coldest zone ends 0.97 K warmer at 24 h (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/decomp.py`)
- A plan that misses its own hot-water requirement still holds the delivery floor: 284 of 800 plans carry a priced shortfall (`dhw_breach_cost` > 0); the lowest in-window tank over all of them is 44.95 degC against a 45 degC floor and 0.05 K tolerance (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/decomp.py`)
- Suspect refuted for D0-s3-01: raising weak steps to the run floor is not the main cause: share of the hot-water bill 2.93 % -> 2.33 % with no step raised by `_apply_dhw_min_run` (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/minrun.py --no-raise`)
- Same-information regret is small and zero at flat prices: plant flow-setpoint-behind-valve n=251 C_real=3222.9 regret=1.528 (0.05%) drop1=1.018 max=0.511 n>1%=6 max_model_gap=0.0000; plant manual-valve-buffer n=250 C_real=3355.1 regret=1.135 (0.03%) drop1=0.841 max=0.295 n>1%=9 max_model_gap=0.0000; plant plain n=480 C_real=8426.2 regret=24.867 (0.29%) drop1=22.255 max=2.612 n>1%=39 max_model_gap=0.0000; plant valve-storage n=251 C_real=3245.2 regret=2.108 (0.06%) drop1=1.603 max=0.505 n>1%=7 max_model_gap=0.0000; plant wood n=250 C_real=2856.1 regret=1.931 (0.07%) drop1=1.390 max=0.541 n>1%=4 max_model_gap=0.0000; price flat n=220 C_real=5447.4 regret=0.000 (0.00%) drop1=0.000 max=0.000 n>1%=0 max_model_gap=0.0000 (`python3 -I tools/audit/regret_oracle.py grid --plane all --cells <plain cells>; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D0/s3/oracle.py; python3 dev/audit/rounds/round13/D0/s3/oracle_sum.py`)

## Unfinished

- D0.M8: C12, C13: the oracle for install-1 2026-10-14; `regret_oracle.py installs` prints 'not read: no --bundle for install-1' because the household's bundle is not tracked. Needs the bundle file, not more time.
- D0.M8: The same-information oracle on 918 grid cells: */*/single-zone/dhw/flow-setpoint-behind-valve/24h (17 cells); */*/single-zone/dhw/flow-setpoint-behind-valve/48h (40 cells); */*/single-zone/dhw/manual-valve-buffer/24h (17 cells); */*/single-zone/dhw/manual-valve-buffer/48h (40 cells); */*/single-zone/dhw/valve-storage/24h (17 cells); */*/single-zone/dhw/valve-storage/48h (40 cells); */*/single-zone/dhw/wood/24h (17 cells); */*/single-zone/dhw/wood/48h (40 cells); */*/single-zone/no-dhw/flow-setpoint-behind-valve/24h (17 cells); */*/single-zone/no-dhw/flow-setpoint-behind-valve/48h (40 cells); */*/single-zone/no-dhw/manual-valve-buffer/24h (17 cells); */*/single-zone/no-dhw/manual-valve-buffer/48h (40 cells); */*/single-zone/no-dhw/valve-storage/24h (17 cells); */*/single-zone/no-dhw/valve-storage/48h (40 cells); */*/single-zone/no-dhw/wood/24h (17 cells); */*/single-zone/no-dhw/wood/48h (40 cells); */*/two-zone/dhw/flow-setpoint-behind-valve/24h (17 cells); */*/two-zone/dhw/flow-setpoint-behind-valve/48h (40 cells); */*/two-zone/dhw/manual-valve-buffer/24h (18 cells); */*/two-zone/dhw/manual-valve-buffer/48h (40 cells); */*/two-zone/dhw/valve-storage/24h (17 cells); */*/two-zone/dhw/valve-storage/48h (40 cells); */*/two-zone/dhw/wood/24h (18 cells); */*/two-zone/dhw/wood/48h (40 cells); */*/two-zone/no-dhw/flow-setpoint-behind-valve/24h (18 cells); */*/two-zone/no-dhw/flow-setpoint-behind-valve/48h (40 cells); */*/two-zone/no-dhw/manual-valve-buffer/24h (18 cells); */*/two-zone/no-dhw/manual-valve-buffer/48h (40 cells); */*/two-zone/no-dhw/valve-storage/24h (18 cells); */*/two-zone/no-dhw/valve-storage/48h (40 cells); */*/two-zone/no-dhw/wood/24h (18 cells); */*/two-zone/no-dhw/wood/48h (40 cells)
- D0.M6: C10: 2-day loops done on 0 and 1.25 plant-error loops on 54 of 83 closed-loop cells

## Harnesses

- `dev/audit/rounds/round13/D0/s3/race.py`
- `dev/audit/rounds/round13/D0/s3/loop.py`
- `dev/audit/rounds/round13/D0/s3/decomp.py`
- `dev/audit/rounds/round13/D0/s3/minrun.py`
- `dev/audit/rounds/round13/D0/s3/oracle.py`

`summarise.py`, `decomp_sum.py`, `dhwsum.py` and `oracle_sum.py` print the tables from `results/`; `d0s3_lib.py` holds the builders.

## Exposure

dev/audit/rounds/round11/D0/s3/d0s3_lib.py (builders, copied and repaired) and dev/audit/config/bugclasses.json (class ids) name earlier findings by id; no earlier report was opened.
