# D0-s1 report, audit round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Steps D0.M1, D0.M2, D0.M3 over `enumerate.py d0-grid` (2400 cells, 2400 examined).

## Method

`race.py` captures each solve at `_multi_start_minimize` and re-runs `optimize()` with nine extra starts; it also polishes the shipped seam plan and, on 6 h cells, runs differential evolution. `dhw_dp.py` bounds the hot-water schedule with a dynamic program on the production tank walk. Scores are production's own (`_better_objective`). A challenger counts only at feasibility parity.

Plant levels are built from `tests/golden.py` configs (`cells.py`). `flow-setpoint-behind-valve` differs from `valve-storage` only in how the pump is commanded, and its plans came out the same.

## Findings

### D0-s1-01 (medium): Hot-water plan rounds LP trickles up to the pump's least block; dearer than an equal-comfort plan

The shipped hot-water schedule costs more than another schedule on the same tank walk that keeps every floor, the ceiling, the end temperature, the least block and the pump limit: 1.25 SEK of a 39.3 SEK plan in winter_extreme/winter_mild/single-zone/dhw/plain/24h, mean 0.28 SEK over 393 24 h cells. The same step also leaves 309 of 1200 hot-water cells short of their requirement; 309 of the 309 re-solved have a plan that meets all of it, and in 301 that plan is also cheaper.

- Mechanism: `_plan_dhw_min_cost` solves a linear program with no least block and spreads window heat as 0.3-0.6 kW trickles; `_apply_dhw_min_run` raises every weak step to the least block, tested against the ceiling only, not price or need; the greedy and floor repairs then add blocks (in the evidence cell 0.6 kW at 16:45 and 17:00 at 7.40 SEK/kWh). No later pass removes a block the floors no longer need, or merges trickles into fewer, cheaper blocks.
- Evidence: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/dhw_dp.py --out $(mktemp -d) --cells winter_extreme/winter_mild/single-zone/dhw/plain/24h,flat/winter_mild/single-zone/dhw/plain/24h` gives 1.2489 SEK per 24 h plan
- Perturbation: --floor-power 0.17 (heat_pump_min_power 1.0 -> 0.17 kW, so the least block nears zero); 2.0 kW raises it to 4.90; observed 0.0514
- Null: 0.2118. Does not vanish at flat prices: that part is energy bought by rounding, not price. The price-driven excess over the flat twin, mean per 24 h plan: winter_extreme +0.88, winter_typical +0.20, winter_moderate +0.10, winter_narrow +0.02, shoulder -0.02, summer_typical -0.08, summer_negative -0.09 SEK.
- Leave-one-out: {'cells': 393, 'min': -0.4005, 'max': 1.5084, 'drop_most_favourable': 0.2795}
- Fix scope: dhw_planner.py: give the seed the least block (a small DP or the existing store program without a start price), or prune and merge blocks after the repairs while the floors hold.

### D0-s1-02 (low): Space multi-start misses the best basin on some storage and two-zone cells; no single start closes them

Nine extra starts at `_multi_start_minimize` give a lower production score by more than 0.1 in 17 of 800 24 h cells (largest 0.83, 0.5 % of its score) and 39 of 800 48 h cells (largest 2.11 of 8.16). Re-planned every 30 min, the two largest 48 h gaps realise under 0.01 SEK/day, so this is plan quality, not shown to be money.

- Mechanism: The descent is multi-modal in total energy. Which start closes the gap differs by cell (raw_seed/): 0.1x, 0.6x or 1.5x price-ranked, a level plan, or steps under a price quantile; so this is a coverage gap, not one missing seed. The shipped horizon default is 24 h (OptimizationConfig.horizon_hours); the 48 h figures are grid cells, not the default product.
- Evidence: `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/race.py --out $(mktemp -d) --cells winter_narrow/winter_cold/two-zone/dhw/valve-storage/24h,flat/winter_cold/two-zone/dhw/valve-storage/24h` gives 0.8296 production ranking score
- Perturbation: --drop-seeds (production's candidate list cut to its first start); observed 3.6604
- Null: 0.0. The flat twin of the evidence cell is 0. Over the grid 1 of 100 flat 24 h cells still exceed 0.1, so part of the effect is descent quality, not price.
- Leave-one-out: {'cells': 800, 'min': -0.0106, 'max': 0.8296, 'drop_most_favourable': 0.00886}
- Fix scope: optimizer.py start sets: consider a level start and a 0.1x price-ranked start on two-zone hot-water days, weighed against the added descents. Resembles D0-s3-02 but the better plan here is not the all-off one.

#### Realised money for D0-s1-01 (`dhw_loop.py`, re-planned every 30 min, day 2 scored)

The hot-water bill falls in all 16 days at a 1 kW pump minimum (0.00 to 0.60 SEK/day; flat price 0.20 and 0.15) and in 16 of 16 at 2 kW (0.02 to 2.68). Re-planning therefore masks much of the plan gap (1.25 becomes 0.60 in the evidence cell). The whole bill, also printed, is not quoted: the two arms end with different heat in the house, and that moves it by several SEK in both directions.

#### Avoidable hot-water shortfall (`dhw_dp.py --close-shortfall`, raw_strict/)

309 cells ship a tank under its requirement, by at most 1.93 K summed over the plan, typically just under the 55 C ready target. With the full requirement as the floor the DP meets it in 309 of 309 cells. It shares the mechanism: on winter_extreme/summer_cool/single-zone/dhw/plain/48h the shortfall is 0.40 K at a 1 kW pump minimum and 0 at 0.17 kW. The amount is small for comfort; production prices it in the thousands.

#### Realised money for D0-s1-02 (`space_loop.py`, 48 h cells)

flat/summer_cool/two-zone/no-dhw/valve-storage/48h: +0.026 SEK/day; summer_negative/summer_cool/single-zone/no-dhw/valve-storage/48h: +0.000 SEK/day; summer_negative/summer_cool/two-zone/no-dhw/valve-storage/24h: -0.000 SEK/day; summer_negative/summer_cool/two-zone/no-dhw/valve-storage/48h: +0.003 SEK/day; summer_negative/summer_cool/two-zone/no-dhw/wood/48h: +0.007 SEK/day.

Re-planning masks the gap on the storage cells followed. The winter 24 h hot-water cells, where the evidence cell lies, were not followed in closed loop. A sixth loop (summer_negative/summer_cool/two-zone/no-dhw/manual-valve-buffer/48h) was cut by the background time limit and is not reported.

## Non-findings

- Differential evolution (60 members, 300 generations) finds nothing better than the shipped seam plan on any 6 h cell: 0 of 800 cells over 0.01; largest gain 0.0050. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/race.py --shard 0/4 --out DIR --filter /6h`
- Extra starts do not improve 6 h cells: max gap 0.0178 over 800 cells. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/race.py --shard 0/4 --out DIR --filter /6h`
- Every production solve in the grid ends optimal; no plan exceeds the pump maximum or falls more than 0.01 K h under the comfort floor: 2400/2400 optimal, max draw 6.000 kW, floor breaches 0. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/race.py --shard 0/4 --out DIR`
- A tighter stop (ftol 1e-11, eps 1e-5) from the shipped seam plan rarely pays, consistent with #1293/#2612; plan score only, no closed loop run: over 0.1 in 24 of 2400 cells, max 0.709. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/race.py --shard 0/4 --out DIR`
- Manual pins and the power bound hold in production and challenger plans (32 cells): 0 breaches each; 87 with pin bounds removed (--no-bounds). `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/pins.py`
- The priced hot-water shortfall never makes `_lowest_arm` ship an arm with a higher space objective (24 h cells with a shipped shortfall). The --unpriced control also gives 0, so this shows no case, not sensitivity: 0 of 70 cells. `PYTHONPATH=tests/hastub $HOME/venv-ci/bin/python3 dev/audit/rounds/round13/D0/s1/arm_rank.py 24h`

