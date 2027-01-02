# Round 13 — D0-s2-twin (Price Optimality, Winter Profiles)

- **Seat:** `D0-s2-twin` (independent twin of `D0-s2`, model `neon-high`)
- **Dimension / Steps:** `D0` (`D0.M4`, `D0.M5`, `D0.M6`)
- **Axis (`profile`):** `winter_typical`, `winter_extreme`, `winter_narrow`, `winter_moderate`
- **Baseline SHA:** `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Machine:** Linux container (4 vCPU, 15 GiB RAM, Python 3.14, numpy 2.5.5, scipy 1.18.1, threads pinned to 1; all wall/CPU timings are **provisional** due to shared-box contention)
- **Known open at baseline:** `D0-s3-02` (no all-off start on negative-price storage plants) — did not fire on positive-price winter cells (`all_off_beats_prod=0/800`).

## Summary of Findings

| ID | Severity | Step | Symbol | Class | Peak Impact | Flat Null | MPC / Masking |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `D0-s2-71` | **high** | `D0.M4` | `optimizer.py:HeatPumpOptimizer._derive_hold_schedule` | `P4` | `0.560968` SEK-eq (`2.1472%`; max `3.9847%` at `winter_typical/shoulder`), `45/60` hits, `10` flip step 0 by `+6.0 kW` | `0/15` open (`0.000000`), `0/4` MPC (`0.0000`) | **Unmasked:** 24h MPC `+7.0481` SEK-eq (`+5.259%`, bill `55.75 -> 49.70`), `+1.9345` (`+1.700%`), `+1.2432` (`+0.900%`), `+1.1330` (`+0.986%`) |
| `D0-s2-74` | **medium** | `D0.M4` | `optimizer.py:_descend` | `P2` | `1.410879` SEK-eq (`0.9649%` on `wood`), `10/10` `winter_cold` hits (`0.107–1.411`), bill down `-9.25` (`wood`) / `-1.51` (`valve-storage`) / `-0.87` (`plain`) SEK/day | `plain`: `-0.045258`, `valve-storage`: `+0.121453`, `wood`: `+0.521024` (structural) | **Unmasked** on `winter_narrow/winter_cold/two-zone/dhw/wood/24h` (`open_gap=0.24903`, `step0=+1.30097 kW`, `replan_max_diff=3.35663 kW`, `replan_cost_diff=+1.13379 SEK`) |
| `D0-s2-72` | **low** | `D0.M4` | `optimizer.py:_run_plans` / `runs.py:299` | `P4` | `0.096120` SEK-eq (`0.3465%`); `0.095656` (`0.5609%`, starts `2->1`); `0.077072` (`0.0619%`, starts `4->4`); `0.039633` (`s0=+6.0 kW` on `winter_narrow` DHW) | `0/5 > 0.01` (max `0.007287` / `0.0075%`) | Masked (`0.0000`) on 2 shoulder 120m MPC loops (`winter_typical`, `winter_extreme`) + `flat` |
| `D0-s2-73` | **low** | `D0.M4` | `optimizer.py:_resolved_runs` / `_run_bounds` | `P2` | `0.040478` SEK-eq (`0.0304%`, `s0=+6.0 kW`, `dhw_same=false`); fixed-DHW raw polish `0.085310` (`s0=+1.54130 kW`) | **Fires on flat:** `0.012100` (`0.0114%`, `s0=+1.19415 kW`, `dhw_same=true`) | **Unmasked** fixed-DHW (`open_gap=0.08408`, `step0=+1.54130 kW`, `replan_max_diff=1.24267 kW`, `replan_cost_diff=+0.57023 SEK`) |

## Finding Details

### `D0-s2-71` (high) — `_derive_hold_schedule` chicken-and-egg suppression on `smart_write` storage installs
- **Root cause:** `optimizer.py:4968` requires `charging = (power > 0.5 * p_max) & (prices <= p40)` from the *fixed-valve-target* solve before proposing any valve-hold schedule. When `start_price > 0` (`0.1` default on `flow-setpoint-behind-valve`, or `cycling_cost >= 0.1` on `valve-storage`), charging into an unheld valve can lose to `start_price`, so the first solve chooses off (or low power) and suppresses the hold-schedule re-solve completely.
- **Distinct from `D0-s3-02`:** `D0-s3-02` is a missing all-off start on negative-price storage plants; here the fixed-target solve already picks all-off on positive winter prices, and that decision blocks proposing the valve hold.
- **Perturbation & proof (`f1_hold_schedule_coupling.py`):** Falling back to a price-only pre-peak hold schedule (`hold = before_peak & ~expensive`, leaving the earliest two cheap steps open) achieves `pert_residual=0.000000` on all `45/60` non-flat hits (`loo_min=0.016572`, `loo_max=0.560968`, `loo_mean_drop_best=0.207628`, `realizable=true`, `comfort_ok=true`), with `0/15` flat open-loop hits (`0.000000`) and `0/4` flat MPC hits (`0.0000`).
- **Closed-loop 24h MPC (`flow-setpoint-behind-valve`, two-zone, `no-dhw`, 6h horizon, executed `valve_targets` attributed in `Jr`):**
  - `winter_extreme/winter_cold` 30m: `gap_jr=+7.0481` (`+5.259%`), bill `55.75 -> 49.70` SEK/day, `vt` replans `7 -> 19 / 48`
  - `winter_extreme/winter_cold` 120m: `gap_jr=+1.2432` (`+0.900%`), bill `60.26 -> 58.35` SEK/day, `vt` replans `2 -> 5 / 12`
  - `winter_moderate/winter_cold` 30m: `gap_jr=+1.9345` (`+1.700%`), bill `56.25 -> 56.19` SEK/day, `vt` replans `7 -> 18 / 48`
  - `winter_moderate/winter_cold` 120m: `gap_jr=+1.1330` (`+0.986%`), bill `54.51 -> 52.68` SEK/day, `vt` replans `2 -> 6 / 12`
  - `flat/winter_cold` and `flat/shoulder` (30m & 120m): all `gap_jr=0.0000`, `vt 0 -> 0`.

### `D0-s2-74` (medium) — `_descend` omits `_with_continuation` on two-zone DHW solves
- **Root cause:** `_optimize_space_only` (`optimizer.py:5356-5358`) passes `move_starts=partial(_with_continuation, ...)` whenever `several_zones` and `not nzone_active` to smooth rounded two-zone comfort corners (`R9-F2.1`). Its DHW sibling `_descend` (`optimizer.py:271-272`) passes only `_with_group_continuation` for `nzone_active` and `{}` otherwise, and `_with_continuation` (`optimizer.py:1584`) hardcodes empty `args=()`.
- **Perturbation & proof (`f4_dhw_continuation.py` + `m4_deep_audit.py --probe dhw_cont`):** Forwarding `args=(dhw_plan,)` and wiring `_with_continuation` into `_descend` lowers objective across `10/10` `winter_cold` two-zone DHW cells spanning all 5 plants (`loo_min=0.106762`, `loo_max=1.410879`, `loo_mean_drop_best=0.385311`; all `f4` runs `dhw_same=true`, `realizable=true`, `comfort_ok=true`, `pert_residual=0.0`):
  - `winter_narrow/wood`: `1.410879` (`0.9649%`, `s0=+1.50307 kW`, cost `77.85 -> 82.54`)
  - `winter_moderate/wood`: `0.718034` (`0.6493%`, `s0=+0.66440 kW`, cost `64.21 -> 54.96`, **`-9.25` SEK/day**)
  - `winter_typical/valve-storage`: `0.674559` (`0.6637%`, cost `48.14 -> 46.63`, starts `7 -> 5`)
  - `winter_typical/flow-setpoint-behind-valve`: `0.602518` (`0.5867%`, cost `49.03 -> 47.89`)
  - `winter_typical/plain`: `0.351355` (`0.4682%`, cost `55.00 -> 54.13`)
  - `winter_extreme/plain`: `0.335510` (`0.3058%`, cost `93.13 -> 92.20`)
  - `winter_extreme/wood`: `0.290832` (`0.2211%`, cost `69.56 -> 69.14`)
  - `winter_extreme/valve-storage`: `0.278646` (`0.1950%`, starts `8 -> 7`)
  - `winter_typical/manual-valve-buffer`: `0.109585` (`0.1078%`, cost `48.14 -> 47.26`)
  - `winter_typical/wood`: `0.106762` (`0.1141%`, cost `39.24 -> 39.14`)
- **Flat null:** `plain` `-0.045258` (`-0.0490%`), `valve-storage` `+0.121453` (`+0.0946%`), `wood` `+0.521024` (`+0.4536%`). Consistent with a structural `P2` omission (keep original starts alongside moved starts so `flat/plain` does not regress).
- **Masking:** On `winter_narrow/winter_cold/two-zone/dhw/wood/24h`, one-replan masking (`m6_masking_10.jsonl`) confirmed `open_gap=0.24903`, `step0=+1.30097 kW`, `replan_max_diff=3.35663 kW`, `replan_cost_diff=+1.13379 SEK`, `masked_after_replan=false`.

### `D0-s2-72` (low) — `_run_plans` omits zero-below-floor candidate while `runs.commit` locks terminal energy
- **Root cause:** `runs.py:299` penalizes terminal energy balance past `±f*dt/2` (`±0.125 kWh` at `f=1 kW, dt=0.25 h`), refusing masks that drop a small sub-floor run (e.g. `0.530 kWh`). Meanwhile `_projection` and `_run_plans` (`optimizer.py:567-608`) only lift sub-floor steps upward to `floor`, never offering the zeroed-below-floor candidate.
- **Perturbation & proof (`f2_commit_zero_floor.py`):** Appending the realizable zeroed-below-floor candidate in `_run_plans` lowers objective on `9/24` non-flat cells (`3 > 0.01`: `0.096120`, `0.095656`, `0.077072`; plus `0.039633` flipping `s0: 0 -> 6 kW` on `winter_narrow/winter_cold/single-zone/dhw/flow-setpoint-behind-valve/24h`), all `realizable=true`, `comfort_ok=true`, `pert_residual=0.0`.
- **Flat null & MPC:** `0/5` flat cells `> 0.01` (`max=0.007287` / `0.0075%`). Both shoulder 120m MPC loops (`winter_typical`, `winter_extreme`) and `flat/shoulder` returned `gap_jr=0.0000` (`starts=0->0`), so calibrated `low`.

### `D0-s2-73` (low) — `_run_bounds` ignores concurrent DHW draw inside `_resolved_runs`
- **Root cause:** `_run_plans` (`optimizer.py:602`) marks `other > 0.0` steps `forced=1.0`, recognizing DHW already runs the compressor. Its sibling `_run_bounds` (`optimizer.py:611-625`) ignores `other` and pins `space[0]=0.0` to `(0.0, 0.0)` beside `4.459 kW` DHW.
- **Perturbation & proof (`f3_run_bounds_dhw_headroom.py`):** Freeing `other >= floor - 1e-9` steps across `[lo[i], hi[i]]` inside `_resolved_runs` yields `0.040478` SEK-eq (`0.0304%`, `s0=+6.0 kW`, `dhw_same=false`, `realizable=true`, `comfort_ok=true`, `pert_residual=0.0`) on `winter_narrow/winter_cold/single-zone/dhw/flow-setpoint-behind-valve/24h`; fixed-DHW raw polish gave `0.085310` (`s0=+1.54130 kW`), and one-replan masking gave `open_gap=0.08408`, `replan_max_diff=1.24267 kW`, `replan_cost_diff=+0.57023 SEK`, `masked_after_replan=false`.
- **Flat null (`D0.md` step 5):** Also fires on `flat/winter_cold/single-zone/dhw/flow-setpoint-behind-valve/24h` (`0.012100` / `0.0114%`, `s0=+1.19415 kW`, `dhw_same=true`, `pert_residual=0.0`), proving a structural `P2` sibling-predicate mismatch rather than a price-spread-only defect.

## Coverage & Non-Findings

| Step | Enumerator | Universe | Examined | Not Reached | Redispatched |
| --- | --- | ---: | ---: | --- | --- |
| `D0.M4` | `python3 tools/audit/enumerate.py d0-grid` | 1200 | 800 | 20 `48h` `(price, weather)` groups (`400` cells) | `C12: examined` |
| `D0.M5` | `python3 tools/audit/enumerate.py d0-grid` | 1200 | 500 | 75 unmatched `24h` flat tuples + 20 `48h` groups (`700` cells) | `C13: examined` |
| `D0.M6` | `python3 tools/audit/enumerate.py d0-grid` | 1200 | 800 | 20 `48h` `(price, weather)` groups (`400` cells) | `C1..C9, C11: not_reached (D0-s3)`; `C10: not_reached (3/115 partial)`; `C14: examined` |

- **Coordinator captures:** `24/24` winter (`max_gap_obj=0.013139` / `0.1021%`, `step0_diff=0.0` on `24/24`, `obj_match_err=0.0`) vs `6/6` flat (`max=0.018949` / `0.1507%`). Three winter captures (`coord_all_features/winter_typical`, `coord_two_zone/winter_extreme`, `coord_two_zone/winter_moderate`) logged L-BFGS-B `ABNORMAL:` with `gap <= 0.000927`.
- **6h grid race:** `400/400` winter (`gaps>0.05=0`, `max=0.004753` / `0.0118%`, `obj_match_err=0.0`, `all_off_beats_prod=0`) vs `100/100` flat (`max=0.004413` / `0.0087%`).
- **24h grid race:** `400/400` winter (`gaps>0.05=11`, `gaps>1%=0`, `max=0.096071` / `0.2059%`, `obj_match_err=0.0`, `all_off_beats_prod=0`) vs `25/100` flat (`4/25 > 0.05`, `max=0.121470` / `0.1147%`, `wood 0.099213` / `0.3409%`). One-replan masking ran on `11/11` winter gap cells `> 0.05`: `9/11` masked (`step0_diff=0.0`), `2/11` unmasked (`D0-s2-73` and `D0-s2-74`).
- **`D0.md` step-4 plant invariants (`800/800` winter cells):**
  - `6h`: `manual-valve-buffer != plain` on `20/80` (`winter_cold 16/16`, `shoulder 4/16`); `flow-setpoint-behind-valve` leaves min (`p_max > 1.05`) on `10/80`.
  - `24h`: `manual-valve-buffer != plain` on `64/80` (`winter_cold`, `winter_mild`, `shoulder`, `summer_cool` all `16/16`; `summer_warm 0/16`); `flow-setpoint-behind-valve` leaves min on `50/80`.
- **`C10` valve-target attribution (`m6_mpc_masking.py --mode c10-matrix --indices 96,98,99`):** On `flow-setpoint-behind-valve` two-zone `no-dhw` 24h 120m MPC, omitting executed `valve_targets` from `Jr` replay shifts `Jr` by `+0.2887` (`+0.310%`, `vt_steps_active=40/96`) at `plant_error=1.0`, **`+7.5171` (`+4.454%`, `vt_steps_active=48/96`, `below_kh=0.83475`)** at `plant_error=1.25`, and `0.000%` on `flat` (`vt_steps_active=0`).
- **`cap_repair` probe (`deep_cap_repair_wc.jsonl`):** `0/24` `winter_cold` `no-dhw` 24h storage-plant cells triggered `_cap_tighten_starts`.

## Unfinished & Leads

- **Unfinished:** All `400` `48h` winter grid cells (`D0.M4/M5/M6`); `75/100` `24h` flat null tuples (`D0.M5`); `112/115` `c10-matrix` runs including `valve-storage` index `36` (10-min timeout under `load1=8.4`) and 2-day loop index `97` (`D0.M6`); `m4_global_de.py` (outer DE bound); remaining `D0-s2-71` MPC cases (`winter_typical/winter_cold`, `winter_narrow/shoulder`, `winter_typical/shoulder`) and `D0-s2-74` 24h closed-loop MPC; `m4_deep_audit.py --probe valve_hold` (stopped after 1 row, `gap=0.0031`).
- **Leads:**
  - `D0-s3`: test `D0-s2-71..74` mechanisms on `summer_typical`, `summer_negative`, `shoulder`, and `flat` (including `C1..C9`).
  - `unknown`: investigate why three `winter_narrow/shoulder/two-zone/no-dhw/{valve-storage,manual-valve-buffer,wood}/24h` solves exited L-BFGS-B at `nit=1, nfev=5` (losing `0.047–0.065` SEK-eq at the end of the horizon vs `bb_cap_0.35`, mind `#1293`).

