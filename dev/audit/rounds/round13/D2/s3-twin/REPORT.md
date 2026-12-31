# Audit Round 13 — D2-s3-twin (`D2.M3`, `D2.M4`)

- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Scope**: `D2-s3` (`[{"files":["**"],"steps":["M3","M4"]}]`)
- **Model**: `neon-high` (independent twin of `D2-s3`)
- **Machine**: `Linux-6.18.65-x86_64-with-glibc2.39`
- **Exposure**: none

## Coverage

| Step | Enumerator | Universe | Examined | Not reached | Redispatched |
|---|---|---:|---:|---|---|
| `D2.M3` | `python3 tools/audit/enumerate.py d2-identities --cells \| grep '^M3 '` | 260 | 260 | `[]` | `C1`: examined, `C2`: examined |
| `D2.M4` | `python3 tools/audit/enumerate.py d2-identities --cells \| grep '^M4 '` | 32 | 32 | `[]` | `C3`: examined |

### Redispatched Items (`C1`, `C2`, `C3`)

- **`C1` (`D2.M3`, true next-window continuation `[T, 2T]`)**: Executed across all 50 golden scenarios via `h_m3_terminal_credit.py` (sharded `0/3`, `1/3`, `2/3`; merged in `terminal_credit_50.json`), separating `dMoney_true` (energy + grid + residual window-2 end term) from `dComf_true` (comfort penalty).
  - Across all 50 cells: **`sign_flips_money = 0`**, `r_money` median `0.9587` (48 nonzero cells, range `0.2804..4.9079`). Only 2 cells flip sign on total objective (`cool_rainy_summer`, `shoulder`), both driven by comfort penalty.
  - The 7 `C1` cells:

| Cell | `d_term_model` | `d_money_true` | `d_money_no_end` | `d_end2_diff` | `d_comf_true` | `r_money` | `abs_err_money` |
|---|---:|---:|---:|---:|---:|---:|---:|
| `confidence_margins` | 16.291 | 17.273 | 17.306 | -0.034 | -1.757 | 0.9432 | 0.982 |
| `cool_rainy_summer` | 0.021 | 0.022 | 0.071 | -0.050 | -0.046 | 0.9516 | 0.001 |
| `direct_flow_carnot` | -77.610 | -44.750 | 0.000 | -44.750 | -694896.692 | 1.7343 | 32.860 |
| `mild_windy_rain` | 3.594 | 2.166 | 2.132 | 0.034 | -0.596 | 1.6592 | 1.428 |
| `precip_snow` | 3.553 | 2.140 | 2.107 | 0.034 | -0.591 | 1.6597 | 1.412 |
| `shoulder` | -1.659 | -0.730 | -0.626 | -0.104 | 1.249 | 2.2727 | 0.929 |
| `shoulder_two_zone` | -0.375 | -0.076 | -0.112 | 0.036 | -0.025 | 4.9079 | 0.299 |

  - `direct_flow_carnot`: the undersized 3 kW pump runs saturated for all 24 h of `[T, 2T]` in both arms (`d_money_no_end = 0.000`), leaving 57.7% of the end-state gap at `2T` (`d_end2_diff = -44.750`) while comfort penalty (`-694896.692`) dwarfs money by ~15,500x.
  - `shoulder` / `shoulder_two_zone`: modest absolute over-credit (`0.929` / `0.299` currency) because `_refill_price` uses raw p25 grid prices rather than PV-blended prices.
  - `capacity_curve` (`r_money=0.5512`, `-26.936`), `fuse_guard` (`r_money=0.5414`, `-28.706`), and `tariff_plus_two_zone` (`r_money=0.4626`, `-16.075`) under-credit due to the documented p25 spot refill law ignoring capacity charges and power caps.
