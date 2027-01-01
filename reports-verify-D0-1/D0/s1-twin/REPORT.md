# D0-s1-twin Audit Report (Round 13)

- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Scope**: `D0-s1` (`D0.M1`, `D0.M2`, `D0.M3` across `custom_components/heatpump_optimizer/*.py` and all 8 price profiles)
- **Enumerator**: `python3 tools/audit/enumerate.py d0-modules` (`universe=130`, `examined=130`)
- **Redispatched items**: `C1` (`D0.M1`, examined), `C2` (`D0.M2`, examined), `C3` (`D0.M3`, examined)
- **Exposure**: none (baseline tree only; no paired finder directory, earlier findings, PRs, or issues read)

## Method

1. **D0.M1 (Capture & Module Audit)**: `d0_modules_audit.py` parses all 130 `d0-modules`, identifies the 9 active solver-path modules matching solver/bound/pin/LP/DP symbols (only `optimizer.py` and `dhw_planner.py` import `scipy`; `whatif.py` additionally calls `optimize(instead=_price_reference)` solely for baseline pricing), hooks `optimizer._multi_start_minimize` and `dhw_planner.linprog`, and sweeps 46 cells across all 8 price profiles (`winter_typical`, `winter_extreme`, `winter_narrow`, `winter_moderate`, `summer_typical`, `summer_negative`, `shoulder`, `flat`), all 5 plant presets (`plain`, `manual-valve-buffer`, `valve-storage`, `flow-setpoint-behind-valve`, `wood`), single/two-zone, DHW on/off, and 6h/24h/48h horizons. `f3_unclipped_pin_start_ranking.py` audits candidate clipping and start-rank scoring under manual pins, external caps, and quiet-window off steps.
2. **D0.M2 (Challengers & Null Control)**: Raced structured seeds, `_CONTINUATION_WIDTH_K` comfort-corner continuation, `eps` (`1e-6`/`1e-5`/`1e-4`/`1e-3`), `ftol` (`1e-6`/`1e-9`/`1e-12`), `maxiter` (`300`/`600`/`1000`), `_RESOLVED_CANDIDATES=99`, and `DESCENT_HINGE_KW` smooth top-k continuation with exact-objective polish against captured production objectives, paired with `profiles.prices("flat")` null controls and leave-one-out summaries across >= 5 non-flat cells.
3. **D0.M3 (Feasibility Parity)**: Checked finiteness, non-negativity, `space + dhw <= p_max`, `clamp_planned_levels` realizability (`{0} U [p_min, p_max]`), DHW availability/ceiling, manual pins, external caps, off steps, and blocked channels across all reported plans.

All harnesses run with pinned single-thread BLAS (`thread_factor` 1.0000–1.0037) on a shared 4-vCPU Linux VM (`load1` quoted per run; all findings use deterministic objective values or exact counts, immune to CPU contention).

## Findings

| ID | Step | Severity | Class | Symbol | Summary | Primary Metric (vs flat null) |
|---|---|---|---|---|---|---|
| `D0-s1-71` | `D0.M2` | `medium` | `P4` | `optimizer:_descend` | `_descend` omits `_with_continuation` on two-zone DHW solves (present in sibling `_solve_space_only`). | max `+1.068326` SEK (`+0.71%`), mean `+0.566745`, LOO `+0.483149` (flat mean `+0.106220`, max `+0.276908`, `plain/flat=-0.2352`) |
| `D0-s1-72` | `D0.M2` | `medium` | `P4` | `optimizer:_RESOLVED_CANDIDATES` | `_RESOLVED_CANDIDATES = 2` in `_best_runs` drops cheaper committed run masks before level optimization. | max `+1.955966` SEK (`+4.44%`), mean `+0.830552`, LOO `+0.642983` (flat mean `+0.124196`, max `+0.174753`) |
| `D0-s1-73` | `D0.M1` | `low` | `P4` | `optimizer:_multi_start_minimize` | `_space_only_starts` and `_dhw_space_starts` emit un-clipped seeds scored before clipping in `ranked_starts`. | `24 -> 0` un-clipped, `3 -> 0` inversions, `1` top-1 swap, max distortion `55906.629266` SEK-eq (`0` unpinned null; `0.00` obj delta at `work_budget=25000`) |
| `D0-s1-74` | `D0.M2` | `medium` | `P4` | `optimizer:_descent_pair` | Unengaged `peak_tariff` solves skip `DESCENT_HINGE_KW` smoothing, missing cheaper exact plans. | max `+2.956378` SEK (`+1.99%`, pk `6.027 -> 5.928 kW`), mean `+0.641991`, LOO `+0.311364` (flat mean `+0.071014`, max `+0.142029`) |

