# D3-s1 Round 13 Full-Coverage Continuation Report

- **Seat**: `D3-s1` (12 production files: `batchmath.py`, `coordinator.py`, `defrost.py`, `dhw_planner.py`, `flow_lift.py`, `grid_fee.py`, `optimizer.py`, `price_model.py`, `process_worker.py`, `sysid.py`, `tariff.py`, `thermal_model.py`)
- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Environment**: Shared 4-vCPU Linux x86_64 container. All wall/CPU timings marked `*` are `provisional: true` (shared VM contention, `load1` 1.86–9.43); no quiet-window claim is made.

## Coverage Summary

| Step | Examined / Universe | `not_reached` | Key Outcome |
|---|---:|---:|---|
| `D3.M1` | 3270 / 3270 | 0 | `killed_beh=2923`, `killed_nonbeh=130`, `triaged=184`, `debt=33`, `unrecorded=0` |
| `D3.M2` | 3270 / 3270 | 0 | `SOUND_KILLED=2217`, `FULL_OR_NONPARTIAL_SURVIVED=43`, `PARTIAL_PD_SURVIVED=957`, `TIMEOUT_ONLY=50`, `ALL_HITS_SKIPPED=3`; 0 `ERROR`, 0 `SCRUBBED_ONLY` |
| `D3.M3` | 3270 / 3270 | 0 | Full candidate record logged per site; 10 findings (`D3-s1-71`..`D3-s1-80`); quiet-window `GATE_SCOPE=full GOLDEN_MODE=drift` owed per `D3.md` step 3 |
| `D3.M4` | 3270 / 3270 | 0 | All 1053 non-killed sites answered individually in `D3_M4_SURVIVORS.tsv` (priority tables below) |
| `D3.M5` | 5 / 3270 | 3265 | 40 closure scripts static/recorded + 32/40 timed un-straced (provisional); 10-driver line-reach overlap `2528/2535` (99.7%); 5x10=50 cell no-early-stop matrix |

> **Soundness audit**: Early multi-span `pure_defs` runs shared one `ns` dict across spans, letting earlier spans mutate globals before later spans ran. We halted those tracks, re-verified **all 486** `tried > 1` `pure_defs` kills solo (`solo_reverify.jsonl`: `307 CONFIRMED_KILL`, `174 FALSE_KILL_NS_POLLUTION`, `5 BASELINE_FAIL`), upgraded `d3_s1_fork_runner.py` to fork an isolated CoW grandchild per hitting span (null control `_iso_null6.jsonl`: `0/6` false kills; real control killed `batchmath.py:52`), re-ran all 92 scrubbed-only sites in CoW isolation (`iso_scrubbed_92.jsonl`: `32 KILLED`, `60 SURVIVED`, `0 ERROR`, `0 TIMEOUT`), and corrected 5 masked `rc=-9` prescreen timeouts to `TIMEOUT`.

## Method & Harnesses

- `d3_m1_census.py` — deterministic census of 3,270 `D3-s1` sites (`--perturb-drop-file` supported)
- `d3_prescreen.py` — real unmodified subprocess runner (including isolated-clone `env_drift.py --all`)
- `d3_s1_witness.py` — 18 direct witness cases (all 18 pass baseline and flip their metric under `--perturb`)
- `d3_m5_resources.py` — closure-script recorded seconds & assertion density analyzer
- `d3_s1_slice_index.py` — `sys.monitoring` LINE tracer (10 drivers indexed, `DISABLE` after first hit)
- `d3_s1_fork_runner.py` — CoW fork-isolated mutation runner (`sections`, `golden`, `script` modes) with `SIGALRM` timeout guard, grandchild `_ACTIVE_GPID` cleanup, and automatic `bad_spans` banning

## Findings (`D3-s1-71` .. `D3-s1-80`)