- **`C2` (`D2.M3`)** & **`C3` (`D2.M4`)**: Full universes (260 and 32 cells) re-executed from scratch on baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894` with zero unreached items.

## Known Open Check

- **`D2-s3-06`** (`tariff.py`, `peak_cost` sums k smallest excesses): **did not reproduce** on baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. `m4_tariff_prices.py` printed `probe_d2_s3_06_peak_cost=400.0`, `probe_d2_s3_06_expected_largest=400.0`, `probe_d2_s3_06_expected_smallest=100.0`, `probe_d2_s3_06_reproduces=0` (`_exact_topk_sum` slices `np.sort(excess)[-k:]`).

## Findings (`D2-s3-71` .. `D2-s3-78`)

| ID | Step | Severity | Class | Symbol | Baseline | Perturbed | Harness |
|---|---|---|---|---|---:|---:|---|
| `D2-s3-71` | `D2.M4` | medium | `N-step-grid` | `price_model:covering_index` | `dropped_steps_hourly=4` (`15min=1`, `covers_now=0`) | `0` (`covers_now=1`) | `h_m4_dup_last_slot.py` |
| `D2-s3-72` | `D2.M4` | medium | `N-wrong-law` | `price_model:PriceShapeModel.sigma` | `min_sigma=-0.834305` | `+0.233465` | `h_m4_neg_sigma.py` |
| `D2-s3-73` | `D2.M4` | low | `N-silent-zero` | `price_model:extend_price_series` | `extended_mean_price=0.0` (null `-0.5`) | `-0.626984` | `h_m4_neg_extend_clamp.py` |
| `D2-s3-74` | `D2.M4` | medium | `N-wrong-law` | `tariff:_plateau_aware_topk_sum` | `fd_down=0.0` (`fd_up=20.0`) | `9.587131` (`fd_up=9.570868`) | `h_m4_topk_plateau_gap.py` |
| `D2-s3-75` | `D2.M4` | low | `N-missing-unit-scale` | `dhw_planner:shortfall_price` | `scale_ratio_001_vs_100=50.746269` | `1.0` | `h_m4_shortfall_scale.py` |
| `D2-s3-76` | `D2.M3` | medium | `N-duplicated-rule` | `optimizer:HeatPumpOptimizer._replay_end_state` | `end_slab_diff_k=0.4685` (`deferred=33.509667`, `savings=40.191819`) | `0.0` (`deferred=31.123467`, `savings=42.578019`) | `h_m3_space_only_approach_end.py` |
| `D2-s3-77` | `D2.M3` | medium | `N-wrong-law` | `ledger:book_metered` | `grid_fee_sek=0.25` (true `0.10`) | `0.10` | `h_m3_book_metered_none_spot.py` |
| `D2-s3-78` | `D2.M4` | low | `N-table-value` | `inputs:normalize_price_per_kwh` | `normalized_price=15.0` (null `c/kWh=0.15`) | `0.15` | `h_m4_cent_symbol.py` |

## Non-findings

- **`predicted-cost-sum`** (50/50 golden): `pc_worst_raw_err=0.0`, `pc_worst_horizon_sav_err=0.0`, `pc_worst_risk_err=1.2920386906` (`price_risk` rightly excludes risk premium from published cost).
- **`penalty-scaling`** (50/50 golden, `price_weight` in `[0.5, 1.0, 2.0, 5.0]`): `ps_worst_price_rel_err=1.906e-16`, `ps_worst_comfort_abs_err=1.137e-13`.
- **`gradient-fd`** (50/50 golden): interior worst relative error `8e-06` (`winter_two_zone_dhw`) on both descent and scoring; boundary-pinned `@p_max` checks on 4 capacity-tariff scenarios matched one-sided FD to `2.33e-12`.
- **`savings-identity`** (60/60 `layout × mixing_valve_mode × month`): `si_worst_opt_err=0.000e+00`, `si_worst_ledger_err=0.000000`, `si_upgraded_wrongly_stated=0`.
- **Money-scale invariance**: evaluating the same schedule across `S in {0.01, 0.1, 1.0, 10.0, 100.0}` gave `obj_S(x_1) = 110.658079605334` to 12+ digits; continuous `no_peak_no_cyc` solves matched to `3.8e-7 kW`. Basin jumps up to `2.34 kW` with capacity/cycling reflect non-convexity sensitivity to rounding noise.
- **Core M4 cells**: `price-folding` (16/16), `dst-and-month-days` (3/3), `capacity-peak-once` (8/8), `grid-fee-windows` (3/3), `currency-pv-export` (2/2), and `zero`/`neg_flat`/`neg_var`/`mixed` solves all passed with `0` failures.

## Leads

- `coordinator.py:covering_forecast_row` (owner `unknown`): calls `covering_index` with `last_span=None` (shares `D2-s3-71` seam if final forecast timestamp duplicates).
- `tank_memory.py:open_loop_plan_value` (owner `unknown`): calls `covering_index` with `last_span=None` (shares `D2-s3-71` seam if final timestamp duplicates).
- `tariff.py:_smooth_topk_sum` (owner `unknown`): bisection early-stop `abs(count - k) < 1e-6` introduces ~4% FD error at `eps=1e-4` (`9.59` vs `10.00`) and larger noise at `eps=1e-5` (`19.39` vs `3.97`).