### Notes on Closed-Loop / Null Controls
- **`D0-s1-71`**: On 6h-replan closed-loop MPC, `plain/winter_extreme` moved from `0.0020` K-steps floor violation (`125.6395` SEK) to `0.0000` K-steps (`127.9263` SEK, `-2.2868` SEK electricity), while `plain/flat` saved `3.1185` SEK (`110.9003 -> 107.7818` SEK) with `0.0000` violation. Because replacing `cands` with `moved[:2]` slightly regressed open-loop `plain/flat` (`-0.2352` SEK), a fix should evaluate retaining original seeds beside continued seeds.
- **`D0-s1-72`**: All 7 non-flat cells improved (`+0.1490` to `+1.9560` SEK, `step0_moves=9`, `all_feasible=1`); flat null mean is 6.7x smaller (`+0.1242` SEK).
- **`D0-s1-73`**: Graded `low` honestly because L-BFGS-B clips internally during descent (`max_budgeted_obj_gain=0.000000` SEK at `work_budget=25000.0`) and inversion also occurs on flat prices.
- **`D0-s1-74`**: Per `D0.md` traps (`#1293`/`#2612`), the challenger pairs `DESCENT_HINGE_KW` continuation with exact-objective polish (`eps` in `{1e-4, 1e-3}`, `ftol` in `{1e-6, 1e-9}`); closed-loop MPC money remains to be verified before changing defaults.

## Non-Findings

1. **Batch vs scalar parity (`d0_modules_audit.py`)**: `parity_max_abs_err=0.000e+00 SEK` across 60/60 `_multi_start_minimize` calls (`batch_supported_calls=60`, perturbed to `0` when `_bounds_supported_by_batch` returns `False`).
2. **DHW LP convergence (`d0_modules_audit.py`)**: `150` `linprog` calls, `0` failures across all 8 profiles and all 5 plants.
3. **Feasibility parity (`d0_modules_audit.py`, `f1`, `f2`)**: `0` violations across all 46 sweep cells, all 10 `f1` cells, and all 10 `f2` cells.
4. **Known open `D0-s3-02` (`d0_modules_audit.py`)**: Did not reproduce across the 14 `summer_negative` storage-plant combinations tested (`valve-storage`, `manual-valve-buffer`, `flow-setpoint-behind-valve`, `wood` x single/two-zone x DHW on/off, `buffer_tank_temperature=40.0`); `d0_s3_02_max_gap=-0.014400 SEK` (range `-1.344441` to `-0.014400 SEK`). The high objective (`22414.10` vs `space_blocked` `22415.62`) on `wood/two-zone/dhw/summer_negative` reflects passive July heating from the 55 C wood tank, and charging the buffer tank at `-0.12 SEK/kWh` beats all-off by `1.52 SEK`.
5. **6h horizon (`probe_defg2.py` Part 4)**: `0.0000` SEK gap on all 9 `6h` cells (`plain`, `manual-valve-buffer`, `valve-storage` x `winter_typical`, `winter_extreme`, `flat`).
6. **Clamped split steps (`probe_defg2.py` Part 1)**: The 3 `space < 1.0 kW` steps on `caps_extra_clamped` (steps 22, 23, 79) all ran beside DHW with `space + dhw >= p_min = 1.0 kW`; `off_steps_clamped` had `0`.
7. **Module inventory (`d0_modules_audit.py`)**: 130/130 `d0-modules` parsed; only `optimizer.py` and `dhw_planner.py` import `scipy`.

## Harnesses

- `dev/audit/rounds/round13/D0/s1-twin/d0_modules_audit.py`
- `dev/audit/rounds/round13/D0/s1-twin/f1_dhw_twozone_continuation.py`
- `dev/audit/rounds/round13/D0/s1-twin/f2_resolved_candidates_cap.py`
- `dev/audit/rounds/round13/D0/s1-twin/f3_unclipped_pin_start_ranking.py`
- `dev/audit/rounds/round13/D0/s1-twin/f4_peak_tariff_hinge.py`

## Unfinished & Leads

- **Unfinished (`D0.M2`)**: Global `differential_evolution` / coarsened-DP outer bound across all 9 active modules; MILP/DP outer bound for `dhw_planner.py` + `dhw_charges.py:hold_to_the_hour`; closed-loop MPC realised money for `D0-s1-72` and `D0-s1-74`.
- **Leads**:
  - `D0-s3` (`dhw_charges.py:hold_to_the_hour`): Exploratory `winter_extreme` (`dhw_temperature=40.0`) DHW cost moved LP `16.8027` -> repair `17.7052` -> final `18.8482` SEK (`+12.2%`; flat `+1.9%`).
  - `D0-s1` (`optimizer.py:_solve_space`): 48h `manual-valve-buffer/winter_extreme` continuation gap `+2.7318` SEK (vs `+0.8178` flat) and `plain/winter_typical` `+0.9757` SEK in scratch run.
  - `D0-s3` (`optimizer.py:_co_optimize`): Single warm-start beat full `_dhw_space_starts` by `0.3978` SEK on `valve-storage`/`flow-setpoint-behind-valve` `winter_narrow`.