| ID | Step | Severity | Class | Site(s) / Scope | Evidence Highlights |
|---|---|---|---|---|---|
| `D3-s1-71` | `D3.M2` | high | `N-unbounded-retention` | `optimizer.py:1459` `GUARD_OFF` | `excess_over_cap`: `0 -> 88` (`len`: `512 -> 600`); survived `guard_pins`, 10 fast scripts, `env_drift --all`, 6/6 golden hits, 5/5 `guard_pins` hits, 8/38 `features.py` hits |
| `D3-s1-72` | `D3.M2` | medium | `new` | `sysid.py:1125` `GUARD_OFF` | `zero_div_at_beta2_0`: `0 -> 1`; survived `guard_pins`, 10 fast scripts, `env_drift --all`, and 9/9 CoW-isolated `features.py` hits |
| `D3-s1-73` | `D3.M2` | medium | `new` | `sysid.py:1137` `GUARD_OFF` | `returned_nan`: `0 -> 1`; survived `guard_pins`, 10 fast scripts, `env_drift --all`, and 9/9 CoW-isolated `features.py` hits |
| `D3-s1-74` | `D3.M2` | medium | `new` | `sysid.py:1061` `GUARD_OFF` | `nonfinite_elements`: `0 -> 1` (`sentinel_elements`: `4 -> 0`); survived `guard_pins`, 10 fast scripts, `env_drift --all` |
| `D3-s1-75` | `D3.M1` | high | `N-structure-blind` | 130 non-behavioral `killed_by` pins | `typing_ruler=102`, `structure=22`, `harness_headers=6`; continuation drove all 130: `80/130` sound-killed behaviorally (`guard_pins=33`, `features=25`, `env_drift=18`, `features_model=2`, `features_plan=2`) |
| `D3-s1-76` | `D3.M2` | high | `R9-ROW-STALE` | 19 stale `tests/guard_pins.py` pins | 19/19 survived real unmodified `tests/guard_pins.py` (`rc=0`, 1198/1198 passed); 18 non-equivalent (`#2568` is equivalent); `#2360` raises `ZeroDivisionError` on constant residual `len>=2` |
| `D3-s1-77` | `D3.M2` | high | `R9-ROW-STALE` | 5 false single-claim `equivalent` triage marks | `#1420`, `#1460`, `#2766` killed by real `guard_pins.py` (`rc=1`); `#1460` also killed by real `env_drift.py --all` (**28 unclaimed drifts**); `#2819`, `#3059` killed by solo-verified `features.py` |
| `D3-s1-78` | `D3.M2` | medium | `N-structure-blind` | 7 mixed-anchor kills + `#1879` log-only pin | `#951`, `#1008`, `#1443`, `#1555`, `#1879`, `#2758` killed by real `guard_pins.py` (`rc=1`), `#1444` by `stage_d_guard_pins`, `#1007` by real `env_drift.py --all` (**1 unclaimed drift**); `#1879` pinned via DEBUG `logging.Handler` despite triage saying "No honest test should fail" |
| `D3-s1-79` | `D3.M2` | high | `R9-ROW-STALE` | `#1774` `optimizer.py:4078` `GUARD_OFF` | Survived real `tests/env_drift.py --all 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` (`rc=0`, 57/57 clean, 457.20s*; null control `rc=0`, 827.81s*) |
| `D3-s1-80` | `D3.M2` | high | `R9-ROW-STALE` | 8 stale script-mode pins | Survived real unmodified recorded drivers (`8/8 rc=0`): `solar_alignment.py` (`#31`, `#2172`), `plan_view.py` (`#1020`, `#1274`, `#1512`, `#1933`), `manual_plan.py` (`#1903`), `config_flow_steps.py` (`#1654`) |

## D3.M2 Outcomes by Original Bucket & Driver

### By Original State (`3,270` total)

| State | Total | `SOUND_KILLED` | `FULL_OR_NONPARTIAL_SURVIVED` | `PARTIAL_PD_SURVIVED` | `TIMEOUT_ONLY` | `ALL_HITS_SKIPPED` |
|---|---:|---:|---:|---:|---:|---:|
| `killed_beh` | 2923 | 2118 | 28 | 731 | 46 | 0 |
| `killed_nonbeh` | 130 | 80 | 5 | 40 | 3 | 2 |
| `triaged` | 184 | 13 | 8 | 161 | 1 | 1 |
| `debt` | 33 | 6 | 2 | 25 | 0 | 0 |

### `killed_beh` Same-Driver Sound Kills

| Recorded Driver | Total | Same-Driver Sound Kills |
|---|---:|---:|
| `tests/features.py` | 1360 | 772 |
| `tests/guard_pins.py` | 798 | 779 |
| `tests/features_model.py` | 208 | 127 |
| `tests/features_actuation.py` | 72 | 67 |
| `tests/plan_view.py` | 69 | 65 |
| `tests/manual_plan.py` | 64 | 63 |
| `tests/features_plan.py` | 61 | 26 |
| `tests/env_drift.py` | 50 | 49 |
| `tests/features_surface.py` | 33 | 24 |
| `tests/features_cycle.py` | 30 | 30 |
| `tests/entities.py` | 29 | 9 |
| `tests/finite_boundary.py` | 28 | 28 |
| `tests/solar_alignment.py` | 27 | 25 |
| `tests/features_dhw.py` | 23 | 2 |
| `tests/features_inputs.py` | 18 | 5 |
| `tests/block_duty.py` | 13 | 13 |
| `tests/config_flow_steps.py` | 11 | 10 |
| `tests/debug_collect.py` | 7 | 7 |
| `tests/deployment_shape.py` | 5 | 5 |
| `tests/doc_claims.py` | 5 | 3 |
| `tests/validate.py` | 4 | 4 |
| `tests/optimality.py` | 3 | 1 |
| `tests/setup_check.py` | 2 | 2 |
| `tests/cycle_lane.py` | 1 | 1 |
| `tests/boost_drift_replay.py` | 1 | 0 |
| `tests/edge.py` | 1 | 1 |

## D3.M4 Priority Survivors

All **1053** non-killed sites are answered individually in `dev/audit/rounds/round13/D3/s1-twin/D3_M4_SURVIVORS.tsv`.

### Full-Driver / Non-Partial Survivors (`43`)