## Resume 2 Final Addendum (M4/M5/M6 1200/1200, C10 115/115, mask48 17/17, DE 45/45, f1/f4 MPC)

- **Model:** `gemini` | **Baseline SHA:** `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Artifacts (`resume2/`):** `g48_results.jsonl` (400/400), `f24_results.jsonl` (100/100), `f48_results.jsonl` (100/100), `de_results.jsonl` (45/45), `c10_results.jsonl` (115/115 raw rows), `mask48_results.jsonl` (17/17), `f1_mpc_rem.jsonl` (6/6), `f4_mpc.jsonl` (7/7), `f4_48h.jsonl` (6/6); companion harness `f4_dhw_cont_mpc.py`.

### Coverage Totals
- **`D0.M4` (`1200/1200`, `C12: examined`):** `g48_results.jsonl` (`400/400`, `--quick-48h` pruned seeds, `0` errors, `all_off_beats_prod=0`, `gaps>0.05=17`, `max=1.574154` / `0.6183%` at `winter_extreme/winter_cold/two-zone/dhw/wood/48h`; 48h invariants: `manual-valve-buffer!=plain` `80/80`, `flow-setpoint-behind-valve` leaves min `54/80`). `de_results.jsonl` (`45/45`, `0` errors: non-flat `30`, `>0.1=7`, max `0.683508` / `0.425%` at `winter_narrow/winter_cold/two-zone/dhw/valve-storage/24h`; flat `15`, `>0.1=2`, max `0.140544` / `0.1095%`; DE beat dense on 1 cell: `winter_extreme/winter_cold/two-zone/dhw/wood/24h` by `0.216146`, `feas=True`).
- **`D0.M5` (`1200/1200`, `C13: examined`):** `f24_results.jsonl` (`100/100`, `0` errors, `gaps>0.05=11`, max `0.179253` / `0.2604%` at `flat/winter_cold/single-zone/no-dhw/plain/24h`) and `f48_results.jsonl` (`100/100`, `0` errors, `gaps>0.05=5`, max `0.092246` / `0.0431%` at `flat/winter_cold/two-zone/dhw/wood/48h`). Note: earlier interim addendum noted `f48` unrun; with `f48` measured, `13/17` `48h` winter gaps `>0.05` exceed the `f48` max (`0.092246`).
- **`D0.M6` (`1200/1200`, `C10: examined`, `C14: examined`; `C1..C9, C11: not_reached (D0-s3)`):**
  - **48h one-replan masking (`mask48_results.jsonl`, `17/17`):** `step0_differs=4`, `masked_after_replan=8`, `unmasked=9`. All `4` `step0_differs` are `two-zone/dhw` (`winter_extreme/wood` `open=1.57415, s0=+0.25041`, `winter_typical/wood` `open=0.53781, s0=+0.43452`, `winter_narrow/valve-storage` `open=0.83907, s0=-0.07949`, `winter_narrow/manual-valve-buffer` `open=0.78943, s0=+0.3236`). Five additional cells (`two-zone/dhw/plain` plus four `flow-setpoint-behind-valve` DHW cells) had `|step0_diff|<=0.00127` yet diverged by step 1/replan (`masked_after_replan=false`).
  - **`C10` matrix (`c10_results.jsonl`, `115/115`, `0` errors):** `has_valve_targets=37/115` (`0` on flat controls), `0` nonzero `Jr` diffs when `has_valve_targets=False`. Peak shift: **`+17.1796` SEK-eq (`+8.578%`)** at `winter_typical/winter_cold/two-zone/no-dhw/valve-storage/24h` (`d=1, cad=120m, err=1.25, vt_steps=56, below_kh=1.26049`); **`+7.9503` (`+5.783%`)** at `two-zone/dhw/flow-setpoint-behind-valve` (`err=1.25`); **`+7.5171` (`+4.454%`)** at `two-zone/no-dhw/flow-setpoint-behind-valve` (`err=1.25`); **`+1.2079` (`+0.741%`)** at `d=2` `valve-storage` (`err=1.0`).

### Finding MPC / 48h Follow-Ups (IDs `D0-s2-71..74` Unchanged)
- **`D0-s2-71` remaining MPC (`f1_mpc_rem.jsonl`, `6/6` -> `10/10` non-flat + `4/4` flat complete):**
  - `winter_typical/winter_cold`: 30m `gap_jr=+3.3128` (`+3.402%`, bill `41.08->39.92`, `vt 7->14/48`), 120m `+0.4002` (`+0.408%`, bill `38.82->38.36`).
  - `winter_narrow/shoulder`: 30m **`-0.8758`** (`-2.536%`, bill `3.84->6.30`, `vt 2->14/48`), 120m `+0.4123` (`+1.187%`, bill `5.08->5.97`).
  - `winter_typical/shoulder`: 30m **`-0.2007`** (`-0.934%`, bill `3.25->3.36`), 120m `+0.4652` (`+2.182%`, bill `3.25->3.10`).
  - Takeaway: all `6/6` `winter_cold` runs are strongly positive (`+0.40` to `+7.05`), while naive price-only holds regressed on low-bill `shoulder` at 30m cadence — any fix should evaluate the hold candidate alongside the original no-hold plan.
- **`D0-s2-74` 48h open-loop (`f4_48h.jsonl`, `6/6`):** `winter_extreme/wood` **`3.414169` (`1.3410%`, `s0=+0.66401`, `dhw_same=False`, `feas=True`, `res=0.0`)**, `winter_narrow/manual-valve-buffer` **`2.561241` (`0.8916%`, `s0=+0.32717`, `dhw_same=True`, `feas=True`)**, `winter_narrow/valve-storage` **`2.208581` (`0.7727%`, `s0=+0.08201`, `dhw_same=True`, `feas=True`)**, `winter_typical/wood` **`1.109490` (`0.6282%`, `s0=+1.30606`, `dhw_same=True`, `feas=True`)**, `winter_extreme/plain` `0.432486` (`feas=False`), `flat/wood` **`1.848714` (`0.8641%`, `s0=+0.53477`, `dhw_same=True`, `feas=True`, `res=0.0`)**.
- **`D0-s2-74` closed-loop 24h 120m MPC (`f4_mpc.jsonl`, `7/7`):** `winter_narrow/wood` `+1.5960` (`+1.168%`, bill `76.22->75.86`), `winter_moderate/wood` `+0.2881` (`+0.280%`, bill `58.55->59.27`), `winter_typical/valve-storage` `+0.7923` (`+0.831%`, bill `53.32->50.46`), `winter_typical/plain` `+0.8174` (`+1.203%`, bill `52.92->52.12`); flat nulls `wood` `+1.4994` (`+1.351%`, bill `75.83->72.14`), `valve-storage` `+0.1911` (`+0.155%`), `plain` `+1.0799` (`+1.182%`). Confirms a real structural `P2` sibling omission across both winter and flat prices.

### Remaining Obstacles / Out-of-Scope
- `C1..C9, C11`: belong to `D0-s3` (`summer_negative`, `shoulder`, `summer_typical`, `flat` coord cells).
- `g48` used `--quick-48h` pruned challenger seeds (full unpruned 48h seed sweep omitted for runtime budget).
- `m4_deep_audit.py --probe valve_hold` (stopped after 1 row, `gap=0.0031`) and `--probe commit_runs` (2 inline cells only) were not widened.
- `m6_mpc_masking.py --mode closed-loop` (30 extra prod-vs-challenger 48-replan two-zone DHW runs) was not run separately; `C10` and `D0-s2-71/74` MPC are covered by `c10-matrix` (`115/115`), `f1_hold_schedule_coupling.py` (`14/14`), and `f4_dhw_cont_mpc.py` (`7/7`).