## Coverage

- D0.M1: examined 2400 of 2400. 2400 of 2400 cells raced (raw/). Known open D0-s3-02 was met on negative-price storage cells but not re-measured. Every outer _multi_start_minimize call recorded with objective, candidates, bounds, args and result (race.py Seam).
- D0.M2: examined 2400 of 2400. 2400 of 2400 cells raced (raw/). Known open D0-s3-02 was met on negative-price storage cells but not re-measured. Arms: nine extra starts, tight polish, DE on 6 h cells, and a hot-water DP on all 1200 dhw cells (43 of them found no DP plan inside parity, so are unbounded for hot water by that run; the start race still covers them).
- D0.M3: examined 2400 of 2400. 2400 of 2400 cells raced (raw/). Known open D0-s3-02 was met on negative-price storage cells but not re-measured. Comfort K h, hot-water shortfall, power and seam bounds compared for every challenger; pins on 32 extra cells (pins.py), since the grid carries none.

## Harnesses

- `dev/audit/rounds/round13/D0/s1/cells.py`
- `dev/audit/rounds/round13/D0/s1/race.py`
- `dev/audit/rounds/round13/D0/s1/dhw_dp.py`
- `dev/audit/rounds/round13/D0/s1/dhw_loop.py`
- `dev/audit/rounds/round13/D0/s1/space_loop.py`
- `dev/audit/rounds/round13/D0/s1/which_seed.py`
- `dev/audit/rounds/round13/D0/s1/arm_rank.py`
- `dev/audit/rounds/round13/D0/s1/pins.py`
- `dev/audit/rounds/round13/D0/s1/summary.py`
- `dev/audit/rounds/round13/D0/s1/build_report.py`

## Not finished

0 grid cells.

## Exposure

None: no GitHub, no earlier findings read beyond the id list in the task.