| Idx | State | File:Line | Kind | Recorded `killed_by` | Recommended Check |
|---|---|---|---|---|---|
| `#31` | `killed_beh` | `coordinator.py:464` | `RETURN_DEL` | `tests/solar_alignment.py` | `add solar_alignment/guard_pins check asserting _comparable_ts returns comparable timestamp` |
| `#807` | `triaged` | `defrost.py:134` | `CONST` | `—` | `verify triage equivalence proof for defrost.py:134 CONST (589096c2) in full closure + env_` |
| `#884` | `killed_nonbeh` | `defrost.py:728` | `RETURN_DEL` | `tests/typing_ruler.py` | `equivalent: trailing `return None -> pass` returns None identically; mark equivalent in su` |
| `#998` | `killed_beh` | `dhw_planner.py:1005` | `CLAMP_DROP` | `tests/guard_pins.py` | `stale pin (tests/guard_pins.py rc=0): add direct assertion for dhw_planner.py:1005 CLAMP_D` |
| `#1020` | `killed_beh` | `dhw_planner.py:1334` | `BOOLOP` | `tests/plan_view.py` | `stale pin (tests/plan_view.py rc=0): add direct assertion for dhw_planner.py:1334 BOOLOP a` |
| `#1022` | `killed_beh` | `dhw_planner.py:1342` | `CLAMP_DROP` | `tests/guard_pins.py` | `stale pin (tests/guard_pins.py rc=0): add direct assertion for dhw_planner.py:1342 CLAMP_D` |
| `#1114` | `killed_nonbeh` | `flow_lift.py:46` | `GUARD_OFF` | `tests/structure.py` | `non-behavioral pin (tests/structure.py): run full closure driver + env_drift --all, then p` |
| `#1205` | `killed_nonbeh` | `grid_fee.py:110` | `RETURN_DEL` | `tests/typing_ruler.py` | `non-behavioral pin (tests/typing_ruler.py): run full closure driver + env_drift --all, the` |
| `#1267` | `triaged` | `grid_fee.py:501` | `CONST` | `—` | `verify triage equivalence proof for grid_fee.py:501 CONST (731fc6ea) in full closure + env` |
| `#1274` | `killed_beh` | `optimizer.py:186` | `RETURN_DEL` | `tests/plan_view.py` | `add plan_view/guard_pins check asserting _realize_draw returns non-None tuple` |
| `#1325` | `debt` | `optimizer.py:564` | `CONST` | `—` | `debt:D3-s1 survivor: add direct unit check for optimizer.py:564 CONST or document equivale` |
| `#1400` | `triaged` | `optimizer.py:1000` | `CONST` | `—` | `verify triage equivalence proof for optimizer.py:1000 CONST (1a7b4007) in full closure + e` |
| `#1415` | `killed_beh` | `optimizer.py:1073` | `CLAMP_DROP` | `tests/guard_pins.py` | `add guard_pins check calling _level_held_state on a clamp-binding outdoor temp` |
| `#1453` | `triaged` | `optimizer.py:1403` | `CONST` | `—` | `verify triage equivalence proof for optimizer.py:1403 CONST (f34de8e4) in full closure + e` |
| `#1477` | `killed_beh` | `optimizer.py:1570` | `GUARD_OFF` | `tests/guard_pins.py` | `stale pin (tests/guard_pins.py rc=0): add direct assertion for optimizer.py:1570 GUARD_OFF` |
| `#1506` | `killed_beh` | `optimizer.py:1753` | `RETURN_DEL` | `tests/guard_pins.py` | `add guard_pins check asserting _arm_state returns non-None arm descriptor` |
| `#1512` | `killed_beh` | `optimizer.py:1806` | `RETURN_DEL` | `tests/plan_view.py` | `stale pin (tests/plan_view.py rc=0): add direct assertion for optimizer.py:1806 RETURN_DEL` |
| `#1521` | `killed_beh` | `optimizer.py:1854` | `BOOLOP` | `tests/guard_pins.py` | `add guard_pins check calling _self_priced_descent where both entry and fallback plans fail` |
| `#1543` | `killed_beh` | `optimizer.py:1950` | `CMP_BOUND` | `tests/guard_pins.py` | `add guard_pins check calling _better_arrived with tied objective and differing refused_kwh` |
| `#1544` | `killed_beh` | `optimizer.py:1950` | `GUARD_OFF` | `tests/guard_pins.py` | `add guard_pins check calling _better_arrived with tied objective and differing refused_kwh` |
| `#1654` | `killed_beh` | `optimizer.py:2807` | `BOOLOP` | `tests/config_flow_steps.py` | `stale pin (tests/config_flow_steps.py rc=0): add direct assertion for optimizer.py:2807 BO` |
| `#1774` | `killed_beh` | `optimizer.py:4078` | `GUARD_OFF` | `tests/env_drift.py` | `D3-s1-79: add direct test in guard_pins/features verifying _co_optimize early-exit when np` |
| `#1903` | `killed_beh` | `optimizer.py:5132` | `BOOLOP` | `tests/manual_plan.py` | `stale pin (tests/manual_plan.py rc=0): add direct assertion for optimizer.py:5132 BOOLOP a` |
| `#1933` | `killed_beh` | `optimizer.py:5419` | `GUARD_OFF` | `tests/plan_view.py` | `stale pin (tests/plan_view.py rc=0): add direct assertion for optimizer.py:5419 GUARD_OFF ` |
| `#2079` | `killed_beh` | `price_model.py:155` | `CMP_BOUND` | `tests/guard_pins.py` | `stale pin (tests/guard_pins.py rc=0): add direct assertion for price_model.py:155 CMP_BOUN` |
| `#2172` | `killed_beh` | `price_model.py:903` | `GUARD_OFF` | `tests/solar_alignment.py` | `stale pin (tests/solar_alignment.py rc=0): add direct assertion for price_model.py:903 GUA` |
| `#2207` | `debt` | `sysid.py:85` | `CONST` | `—` | `debt:D3-s1 survivor: add direct unit check for sysid.py:85 CONST or document equivalence` |
| `#2360` | `killed_beh` | `sysid.py:1204` | `CMP_BOUND` | `tests/guard_pins.py` | `add guard_pins check on _slab_drift_bias_halfwidth with constant residual vector len>=2 (d` |
| `#2544` | `killed_nonbeh` | `sysid.py:2230` | `RETURN_DEL` | `tests/typing_ruler.py` | `equivalent: trailing `return None -> pass` returns None identically; mark equivalent in su` |
| `#2568` | `killed_beh` | `sysid.py:2453` | `CMP_BOUND` | `tests/guard_pins.py` | `equivalent: sigma2==0.0 can never exceed x1_spread2/9.0 >= 0.0; mark equivalent in survivo` |
| `#2595` | `killed_beh` | `sysid.py:2591` | `CMP_BOUND` | `tests/guard_pins.py` | `stale pin (tests/guard_pins.py rc=0): add direct assertion for sysid.py:2591 CMP_BOUND and` |
| `#2609` | `killed_beh` | `sysid.py:2621` | `CMP_BOUND` | `tests/guard_pins.py` | `stale pin (tests/guard_pins.py rc=0): add direct assertion for sysid.py:2621 CMP_BOUND and` |
| `#2612` | `killed_nonbeh` | `sysid.py:2658` | `RETURN_DEL` | `tests/typing_ruler.py` | `non-behavioral pin (tests/typing_ruler.py): run full closure driver + env_drift --all, the` |
| `#2845` | `triaged` | `thermal_model.py:288` | `CMP_BOUND` | `—` | `verify triage equivalence proof for thermal_model.py:288 CMP_BOUND (55e7d0fb) in full clos` |
| `#2848` | `triaged` | `thermal_model.py:307` | `CMP_BOUND` | `—` | `verify triage equivalence proof for thermal_model.py:307 CMP_BOUND (04d3d99a) in full clos` |
| `#3097` | `triaged` | `thermal_model.py:2327` | `CMP_BOUND` | `—` | `verify triage equivalence proof for thermal_model.py:2327 CMP_BOUND (0035a9e4) in full clo` |
| `#3098` | `triaged` | `thermal_model.py:2327` | `CMP_BOUND` | `—` | `verify triage equivalence proof for thermal_model.py:2327 CMP_BOUND (0035a9e4) in full clo` |
| `#3104` | `killed_beh` | `thermal_model.py:2344` | `CLAMP_DROP` | `tests/guard_pins.py` | `add guard_pins check calling partload_factor with OOB indices -1 and 8 (0d and 1d) asserti` |
| `#3105` | `killed_beh` | `thermal_model.py:2344` | `CLAMP_DROP` | `tests/guard_pins.py` | `add guard_pins check calling partload_factor with OOB indices -1 and 8 (0d and 1d) asserti` |
| `#3106` | `killed_beh` | `thermal_model.py:2344` | `CLAMP_DROP` | `tests/guard_pins.py` | `add guard_pins check calling partload_factor with OOB indices -1 and 8 (0d and 1d) asserti` |
| `#3261` | `killed_beh` | `thermal_model.py:3630` | `GUARD_OFF` | `tests/guard_pins.py` | `add guard_pins check calling simulate_trajectory_with_dhw with dhw_enabled=True, dhw_tank_` |
| `#3262` | `killed_beh` | `thermal_model.py:3635` | `GUARD_OFF` | `tests/guard_pins.py` | `add guard_pins check calling simulate_trajectory_with_dhw with dhw_enabled=True, dhw_tank_` |
| `#3264` | `killed_beh` | `thermal_model.py:3663` | `CMP_BOUND` | `tests/guard_pins.py` | `stale pin (tests/guard_pins.py rc=0): add direct assertion for thermal_model.py:3663 CMP_B` |

