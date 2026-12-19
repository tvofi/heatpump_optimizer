STATUS: FINAL

# D0 price optimality — finder slice 3 of 3 (seat D0-s3), 18:28Z

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Harnesses run from the tree root with
`PYTHONPATH=tests/hastub`, thread-pinned (OMP/OPENBLAS=1). They are copied under `harness/` (written at the baseline to
`dev/audit/rounds/r12pre/D0/k3/`, adapted from the in-tree round-11 D0-s3 builders: `simulate_trajectory_with_dhw`'s
`start_hour` became `step_hours` at this baseline). Box: 4 cores, one seat; CPU numbers provisional, counts final.

## Slice
`python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D0-s3` (scopes.json `D0.seats` index 2 = s3):
- M4+M5+M6 on prices summer_typical, summer_negative, shoulder, flat;
- M7+M8 on every price.

## Coverage
| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M4 race (+M5 flat null) | `python3 dev/audit/rounds/r12pre/D0/k3/race.py --list` (= `enumerate.py d0-grid` lines with the 4 prices, 1200, + 5 golden coordinator captures x 4 prices) | 1220 | 1220 | 0 |
| M5 flat null | same, `grep -E '^flat/|/flat$'` | 305 | 305 | 0 |
| M6 step-0 test | every M4 gap cell (gap > 1e-4) | 395 | same (race records `step0_differs` per gap cell) | 0 |
| M6 receding-horizon loop | gap cells with rel gap > 0.1 % or step-0 differing (`loop_cells_b1/b2.txt`) | 157 | 25 | 132 (`harness/M6_not_reached.txt`; reason: ~2-25 CPU-min per cell) |
| M7 decomposition + terminal credit, M8 open-loop oracle | `python3 tools/audit/enumerate.py d0-grid` | 2400 | 1225 (random order, seed 11) | 1175 (`harness/M7M8_not_reached.txt`; reason: time, ~10 CPU-s/cell) |
| M7 terminal-credit claim (fixed list) | `terminal_cells.txt` (5 per price where the credit moves tail energy > 0.1 kWh) | 40 | 40 (x3 arms) | 0 |
| M8 same-information oracle (canonical) | `python3 -I tools/audit/regret_oracle.py grid` (plane price-weather) | 40 | 40 (x2 plant-error arms) | 0 |
| M8 install-days | `python3 tools/audit/enumerate.py d15-installs` | 1 | 0 | 1 (`regret_oracle.py installs`: "not read: no --bundle for install-1" — the bundle file is not in the tree; C_same is NO-READ per install-day by design) |

## Findings: 1 (findings.jsonl)
- `D0-k3-1` (low, hygiene): `_terminal_cost` docstring claims dropping the credit breaches the comfort floor at the tail; 0/40 (and 0 in the grid sweep) — moves to 1/40 only with comfort_weight x0.01.
Security/privacy (DX0) matters: 0.

## Non-findings (with numbers)
- **M4/M5 race — gaps are not price optimality.** 395/1220 cells have a challenger gap > 1e-4 objective units; mean relative
  gap per price: summer_typical 0.032 %, summer_negative 0.060 %, shoulder 0.031 %, **flat 0.101 %** (drop-most-favourable:
  0.025 / 0.024 / 0.028 / 0.087 %). Paired with each cell's flat twin, mean(price) - mean(flat) is negative for all three
  priced profiles (-0.074 / -0.044 / -0.070 pp). The gap is larger at flat prices: a budget/basin effect on the non-price terms
  (comfort pull, cycling), concentrated in the flow-setpoint-behind-valve plant (flat mean 0.167 %), not price optimality.
  Summed over gap cells the best challengers spend MORE energy money than production at summer_negative (-7.5 SEK), shoulder
  (-8.7) and flat (-9.5); +3.6 SEK over 79 summer_typical cells (8.97 SEK mean day). Largest relative gap 10.96 % is 0.034
  objective units on a 0.31-unit objective (summer_negative/shoulder/single-zone/no-dhw/plain/24h).
  Coordinator captures: max 0.82 % (coord_all_features/summer_typical).
- **M6.** Of the gap cells, step-0 differs in 8 / 8 / 10 / 32 (summer_typical / summer_negative / shoulder / flat).
  Receding-horizon loop (2-hourly re-plan, 24 h, plant == model, `same` arm): non-flat n=11 realised_gap>1e-3: 5, <-1e-3: 1, mean=0.1299, drop-most-favourable mean=0.0493, range [-0.0015, 0.9353]; flat null n=14 realised_gap>1e-3: 3, <-1e-3: 8, mean=-0.0503, drop-most-favourable mean=-0.0998, range [-0.8166, 0.5935].
  Perturbation `--perturb no_seeds` on summer_negative/summer_cool/two-zone/dhw/wood/6h: realised gap 0.2808 -> 0.0000.
  That cell's 0.28 units is 0.21 SEK on a 2.49 SEK day (brief: not a finding at that bill).
- **M7a decomposition.** Iterating `_co_optimize` to a fixed point lowers the objective in 1 of the DHW cells examined
  (shoulder/winter_cold/two-zone/dhw/wood/48h: 0.138 of 138.7, 0.10 %, energy cost +0.13 SEK); 0 elsewhere.
- **M7b terminal credit.** Removing it lowers tail energy in most moved cells (the coasting half of the docstring holds).
- **M8 canonical oracle** (`regret_oracle.py grid`, 40 cells): plant-error 1.2 mean regret 0.1012 SEK (2se 0.1067);
  plant-error 1.0 mean 0.0384 (2se 0.0432) — neither above two standard errors. At plant-error 1.0 every flat cell reads 0
  (null holds); the 4 non-zero cells (summer_negative/winter_cold 0.18, summer_negative/winter_mild 0.76,
  summer_typical/winter_cold 0.30, summer_typical/winter_mild 0.29 SEK) are won by `greedy`/`perturbed`, scored on energy
  money only, not on the production objective (comfort pull) — the brief's own rule bars reading them as cheaper.
