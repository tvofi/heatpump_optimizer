STATUS: FINAL

# D0 slice 2 of 3 — finder report (R12 pre-intake)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree. Slice rule (FIND.md): `scopes.json` gives D0 a
`seats` map; index 1 = `s2` (`python3 tools/audit/check_scopes.py --repo . --ref <baseline> --seat D0-s2`):
steps **M4 (grid race), M5 (flat-price null), M6 (MPC masking)** on the four winter price profiles
(`winter_typical, winter_extreme, winter_narrow, winter_moderate`) over optimizer.py, thermal_model.py, coordinator.py.

Findings: **1** (`findings.jsonl`). Security/privacy (DX0) items: 0.

- **D0-k2-1** (medium, bug, `optimizer.py:_space_only_starts`): the space multi-start ladder (1.0x / 0.35x / 0.20x
  price-ranked starts) misses a better basin on winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h;
  closed loop realises 1.25 % of the objective and 5.92 SEK/day (10 % of the day's bill) at zero comfort cost, the
  energy gain reverses at flat prices; RACE_SEEDS_OFF=1 -> 0.0, a 0.8x cheapest-first start added in memory closes the
  one-shot gap (0.725 % -> 0.0002 %) and halves the realised one (-> 0.67 %). Aggregate over the slice is ~0 (LOO
  negative): a narrow cell class, not a general gap.

## Coverage (enumerator, universe, examined)

| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M4 grid | `python3 tools/audit/enumerate.py d0-grid \| grep ^winter_` | 1200 | 1200 | 0 |
| M4 coordinator captures | `tests/golden.py:coordinator_scenarios()` x 4 winter prices, weather winter_cold, 24 h (`harness/cells_coord.txt` less `/flat/`) | 24 | 24 | 0 |
| M5 flat null | each M4 cell's `flat/<weather>/<topo>/<dhw>/<plant>/<h>` counterpart (`enumerate.py d0-grid \| grep ^flat/`, 300 lines serve all 1200) + 6 coordinator flats | 1200 + 6 | 1200 + 6 | 0 |
| M6 masking, screen | material-gap cells (gap_pct >= 0.25 and gap_abs >= 0.1 objective units, pre-registered) from analyse.py | 49 | 49 (24 same step-0 action: not realised by step 6; 25 differ) | 0 |
| M6 masking, closed loop | the screen's step-0-differs cells, deduplicated by identical shipped plan (analyse.py M6 block) | 16 | 13 | 3: winter_extreme/winter_mild/two-zone/dhw/flow-setpoint-behind-valve/48h, winter_moderate/winter_mild/two-zone/dhw/flow-setpoint-behind-valve/48h, winter_narrow/winter_cold/two-zone/dhw/wood/48h |

Not reached reason: each 48 h two-zone closed loop costs 45-55 CPU-min on this 4-vCPU box (24 solves at ~60 s), run
alongside the 1200-cell race; the window closed on them. Their one-shot gaps are 0.29-0.63 %, step 0 differs.

## Analysis output (`python3 dev/audit/rounds/round12/D0/s2/analyse.py`)

```
RESULT universe=1200 examined=1200 errors=0 not_reached=0
ALL                                      n=1200 mean=0.0575 max=6.8402 min=0.0000 n>0.01= 241 loo_mean=0.0519 | flat n=1200 mean=0.0248 max=2.1114
price=winter_extreme                     n= 300 mean=0.0760 max=6.8402 min=0.0000 n>0.01=  65 loo_mean=0.0534 | flat n=300 mean=0.0248 max=2.1114
price=winter_moderate                    n= 300 mean=0.0461 max=2.8302 min=0.0000 n>0.01=  60 loo_mean=0.0368 | flat n=300 mean=0.0248 max=2.1114
price=winter_narrow                      n= 300 mean=0.0400 max=5.0792 min=0.0000 n>0.01=  58 loo_mean=0.0231 | flat n=300 mean=0.0248 max=2.1114
price=winter_typical                     n= 300 mean=0.0680 max=2.9490 min=0.0000 n>0.01=  58 loo_mean=0.0584 | flat n=300 mean=0.0248 max=2.1114
weather=shoulder                         n= 240 mean=0.1244 max=6.8402 min=0.0000 n>0.01=  65 loo_mean=0.0963 | flat n=240 mean=0.0593 max=2.1114
weather=summer_cool                      n= 240 mean=0.0901 max=2.9490 min=0.0000 n>0.01=  69 loo_mean=0.0781 | flat n=240 mean=0.0224 max=1.0391
weather=summer_warm                      n= 240 mean=0.0000 max=0.0000 min=0.0000 n>0.01=   0 loo_mean=0.0000 | flat n=240 mean=0.0000 max=0.0000
weather=winter_cold                      n= 240 mean=0.0442 max=0.7250 min=0.0000 n>0.01=  50 loo_mean=0.0413 | flat n=240 mean=0.0173 max=0.2192
weather=winter_mild                      n= 240 mean=0.0290 max=0.5186 min=0.0000 n>0.01=  57 loo_mean=0.0270 | flat n=240 mean=0.0249 max=0.1444
topo=single-zone                         n= 600 mean=0.0319 max=2.9490 min=0.0000 n>0.01= 112 loo_mean=0.0270 | flat n=600 mean=0.0203 max=0.2192
topo=two-zone                            n= 600 mean=0.0832 max=6.8402 min=0.0000 n>0.01= 129 loo_mean=0.0719 | flat n=600 mean=0.0293 max=2.1114
dhw=dhw                                  n= 600 mean=0.0459 max=4.6999 min=0.0000 n>0.01= 122 loo_mean=0.0381 | flat n=600 mean=0.0117 max=0.1397
dhw=no-dhw                               n= 600 mean=0.0692 max=6.8402 min=0.0000 n>0.01= 119 loo_mean=0.0579 | flat n=600 mean=0.0378 max=2.1114
plant=flow-setpoint-behind-valve         n= 240 mean=0.0334 max=2.9490 min=0.0000 n>0.01=  50 loo_mean=0.0212 | flat n=240 mean=0.0137 max=0.1444
plant=manual-valve-buffer                n= 240 mean=0.0319 max=2.9490 min=0.0000 n>0.01=  46 loo_mean=0.0197 | flat n=240 mean=0.0137 max=0.1444
plant=plain                              n= 240 mean=0.0233 max=0.6082 min=0.0000 n>0.01=  39 loo_mean=0.0209 | flat n=240 mean=0.0164 max=0.2192
plant=valve-storage                      n= 240 mean=0.0334 max=2.9490 min=0.0000 n>0.01=  50 loo_mean=0.0212 | flat n=240 mean=0.0137 max=0.1444
plant=wood                               n= 240 mean=0.1657 max=6.8402 min=0.0000 n>0.01=  56 loo_mean=0.1378 | flat n=240 mean=0.0662 max=2.1114
h=24h                                    n= 400 mean=0.0615 max=4.6999 min=0.0000 n>0.01=  94 loo_mean=0.0498 | flat n=400 mean=0.0254 max=1.0391
h=48h                                    n= 400 mean=0.0757 max=6.8402 min=0.0000 n>0.01= 113 loo_mean=0.0588 | flat n=400 mean=0.0416 max=2.1114
h=6h                                     n= 400 mean=0.0354 max=2.9490 min=0.0000 n>0.01=  34 loo_mean=0.0281 | flat n=400 mean=0.0073 max=0.1402
TOP 25 by gap_pct (cell gap best energy_gap_sek step0_differs flat_gap J_prod)
winter_extreme/shoulder/two-zone/no-dhw/wood/48h                       6.8402 warm -2.326 False 2.1113513572524627 32.76
winter_narrow/shoulder/two-zone/no-dhw/wood/48h                        5.0792 warm -2.607 False 2.1113513572524627 35.53
winter_extreme/shoulder/two-zone/dhw/wood/24h                          4.6999 warm -5.380 False 0.0007666901974259789 33.88
winter_typical/summer_cool/single-zone/no-dhw/flow-setpoint-behind-valve/6h 2.9490 seeds -1.650 False 0.00015583997668691083 4.60
winter_typical/summer_cool/single-zone/no-dhw/manual-valve-buffer/6h   2.9490 seeds -1.650 False 0.00015583997668691083 4.60
winter_typical/summer_cool/single-zone/no-dhw/valve-storage/6h         2.9490 seeds -1.650 False 0.00015583997668691083 4.60
winter_typical/summer_cool/single-zone/no-dhw/wood/6h                  2.9490 seeds -1.650 False 0.00015583997668691083 4.60
winter_moderate/shoulder/two-zone/dhw/wood/24h                         2.8302 warm -4.343 False 0.0007666901974259789 27.99
winter_extreme/shoulder/two-zone/dhw/wood/48h                          1.9952 warm +1.278 False 0.005290158470937285 53.42
winter_narrow/summer_cool/two-zone/no-dhw/wood/24h                     1.0300 seeds -5.083 False 1.0390760132592551 156.92
winter_typical/shoulder/two-zone/no-dhw/wood/24h                       0.9844 warm -0.271 False 0.0 21.50
winter_extreme/summer_cool/two-zone/no-dhw/wood/24h                    0.9391 warm -4.398 False 1.0390760132592551 155.69
winter_typical/summer_cool/two-zone/no-dhw/wood/24h                    0.8999 seeds -3.067 False 1.0390760132592551 154.24
winter_extreme/summer_cool/two-zone/dhw/wood/24h                       0.8842 warm -4.330 False 0.0 165.61
winter_typical/summer_cool/two-zone/dhw/wood/24h                       0.8485 seeds -3.102 False 0.0 159.55
winter_moderate/summer_cool/two-zone/no-dhw/wood/24h                   0.8257 seeds -3.893 False 1.0390760132592551 154.94
winter_narrow/shoulder/two-zone/dhw/wood/48h                           0.7585 warm +3.625 False 0.005290158470937285 48.31
winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h     0.7250 warm -1.296 True 0.001646118655006109 84.06
winter_moderate/shoulder/two-zone/no-dhw/wood/24h                      0.7223 warm -0.255 False 0.0 22.40
winter_moderate/shoulder/two-zone/dhw/wood/48h                         0.7013 warm +1.238 False 0.005290158470937285 41.37
winter_moderate/winter_cold/two-zone/dhw/flow-setpoint-behind-valve/48h 0.6380 seeds -1.199 True 0.13967643934539617 208.03
winter_moderate/winter_cold/two-zone/dhw/valve-storage/48h             0.6380 seeds -1.199 True 0.13967643934539617 208.03
winter_extreme/winter_cold/two-zone/dhw/wood/48h                       0.6279 seeds +0.276 True 0.0426355471218783 222.81
winter_extreme/shoulder/two-zone/no-dhw/wood/24h                       0.6173 seeds -0.319 False 0.0 23.34
winter_narrow/shoulder/single-zone/no-dhw/plain/48h                    0.6082 seeds +0.148 False 0.1517268878884207 19.27
RESULT material_gap_cells=49 step0_differs=25 step0_same=24
RESULT step0_differs_distinct_plans=16
M6 winter_extreme/winter_cold/two-zone/dhw/wood/24h one_shot=0.448 realised=-0.174 energy_gap_sek=-1.465 room_def_delta=+0 dhw_def_delta=+0 flat_realised=-1.339 aliases=0
M6 winter_extreme/winter_cold/two-zone/dhw/wood/48h one_shot=0.628 realised=-0.115 energy_gap_sek=-0.524 room_def_delta=+0 dhw_def_delta=+0 flat_realised=not_run aliases=0
M6 winter_extreme/winter_cold/two-zone/dhw/flow-setpoint-behind-valve/48h one_shot=0.544 realised=-0.283 energy_gap_sek=-2.906 room_def_delta=+0.00548 dhw_def_delta=+0 flat_realised=not_run aliases=1
M6 winter_extreme/winter_mild/two-zone/dhw/flow-setpoint-behind-valve/48h one_shot=0.339 realised=not_run energy_gap_sek=- room_def_delta=- dhw_def_delta=- flat_realised=not_run aliases=2
M6 winter_moderate/winter_cold/two-zone/dhw/flow-setpoint-behind-valve/24h one_shot=0.354 realised=-0.571 energy_gap_sek=+1.923 room_def_delta=+0 dhw_def_delta=-2.04e-05 flat_realised=0.018 aliases=1
M6 winter_moderate/winter_cold/two-zone/dhw/flow-setpoint-behind-valve/48h one_shot=0.638 realised=0.210 energy_gap_sek=-1.065 room_def_delta=+0 dhw_def_delta=-2.47e-05 flat_realised=not_run aliases=1
M6 winter_moderate/winter_cold/two-zone/no-dhw/plain/24h one_shot=0.359 realised=0.031 energy_gap_sek=-0.453 room_def_delta=+0 dhw_def_delta=+0 flat_realised=-0.953 aliases=0
M6 winter_moderate/winter_cold/two-zone/no-dhw/wood/48h one_shot=0.314 realised=-0.195 energy_gap_sek=+1.150 room_def_delta=+0 dhw_def_delta=+0 flat_realised=not_run aliases=0
M6 winter_moderate/winter_mild/two-zone/dhw/flow-setpoint-behind-valve/48h one_shot=0.414 realised=not_run energy_gap_sek=- room_def_delta=- dhw_def_delta=- flat_realised=not_run aliases=2
M6 winter_moderate/winter_mild/two-zone/no-dhw/flow-setpoint-behind-valve/48h one_shot=0.393 realised=0.250 energy_gap_sek=+0.141 room_def_delta=+0 dhw_def_delta=+0 flat_realised=not_run aliases=2
M6 winter_narrow/winter_cold/two-zone/dhw/plain/24h one_shot=0.334 realised=0.268 energy_gap_sek=-0.276 room_def_delta=+5.8e-07 dhw_def_delta=+0 flat_realised=0.704 aliases=0
M6 winter_narrow/winter_cold/two-zone/dhw/wood/48h one_shot=0.386 realised=not_run energy_gap_sek=- room_def_delta=- dhw_def_delta=- flat_realised=not_run aliases=0
M6 winter_narrow/winter_cold/two-zone/no-dhw/plain/48h one_shot=0.289 realised=-0.653 energy_gap_sek=-1.575 room_def_delta=-1.76e-09 dhw_def_delta=+0 flat_realised=not_run aliases=0
M6 winter_typical/winter_cold/two-zone/dhw/manual-valve-buffer/24h one_shot=0.263 realised=3.067 energy_gap_sek=+0.992 room_def_delta=+0 dhw_def_delta=+2.85 flat_realised=0.018 aliases=0
M6 winter_typical/winter_cold/two-zone/no-dhw/wood/24h one_shot=0.514 realised=0.695 energy_gap_sek=+2.268 room_def_delta=+0 dhw_def_delta=+0 flat_realised=0.286 aliases=0
M6 winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h one_shot=0.725 realised=1.253 energy_gap_sek=+5.921 room_def_delta=+0 dhw_def_delta=+0 flat_realised=0.356 aliases=0
RESULT m6_parity_held=12 of 16 realised_range=-0.653..1.253 mean=0.060 loo_mean=-0.049 pct
```

Coordinator captures (race.py, `coord/<scenario>/<price>/winter_cold`): max winter gap
0.2436 %, cells > 0.01 %: 4/24;
flat arm max 0.4358 %. No material gap.

## Harness instruments (all moved under their perturbation, both readings run)

- `race.py` (one-shot, M4/M5): on winter_extreme/shoulder/single-zone/no-dhw/plain/24h gap_pct 0.1956 %;
  `RACE_SEEDS_OFF=1` -> 0.0 %; `PROD_MAXITER_SCALE=0.05` -> 0.2606 %. `HPO_LADDER_ADD=0.8` (production perturbation in
  cells.py) on winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h: 0.7250 % -> 0.0002 %.
- `mpc.py` (closed loop, M6): winter_moderate/winter_cold/two-zone/no-dhw/plain/24h 0.0310 % -> `RACE_SEEDS_OFF=1` 0.0 %.
  Fixed against the baseline: `simulate_trajectory_with_dhw` takes `step_hours` (from `optimizer._step_clock`), not `start_hour`.
- Closed-loop perturbation readings (raw RESULT lines): RACE_SEEDS_OFF=1 on the finding's cell: RESULT realised_gap_pct[winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h|d1.0|R8|e1.0|cell]=0.0 pct;
  RACE_SEEDS_OFF=1 on the wood context cell: RESULT realised_gap_pct[winter_typical/winter_cold/two-zone/no-dhw/wood/24h|d1.0|R8|e1.0|cell]=0.0 pct;
  HPO_LADDER_ADD=0.8 on the finding's cell: RESULT realised_gap_pct[winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h|d1.0|R8|e1.0|cell]=0.6656233897446587 pct;
  RACE_SEEDS_OFF=1 on the instrument check cell: RESULT realised_gap_pct[winter_moderate/winter_cold/two-zone/no-dhw/plain/24h|d1.0|R8|e1.0|cell]=0.0 pct.

## Non-findings (checked, held)

- **One-shot gaps are mostly masked by re-planning.** 49 material-gap cells; 24 have the same step-0 action as the
  best challenger (step 6: re-planning starts from the same executed action). The largest of them,
  winter_extreme/shoulder/two-zone/no-dhw/wood/48h (one-shot 6.84 %), realises 0.652 % in closed loop with an energy
  bill of 0.04 vs 0.01 SEK/day (wood covers the day): no money. Its flat one-shot gap is 2.11 %, so the residual is a
  solver basin effect of the wood two-zone comfort term, not price.
- Closed-loop realised gaps on the step-0-differs cells, other than the three named below and the finding's cell: see the
  M6 block above; every one is at most 0.268 % or negative (negative: production's own closed loop ends lower on the
  production objective). Their flat closed loops were not run where the price arm is already below materiality.
- winter_typical/winter_cold/two-zone/dhw/manual-valve-buffer/24h realises 3.067 % of Jr in closed loop, but the
  challenger's executed DHW tank sits 2.85 K-steps longer below `dhw_min_temp` (36.63 vs 33.78): feasibility parity
  fails, so it is not a cheaper plan on D0.md step 3's terms (Jr is the space objective; the DHW floor is not in it).
- winter_typical/winter_cold/two-zone/no-dhw/wood/24h realises 0.695 % (2.27 SEK/day) but 0.286 % at flat prices with
  a larger energy saving there (4.89 SEK): mostly not price; context for D0-k2-1, not claimed.
- winter_narrow/winter_cold/two-zone/dhw/plain/24h realises 0.268 % but 0.704 % at flat prices, and its
  challenger spends 0.28 SEK/day more: not price optimality (a basin effect that persists at flat prices).
- The budget arm: no L-BFGS-B run inside any multi-start call stopped on its iteration limit on any of 1200 cells
  (race.py `prod_runs_at_limit` = 0 everywhere it was read), so a larger `maxiter` is identical by determinism.
- D0.md step 4, the two plants: `plants.py` output
```
RESULT identical_plans[flow-setpoint-behind-valve~valve-storage]=300/300
RESULT identical_plans[manual-valve-buffer~plain]=0/300
RESULT identical_plans[manual-valve-buffer~valve-storage]=256/300
RESULT identical_plans[wood~manual-valve-buffer]=150/300
RESULT fsbv_cells=300 fsbv_cells_leaving_min=232
```
  `manual-valve-buffer` differs from the no-buffer `plain` plan in every group (holds); `flow-setpoint-behind-valve`
  leaves its minimum level in 232 of 300 cells (winter and flat arms); the 68 flat plans are 60 summer_warm, 6 summer_cool and 2 shoulder
  cells, read as low-load days, not verified further.
- summer_warm weather cells: gap 0.0000 % on all 240 (the objective is dominated by an unavoidable ceiling term).

## Leads (outside this seat's cells; no harness claimed)

- D17/D12, `optimizer.py` / config: the `flow-setpoint-behind-valve` keys (`pump_duty_mode=control`, flow-kind valve
  write, `space_setpoint_unit=flow`, `compressor_modulation=modulating`) leave the shipped plan byte-identical to
  `valve-storage` in every grid group (plants.py); whether those keys are meant to reach the solver is unverified.
- D12/D17, wood plant: with the wood tank read at 65 °C the single-zone wood plan is identical to manual-valve-buffer
  in every single-zone group; only two-zone groups differ.
- D2/D16/D17, DHW: production plans hold the DHW tank below `dhw_min_temp` for hours with no window configured,
  e.g. winter_typical/winter_cold/single-zone/dhw/plain/24h: 26 of 97 trajectory points below 45 °C, minimum 42.8 °C.

## Exposure

Read `dev/audit/rounds/round11/D0/s2/{cells.py,race.py,mpc.py}` as builders and copied them (cell builder, race and
closed-loop instruments); did not read any round-11 report, finding or register. No docs/, no GitHub reads.

## Files

`harness/` holds the round-12 copies run here (cells.py, race.py, mpc.py, analyse.py, plants.py, cell lists);
place them at `dev/audit/rounds/round12/D0/s2/` of the baseline tree. `results.tar.gz` holds every raw per-cell
record (race_*, flat_*, coord_*, m6_* jsonl and logs) that analyse.py and plants.py read; unpack it beside them.