### Timeouts & `all_hits_skipped` (`53`)

| Idx | Class | State | File:Line | Kind | Recorded `killed_by` |
|---|---|---|---|---|---|
| `#15` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:372` | `GUARD_OFF` | `tests/entities.py` |
| `#32` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:479` | `CONST` | `tests/features_actuation.py` |
| `#44` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:610` | `GUARD_OFF` | `tests/features.py` |
| `#75` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:839` | `CMP_BOUND` | `tests/features_model.py` |
| `#77` | `TIMEOUT_ONLY` | `killed_nonbeh` | `coordinator.py:841` | `RETURN_DEL` | `tests/typing_ruler.py` |
| `#124` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:1452` | `RAISE_DEL` | `tests/features.py` |
| `#134` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:1507` | `RAISE_DEL` | `tests/features.py` |
| `#144` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:1644` | `GUARD_OFF` | `tests/features.py` |
| `#313` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:3648` | `GUARD_OFF` | `tests/entities.py` |
| `#497` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:5628` | `CMP_BOUND` | `tests/features.py` |
| `#522` | `TIMEOUT_ONLY` | `killed_nonbeh` | `coordinator.py:5902` | `GUARD_OFF` | `tests/typing_ruler.py` |
| `#537` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:6103` | `GUARD_OFF` | `tests/features.py` |
| `#538` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:6126` | `BOOLOP` | `tests/entities.py` |
| `#614` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:6552` | `CLAMP_DROP` | `tests/features_plan.py` |
| `#630` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:6634` | `GUARD_OFF` | `tests/entities.py` |
| `#706` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:7242` | `GUARD_OFF` | `tests/boost_drift_replay.py` |
| `#748` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:7560` | `RETURN_DEL` | `tests/features.py` |
| `#792` | `TIMEOUT_ONLY` | `killed_beh` | `coordinator.py:8069` | `RETURN_DEL` | `tests/features_plan.py` |
| `#1010` | `TIMEOUT_ONLY` | `killed_beh` | `dhw_planner.py:1165` | `GUARD_OFF` | `tests/features_dhw.py` |
| `#1111` | `TIMEOUT_ONLY` | `killed_beh` | `dhw_planner.py:2068` | `GUARD_OFF` | `tests/optimality.py` |
| `#1275` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:202` | `GUARD_OFF` | `tests/doc_claims.py` |
| `#1345` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:649` | `CLAMP_DROP` | `tests/features_model.py` |
| `#1346` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:649` | `CLAMP_DROP` | `tests/features_model.py` |
| `#1438` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:1252` | `CONST` | `tests/optimality.py` |
| `#1468` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:1534` | `RETURN_DEL` | `tests/features.py` |
| `#1502` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:1743` | `CLAMP_DROP` | `tests/features.py` |
| `#1503` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:1745` | `CLAMP_DROP` | `tests/features.py` |
| `#1504` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:1745` | `RETURN_DEL` | `tests/features.py` |
| `#1513` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:1808` | `CONST` | `tests/features_plan.py` |
| `#1514` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:1809` | `CONST` | `tests/features_plan.py` |
| `#1519` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:1834` | `CMP_BOUND` | `tests/features_plan.py` |
| `#1520` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:1837` | `CMP_BOUND` | `tests/features_plan.py` |
| `#1536` | `TIMEOUT_ONLY` | `triaged` | `optimizer.py:1927` | `RETURN_DEL` | `—` |
| `#1821` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:4644` | `GUARD_OFF` | `tests/features.py` |
| `#1865` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:4967` | `CMP_BOUND` | `tests/features.py` |
| `#1866` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:4968` | `CMP_BOUND` | `tests/entities.py` |
| `#1867` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:4968` | `CMP_BOUND` | `tests/entities.py` |
| `#1872` | `TIMEOUT_ONLY` | `killed_beh` | `optimizer.py:4994` | `RETURN_DEL` | `tests/features.py` |
| `#2070` | `TIMEOUT_ONLY` | `killed_beh` | `price_model.py:109` | `CONST` | `tests/features_plan.py` |
| `#2101` | `TIMEOUT_ONLY` | `killed_beh` | `price_model.py:308` | `CLAMP_DROP` | `tests/entities.py` |
| `#2192` | `TIMEOUT_ONLY` | `killed_nonbeh` | `price_model.py:1045` | `GUARD_OFF` | `tests/structure.py` |
| `#2212` | `TIMEOUT_ONLY` | `killed_beh` | `sysid.py:120` | `CONST` | `tests/features_actuation.py` |
| `#2213` | `TIMEOUT_ONLY` | `killed_beh` | `sysid.py:123` | `CONST` | `tests/features_actuation.py` |
| `#2296` | `TIMEOUT_ONLY` | `killed_beh` | `sysid.py:893` | `CLAMP_DROP` | `tests/entities.py` |
| `#2297` | `TIMEOUT_ONLY` | `killed_beh` | `sysid.py:895` | `CLAMP_DROP` | `tests/entities.py` |
| `#2389` | `ALL_HITS_SKIPPED` | `killed_nonbeh` | `sysid.py:1427` | `RETURN_DEL` | `tests/typing_ruler.py` |
| `#2428` | `TIMEOUT_ONLY` | `killed_beh` | `sysid.py:1606` | `BOOLOP` | `tests/features_actuation.py` |
| `#2438` | `TIMEOUT_ONLY` | `killed_beh` | `sysid.py:1631` | `RETURN_DEL` | `tests/entities.py` |
| `#2440` | `ALL_HITS_SKIPPED` | `killed_nonbeh` | `sysid.py:1644` | `RETURN_DEL` | `tests/typing_ruler.py` |
| `#2463` | `ALL_HITS_SKIPPED` | `triaged` | `sysid.py:1779` | `RETURN_DEL` | `—` |
| `#2738` | `TIMEOUT_ONLY` | `killed_beh` | `tariff.py:764` | `CONST` | `tests/features_plan.py` |
| `#2793` | `TIMEOUT_ONLY` | `killed_beh` | `tariff.py:1024` | `RETURN_DEL` | `tests/features_model.py` |
| `#3196` | `TIMEOUT_ONLY` | `killed_beh` | `thermal_model.py:2975` | `GUARD_OFF` | `tests/doc_claims.py` |