- decomp_oracle's open-loop M8 column (plan on the plant with pull zeroed) is not a lower bound (regret often negative:
  the oracle plan on the leakier plant ends warmer and costs more); reported in stats only, no verdict drawn.

## Leads (not findings, out of slice/dimension)
- **Unresolved M6 cell (open at the deadline).** `shoulder/winter_cold/two-zone/dhw/plain/48h`, loop `same` arm (plant ==
  model): realised gap 0.9353 objective units on J 67.71 (1.4 %), energy 59.727 -> 58.753 SEK (-0.97 SEK, 1.6 %) with D0.M2's
  structured seeds added; `mis` arm 16.38. Not a finding: one cell, its own flat twin (`flat/winter_cold/two-zone/dhw/plain/48h`)
  was not run (a 48 h loop exceeds the remaining window), and the nearest flat cell run (`flat/winter_cold/two-zone/dhw/plain/24h`)
  swings -0.82 (`same`) / +20.84 (`mis`), so the loop is not yet shown to be quiet in this family. Next round, first work:
  `loop.py --every 8 --cells` that cell, its flat twin, and >= 4 more `*/winter_cold/two-zone/dhw/*/48h` cells, leave-one-out.
- Production plans made on a model 20 %/15 % off breach the comfort floor on the plant in a share of cells
  (decomp_oracle `prod_breach_on_plant`, see stats) — model-error/robustness (D1/D2), not price optimality.

## Interim tallies (stats.py)
```
RACE examined=1220 ok=1220 errors=0
  summer_typical: n=305 gap>0.0001=81 rel>1%=4 step0_differs=8 mean_rel=0.00032 drop_max_mean_rel=0.00025 max_rel=0.0216 arms={'warm': 56, 'seeds': 17, 'de_block': 8}
  summer_negative: n=305 gap>0.0001=100 rel>1%=10 step0_differs=8 mean_rel=0.00060 drop_max_mean_rel=0.00024 max_rel=0.1096 arms={'de_block': 13, 'warm': 55, 'seeds': 32}
  shoulder: n=305 gap>0.0001=102 rel>1%=0 step0_differs=10 mean_rel=0.00031 drop_max_mean_rel=0.00028 max_rel=0.0094 arms={'warm': 67, 'seeds': 23, 'de_block': 12}
  flat: n=305 gap>0.0001=112 rel>1%=11 step0_differs=32 mean_rel=0.00101 drop_max_mean_rel=0.00087 max_rel=0.0455 arms={'warm': 58, 'seeds': 35, 'de_block': 19}
  plant=flow-setpoint-behind-valve flat=False n=180 rel>0.1%=37 mean_rel=0.00088
  plant=flow-setpoint-behind-valve flat=True n=60 rel>0.1%=15 mean_rel=0.00167
  plant=manual-valve-buffer flat=False n=180 rel>0.1%=12 mean_rel=-0.00015
  plant=manual-valve-buffer flat=True n=60 rel>0.1%=6 mean_rel=-0.00002
  plant=plain flat=False n=180 rel>0.1%=11 mean_rel=0.00036
  plant=plain flat=True n=60 rel>0.1%=5 mean_rel=0.00020
  plant=valve-storage flat=False n=180 rel>0.1%=11 mean_rel=0.00047
  plant=valve-storage flat=True n=60 rel>0.1%=6 mean_rel=0.00138
  plant=wood flat=False n=180 rel>0.1%=14 mean_rel=0.00048
  plant=wood flat=True n=60 rel>0.1%=7 mean_rel=0.00192
DECOMP examined=1225 ok=1225 errors=0
  M7a co_optimize_cells=624 decomp_positive=1 max=0.13834
  M7b plan_moved=913 tail_dump=831 tail_reversed=10 tail_breach_worse=0
  M8 summer_typical: n=147 both_hold=126 prod_breach_on_plant=21 regret_mean=-0.245 drop_max=-0.282 max=4.329 share_mean=-0.1704 gap_K=0.985
  M8 summer_negative: n=171 both_hold=144 prod_breach_on_plant=27 regret_mean=-0.062 drop_max=-0.091 max=4.019 share_mean=-0.0420 gap_K=0.745
  M8 shoulder: n=147 both_hold=127 prod_breach_on_plant=20 regret_mean=-1.212 drop_max=-1.272 max=6.278 share_mean=-0.2189 gap_K=0.821
  M8 flat: n=147 both_hold=112 prod_breach_on_plant=35 regret_mean=-1.825 drop_max=-1.907 max=7.263 share_mean=-0.4197 gap_K=0.712
  M8 winter_typical: n=160 both_hold=123 prod_breach_on_plant=37 regret_mean=-0.974 drop_max=-1.016 max=4.229 share_mean=-0.2204 gap_K=0.974
  M8 winter_extreme: n=153 both_hold=116 prod_breach_on_plant=37 regret_mean=-0.893 drop_max=-0.968 max=7.676 share_mean=-0.3047 gap_K=0.940
  M8 winter_narrow: n=150 both_hold=111 prod_breach_on_plant=39 regret_mean=-2.367 drop_max=-2.480 max=9.997 share_mean=-0.4334 gap_K=0.855
  M8 winter_moderate: n=150 both_hold=111 prod_breach_on_plant=39 regret_mean=-0.595 drop_max=-0.644 max=4.845 share_mean=-0.1824 gap_K=0.910
LOOP cells.b1.jsonl n=24
LOOP cells.perturb_noseeds.jsonl n=1
LOOP cells.test.jsonl n=1
```