## D3.M5 Resource Use & Overlap

### 10-Driver `sys.monitoring` Line-Reach Overlap (`2,535` Unique `(file, line)` Coords)

Union across 10 indexed drivers reaches **2528 / 2535 (99.7%)**; 7 unreached coords: `coordinator.py:1507`, `coordinator.py:2013`, `coordinator.py:5954`, `defrost.py:728`, `grid_fee.py:110`, `sysid.py:2230`, `sysid.py:2658`.

| Driver | `D3-s1` Lines Hit | Overlap vs `features.py` | Unique Across 10 |
|---|---:|---:|---:|
| `entities.py` | 1170 / 2535 (46.2%) | 1160 (99.1%) | 3 |
| `features.py` | 2402 / 2535 (94.8%) | — | 50 |
| `features_actuation.py` | 1620 / 2535 (63.9%) | 1599 (98.7%) | 4 |
| `features_dhw.py` | 1279 / 2535 (50.5%) | 1264 (98.8%) | 0 |
| `features_inputs.py` | 833 / 2535 (32.9%) | 820 (98.4%) | 0 |
| `features_model.py` | 1883 / 2535 (74.3%) | 1817 (96.5%) | 16 |
| `features_plan.py` | 1848 / 2535 (72.9%) | 1792 (97.0%) | 5 |
| `features_surface.py` | 1715 / 2535 (67.7%) | 1674 (97.6%) | 2 |
| `golden.py` | 1210 / 2535 (47.7%) | 1196 (98.8%) | 0 |
| `guard_pins.py` | 2015 / 2535 (79.5%) | 1953 (96.9%) | 8 |

Notable redundancy: `tests/entities.py` (recorded `4064.8s`) overlaps `1160/1170` (`99.1%`) with `tests/features.py` and contributes only 3 unique lines across all 10 indexed drivers (`grid_fee.py:185`, `189` killed by `config_flow_steps.py`, and `optimizer.py:2887`).

### 40 Closure Scripts: Recorded vs Measured Un-Straced (`provisional: true`)

| Script | Recorded | Measured Un-Straced (`*` provisional) |
|---|---:|---|
| `tests/arch_score.py` | 749.7s | not timed un-straced |
| `tests/arch_score_head.py` | 232.9s | not timed un-straced |
| `tests/assistant.py` | 16.4s | 24.16s (rc=0)* |
| `tests/backtest.py` | 183.6s | not timed un-straced |
| `tests/block_duty.py` | 18.0s | 30.41s (rc=0)* |
| `tests/boost_drift_replay.py` | 341.1s | 180.13s (rc=124, load1=5.18)* |
| `tests/boost_duration.py` | 1.7s | 1.63s (rc=0)* |
| `tests/card.mjs` | 172.5s | 240.23s (rc=124, load1=6.41)* |
| `tests/card_drift.mjs` | 15.5s | 40.13s (rc=0, load1=5.71)* |
| `tests/class_ratchet.py` | 156.8s | 180.10s (rc=124, load1=6.02)* |
| `tests/config_flow_steps.py` | 100.8s | 149.92s (rc=0, load1=4.98)* |
| `tests/cycle_lane.py` | 182.1s | 180.13s (rc=124, load1=5.31)* |
| `tests/debug_collect.py` | 3.0s | 5.73s (rc=0)* |
| `tests/deployment_shape.py` | 3.3s | 6.78s (rc=0)* |
| `tests/doc_claims.py` | 444.9s | 180.23s (rc=124, load1=7.61)* |
| `tests/edge.py` | 67.5s | not timed un-straced |
| `tests/entities.py` | 4064.8s | not timed un-straced |
| `tests/env_drift.py` | 1.2s | 324.40-827.81s (rc=0)* |
| `tests/features.py` | 3182.7s | not timed un-straced |
| `tests/features_actuation.py` | 455.8s | 420.11s (rc=124, load1=6.05)* |
| `tests/features_cycle.py` | 9.5s | 13.18s (rc=0)* |
| `tests/features_dhw.py` | 210.0s | 376.91s (rc=0, load1=5.28)* |
| `tests/features_inputs.py` | 114.0s | 91.41s (rc=0, load1=5.55)* |
| `tests/features_model.py` | 1330.7s | not timed un-straced |
| `tests/features_plan.py` | 1890.8s | interrupted at shutdown (rc=-15) |
| `tests/features_surface.py` | 151.2s | 259.65s (rc=0, load1=5.14)* |
| `tests/finite_boundary.py` | 142.9s | not timed un-straced |
| `tests/golden.py` | 0.8s | 420.05s (rc=124)* |
| `tests/guard_pins.py` | 65.5s | 74.96s (rc=0)* |
| `tests/harness_headers.py` | 399.2s | 120.11s (rc=124, load1=5.17)* |
| `tests/manual_plan.py` | 25.9s | 32.69s (rc=0)* |
| `tests/optimality.py` | 296.2s | 300.12s (rc=124, load1=5.78)* |
| `tests/plan_view.py` | 6.2s | 5.72s (rc=0)* |
| `tests/setup_check.py` | 91.7s | 102.97s (rc=0, load1=6.01)* |
| `tests/solar_alignment.py` | 1.7s | 1.61s (rc=0)* |
| `tests/stress.py` | 2826.0s | not timed un-straced |
| `tests/structure.py` | 63.7s | 136.28s (rc=0, load1=5.08)* |
| `tests/typing_ruler.py` | 1.0s | 53.04s (rc=1)* |
| `tests/validate.py` | 45.0s | 92.78s (rc=0, load1=6.3)* |
| `tests/wood_advisor.py` | 0.8s | 1.68s (rc=0)* |

### No-Early-Stop Kill-Overlap Matrix (Subset)

5 mutants (`DEBT-27`, `NB-014`, `NB-073`, `DEBT-23`, `DEBT-28`) x 10 fast scripts = 50 cells: 0 kills across all 50 cells. Full `3270 x 40` matrix was not executed (serial infeasible: >240 h; `stress.py`, `edge.py`, `backtest.py` excluded during fan-out per `D3.md`).

## Direct Witness Runs (`d3_s1_witness.py`, 18/18 Verified)

```text
=== memo_eviction (rc=0/0) ===
  BASE: RESULT memo_len_after_600=512 count | RESULT evicted_entries=88 count | RESULT excess_over_cap=0 count | RESULT cap=512 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.76 load | RESULT swapins=0 count
  PERT: RESULT memo_len_after_600=600 count | RESULT evicted_entries=0 count | RESULT excess_over_cap=88 count | RESULT cap=512 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.76 load | RESULT swapins=0 count
=== memo_hit_bypass (rc=0/0) ===
  BASE: RESULT batch_eval_calls_for_3_identical_x=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.86 load | RESULT swapins=0 count
  PERT: RESULT batch_eval_calls_for_3_identical_x=3 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.86 load | RESULT swapins=0 count
=== one_state_deg_cap (rc=0/0) ===
  BASE: RESULT zero_div_at_beta2_0=0 count | RESULT returned_inf_at_beta2_0=1 count | RESULT finite_garbage_at_beta2_1e_13=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.86 load | RESULT swapins=0 count
  PERT: RESULT zero_div_at_beta2_0=1 count | RESULT returned_inf_at_beta2_0=0 count | RESULT finite_garbage_at_beta2_1e_13=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.86 load | RESULT swapins=0 count
=== one_state_neg_var (rc=0/0) ===
  BASE: RESULT returned_nan=0 count | RESULT returned_inf=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.86 load | RESULT swapins=0 count
  PERT: RESULT returned_nan=1 count | RESULT returned_inf=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.86 load | RESULT swapins=0 count
=== ridged_nonfinite (rc=0/0) ===
  BASE: RESULT nonfinite_elements=0 count | RESULT sentinel_elements=4 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.86 load | RESULT swapins=0 count
  PERT: RESULT nonfinite_elements=1 count | RESULT sentinel_elements=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.87 load | RESULT swapins=0 count
=== bucket_index_ret_del (rc=0/0) ===
  BASE: RESULT returned_none_oob=0 count | RESULT thread_factor=0.9998 ratio | RESULT load1=5.87 load | RESULT swapins=0 count
  PERT: RESULT returned_none_oob=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.87 load | RESULT swapins=0 count
=== partload_clamp_0d_1d (rc=0/0) ===
  BASE: RESULT out_of_range_count=0 count | RESULT val_neg1=1.0 count | RESULT val_8=0.8 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.87 load | RESULT swapins=0 count
  PERT: RESULT out_of_range_count=2 count | RESULT val_neg1=1.05 count | RESULT val_8=0.6 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.87 load | RESULT swapins=0 count
=== upper_slab_write_guard (rc=0/0) ===
  BASE: RESULT upper_slab_frozen_at_init=0 count | RESULT upper_slab_last_c=23.1491 count | RESULT thread_factor=0.9999 ratio | RESULT load1=5.87 load | RESULT swapins=0 count
  PERT: RESULT upper_slab_frozen_at_init=1 count | RESULT upper_slab_last_c=23.0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.87 load | RESULT swapins=0 count
=== better_arrived_ref_tie (rc=0/0) ===
  BASE: RESULT picked_worse_refused_kwh=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.87 load | RESULT swapins=0 count
  PERT: RESULT picked_worse_refused_kwh=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.88 load | RESULT swapins=0 count
=== arm_state_return (rc=0/0) ===
  BASE: RESULT returned_none=0 count | RESULT thread_factor=0.9999 ratio | RESULT load1=5.88 load | RESULT swapins=0 count
  PERT: RESULT returned_none=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=5.88 load | RESULT swapins=0 count
=== self_priced_descent_boolop (rc=0/0) ===
  BASE: RESULT skipped_avoid_when_entry_failed=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.21 load | RESULT swapins=0 count
  PERT: RESULT skipped_avoid_when_entry_failed=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.21 load | RESULT swapins=0 count
=== memo_wrapper_return (rc=0/0) ===
  BASE: RESULT returned_none=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.21 load | RESULT swapins=0 count
  PERT: RESULT returned_none=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.21 load | RESULT swapins=0 count
=== peak_charge_k_clamp (rc=0/0) ===
  BASE: RESULT peak_charge_value=2400.0 count | RESULT differs_from_top3_sum=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.21 load | RESULT swapins=0 count
  PERT: RESULT peak_charge_value=1000.0 count | RESULT differs_from_top3_sum=1 count | RESULT thread_factor=0.9998 ratio | RESULT load1=6.27 load | RESULT swapins=0 count
=== smooth_topk_k_clamp (rc=0/0) ===
  BASE: RESULT smooth_topk_val=24.0 count | RESULT differs_from_24=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.27 load | RESULT swapins=0 count
  PERT: RESULT smooth_topk_val=10.0 count | RESULT differs_from_24=1 count | RESULT thread_factor=1.0001 ratio | RESULT load1=6.27 load | RESULT swapins=0 count
=== tap_temp_eff_one (rc=0/0) ===
  BASE: RESULT identity_lost=0 count | RESULT ieee_drift_at_0_1=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.27 load | RESULT swapins=0 count
  PERT: RESULT identity_lost=1 count | RESULT ieee_drift_at_0_1=1 count | RESULT thread_factor=1.0001 ratio | RESULT load1=6.27 load | RESULT swapins=0 count
=== thermostat_held_eq_zero (rc=0/0) ===
  BASE: RESULT entered_settled_floors_at_zero_demand=0 count | RESULT thread_factor=1.0001 ratio | RESULT load1=6.27 load | RESULT swapins=0 count
  PERT: RESULT entered_settled_floors_at_zero_demand=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.41 load | RESULT swapins=0 count
=== comparable_ts_ret_del (rc=0/0) ===
  BASE: RESULT returned_none=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.41 load | RESULT swapins=0 count
  PERT: RESULT returned_none=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.41 load | RESULT swapins=0 count
=== realize_joint_ret_del (rc=0/0) ===
  BASE: RESULT returned_none=0 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.38 load | RESULT swapins=0 count
  PERT: RESULT returned_none=1 count | RESULT thread_factor=1.0000 ratio | RESULT load1=6.38 load | RESULT swapins=0 count
```

## Non-Findings

- All 12 baseline non-findings preserved (`D3-s1-01`, stale `DEBT-20/#2264`, `DEBT-21/#2265`, `DEBT-22/#2298`, `DEBT-25/#2342`, `DEBT-29/#2351`, `DEBT-32/#2502`, mis-attributed `NB-090/102/103/104/106`, equivalent `DEBT-33`/`NB-082`, `d3_prescreen.py` null control, baseline `env_drift.py --all`, `unrecorded=0`).
- Trailing `return None -> pass` equivalents: `#884` (`defrost.py:728`), `#1536` (`optimizer.py:1927`), `#2544` (`sysid.py:2230`).
- Equivalent `CMP_BOUND`: `#2568` (`sysid.py:2453`, `sigma2 == 0.0` never `> x1_spread2 / 9.0 >= 0.0`).
- CoW-isolated multi-hit null control (`_iso_null6.jsonl`): `0/6` false kills (`8-11` spans each).
- Isolated-clone `tests/env_drift.py --all 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` null control: `rc=0`, 57/57 clean (`827.81s*`).
- On-disk targeted `tests/features.py` check for `process_worker.py` `#2204`/`#2205`: NULL `rc=0`, `#2204` `KILLED rc=1`, `#2205` `KILLED rc=1`.

## Leads (Outside `D3-s1` Cells)

- All 5 baseline leads preserved (`D3-s3` `env_drift.py`/`golden.py` recorded seconds, `D3-s3` `tests/mutation_table.py`, `D3-s2` `services.py` mypy, `D3-s3` `config_flow.py`/`assistant_flow.py` mypy, `D3-s4` `repairs.py` mypy).
- New (`D3-s3`): `tests/guard_pins.py:14496` assigns `out["zone_solver._comfort_band clamp"] = True` without executing `zone_solver._comfort_band`.

## Unfinished / Carried Forward

- `D3.M2`: 957 sites survived only a capped `pure_defs` hitting-span subset, 50 timed out, 3 had `all_hits_skipped`, and `env_drift.py --all` was not run per mutant across all 3,270 sites.
- `D3.M3`: Quiet-window `GATE_SCOPE=full GOLDEN_MODE=drift` confirmation owed for survivors per `D3.md` step 3.
- `D3.M5`: Full `3270 x 40` kill-overlap matrix not taken; 8 closure scripts un-timed un-straced (`features_plan.py` interrupted at shutdown); timings provisional.
