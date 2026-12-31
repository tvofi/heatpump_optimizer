# Audit Round 13 — D0-s3-twin Report (`neon-high`)

- **Dimension:** `D0` (Price optimality)
- **Scope / Seat:** `D0-s3` (`D0-s3-twin`, independent twin; `exposure: ""`)
- **Baseline SHA:** `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Machine:** Linux x86_64 container, 4 vCPU, 15 GiB RAM (shared box; all wall/CPU/RSS numbers are `provisional: true`)
- **Known open at baseline:** `D0-s3-02` (not re-reported; see Non-findings — did not reproduce across 48 checked cells at `9b111749`)

## Summary

- **Findings (`D0-s3-71`..`D0-s3-73`, all `medium`, `bug`):**
  1. **`D0-s3-71` (`D0.M7`, `N-wrong-law`):** `_refill_price(prices)` (`custom_components/heatpump_optimizer/optimizer.py:3300`) has no `>= 0` floor. On 6h negative-price horizons where `p25 < 0` (`summer_negative` `+09h`, `_refill_price=-0.120`), `_terminal_cost` (line 3786) and `_deferred_energy_cost` (line 5751) invert sign and reward heat deficits, withholding `13.50 kWh` (`1.620 SEK` open-loop loss; buffer drained `42.93 -> 24.07 C`, `dec=-4.371 SEK`) on storage plants and `12.00 kWh` (`1.440 SEK`) on `plain`. Flat null `0.000000`. Patching `_refill_price` to `max(0.0, ...)` drives all open-loop losses to `0.0000`. On the 24h closed-loop MPC starting `00:00`, loss was `0.0000 SEK`.
  2. **`D0-s3-72` (`D0.M7`, `P2`):** `_deferred_energy_cost` (`optimizer.py:5706-5783`, feeding `predicted_savings`) omits `_buffer_survival` (`optimizer.py:3698-3735`), whereas `_terminal_cost` (`optimizer.py:3793,3802,3819`) discounts buffer thermal mass by `_buffer_survival`, contradicting `_terminal_cost`'s docstring ("so the plan and the reported savings agree"). Across 8 cases, `|terminal_cost - deferred_energy_cost|` ranges `0.221190-3.437679 SEK` (LOO mean `1.402575 SEK`); `plain` null is `0.000000 SEK`; `flat/shoulder/valve-storage/6h+18h` persists at `0.927120 SEK` (settlement-law defect, not price arbitrage). Discounting `buffer_tank_thermal_mass` by `_buffer_survival` drives all 8 gaps to `0.000000`.
  3. **`D0-s3-73` (`D0.M8`, `P4`):** On the 40-cell `regret_oracle.py grid --plane price-weather` sweep (`single-zone/dhw/plain/24h`, `plant-error 1.0`, 1 day), 24h rolling MPC incurs `MEAN regret=0.0201 2se=0.0226` with 4 nonzero cells (`summer_typical/winter_cold`: `0.2865`, `summer_negative/winter_mild`: `0.2663`, `summer_typical/winter_mild`: `0.2497`, `winter_typical/shoulder`: `0.0002`; 36 cells `0.0000`). In `finding_closed_loop_regret.py`, `summer_typical/winter_cold` (`C_real=15.8681`, `C_same=15.5815`, `regret=0.28655 SEK / 1.81%`, `d_obj=0.338815`) and `summer_negative/winter_mild` (`regret=0.266256 SEK`, `d_obj=0.213561`) beat `exec` on **both** money and full production objective while `flat/winter_cold` is `0.000000`. Widening `H` `24h -> 48h` drops `summer_typical/winter_cold` regret `0.286550 -> 0.015000 SEK` (`-94.8%`) while raising `summer_negative/winter_mild` to `0.758451 SEK` (`d_obj=0.546058`). (`summer_typical/winter_mild` greedy wins money `0.2497` but worsens objective, so only `st_wc` and `sn_wm` beat both.)

## Coverage

| Step | Enumerator | Universe | Examined | Not reached | Redispatched |
| --- | --- | ---: | ---: | --- | --- |
| `D0.M4` | `d0-grid` (4 seat profiles) | 1200 | 1200 | 0 | `C14`: `not_reached` (spans `s2`) |
| `D0.M5` | `d0-grid` (`flat`) | 300 | 300 | 0 | `C15`: `not_reached` (spans `s2`) |
| `D0.M6` | `d0-grid` (4 seat profiles) | 1200 | 1200 | 0 | `C1`-`C9`, `C11`: `examined`; `C10`: `not_reached` (partial); `C16`: `not_reached` (spans `s2`) |
| `D0.M7` | `d0-modules` | 130 | 130 | 0 | `C17`: `examined` (`s3` only) |
| `D0.M8` | `d0-grid` + `d15-installs` | 2401 | 40 | 2361 (grouped) | `C12`, `C13`, `C18`: `not_reached` (`install-1` bundle missing / `NO-READ`) |

### D0.M4 & D0.M5 — 1,200 `d0-grid` cells + 24 `coord_*` captures

- Exact set check: `Universe: 1200, Measured: 1200, Missing: 0, Extra: 0, Errors: 0, all_off_beats: 0`.
- Per-plant results (non-flat `180` cells + `flat` `60` cells each):
  - `plain` (240/240, `--polish-mode all`): `36` `gap > 0.01` (`28/180` non-flat, `8/60` flat), `7` with `gap > 0.01` and `gap_pct > 0.5%`, `max_gap=0.728544` (`0.58%`, `shoulder/winter_cold/two-zone/dhw/plain/48h`, `polish_prod`), `max_flat=0.436211` (`0.294%`, `flat/winter_cold/single-zone/no-dhw/plain/48h`, `polish_rand_4`), `18/36` have `step0_diff > 0.001`. Top 8 `plain` cells re-verified on `captured[-1:]`.
  - `valve-storage` (240/240; mixed polish then `--polish-mode none`): `0` real `gap > 0.01` (`max_gap=0.002800` on `flat/shoulder/single-zone/no-dhw/valve-storage/48h`). Four earlier `summer_negative/summer_warm` `neg_max` hits (`0.1365`/`0.2731`) were `call_idx=1/3` pre-cap-repair artifacts; re-checked on `captured[-1:]`, all 4 read `0.000000`.
  - `manual-valve-buffer` (240/240, `--polish-mode none`): `0` `gap > 0.01`, `max_gap=0.000016`, `max_flat=0.000000`.
  - `flow-setpoint-behind-valve` (240/240, `--polish-mode none`): `0` `gap > 0.01`, `max_gap=0.000016`, `max_flat=0.000000`.
  - `wood` (240/240, `--polish-mode none`): `1` `gap > 0.01` (`0.012794`, `0.325%` of `3.942`, `shoulder/shoulder/two-zone/no-dhw/wood/6h`, `bb_0.50x`, `step0_diff=0.0`), `max_flat=0.002519`.
- Total `d0-grid`: `37/1200` `gap > 0.01` (`29` non-flat, `8` flat), `7` `> 0.5%`, `nonflat_loo_mean_gap=-0.468416`, `flat_mean=-0.24442`.
- Coordinator captures (`24/24`, `--polish-mode all`): `4` `gap > 0.01`, `max_gap=0.060117` (`0.298%` of `20.169`, `coord_all_features/shoulder`), `coord_dhw/flat` `0.047979` (`0.102%`), `coord_all_features/summer_negative` `0.047413` (`1.319%` of `3.590`), `coord_all_features/flat` `0.014267` (`0.037%`), all `step0_diff=0.0`.
- Caveat (in `unfinished`): `manual-valve-buffer`, `flow-setpoint-behind-valve`, `wood`, and the resumed `valve-storage` tail ran `--polish-mode none` to finish within 10-min shell limits.

### D0.M6 — `C1`..`C9`, `C11` one-replan masking, and `C10` `Jr` valve-target attribution

| ID | Cell | M4 gap (%) | M6 `rp=2.0h` `gap0` / `s0` / `rp_s0` | M6 `rp=0.5h` `s0` / `rp_s0` |
| --- | --- | --- | --- | --- |
| `C1` | `coord_two_zone/summer_negative` | `0.00000 (0.000%)` | `0.00000 / 0.00000 / 0.00000` | `0.00000 / 0.00000` |
| `C2` | `coord_minimal/shoulder` | `0.00000 (0.000%)` | `0.00000 / 0.00000 / 0.00000` | `0.00000 / 0.00000` |
| `C3` | `coord_dhw/shoulder` | `0.00000 (0.000%)` | `0.00000 / 0.00000 / 0.00000` | `0.00000 / 0.00000` |
| `C4` | `coord_minimal/summer_negative` | `0.00421 (0.145%)` | `0.00421 / 0.00000 / 0.00000` | `0.00000 / 0.00000` |
| `C5` | `coord_dhw/summer_negative` | `0.00000 (0.000%)` | `0.00000 / 0.00000 / 0.00000` | `0.00000 / 0.00000` |
| `C6` | `coord_all_features/summer_typical` | `0.00008 (0.001%)` | `0.00008 / 0.01133 / 0.14592` | `0.01133 / 0.00000` |
| `C7` | `coord_all_features/summer_negative` | `0.04741 (1.319%)` | `0.04603 / 0.00000 / 0.67356` | `0.00000 / 0.00000` |
| `C8` | `coord_dhw/flat` | `0.04798 (0.102%)` | `0.00000 / 0.00000 / 0.00000` | `0.00000 / 0.00000` |
| `C9` | `coord_all_features/flat` | `0.01427 (0.037%)` | `0.00271 / 0.00000 / 0.00000` | `0.00000 / 0.00000` |

- `C10` partial (`not_reached` for unrun `2-day`, `0.5h` cadence, and remaining 4/7 two-zone loops): with missing `vt=None` mapped to `default_vt` (`mixing_valve_target or comfort_ceiling = 21.0`), `Jr` shifts are small:
  - `shoulder/winter_cold/two-zone/dhw/valve-storage/24h` (`d=1, pe=1.0, rp=2.0h`): `jr_no_vt=77.3378`, `jr_with_vt=77.0383`, `diff=+0.2995 (+0.389%)`, `bill=50.059`.
  - `shoulder/winter_cold/two-zone/dhw/flow-setpoint-behind-valve/24h` (`d=1, pe=1.0, rp=2.0h`): `jr_no_vt=77.3378`, `jr_with_vt=77.0383`, `diff=+0.2995 (+0.389%)`, `bill=50.0587`.
  - `shoulder/shoulder/two-zone/dhw/valve-storage/24h` (`d=1, pe=1.25, rp=2.0h`): `jr_no_vt=22.2580`, `jr_with_vt=22.1069`, `diff=+0.1511 (+0.683%)`, `bill=5.6619`.

### D0.M7 — 130 `d0-modules`, decomposition, terminal credit

- Static scan (`m7_decomp_terminal.py`): `130` modules, `88,721` LOC, `71` broad except handlers.
- DHW↔space decomposition (`16` cells: `shoulder,summer_negative,summer_typical,flat` × `shoulder` × `plain,valve-storage` × 2 zones): `decomp_coopt_calls=42`, `decomp_coopt_adopted=0`, `decomp_iter_max_gap=0.000000`, `decomp_ms_max_gap=0.036718`, `decomp_arm_off_stale_avail_count=0/16`.
- Terminal-credit defects: `D0-s3-71` and `D0-s3-72` above.

### D0.M8 — `regret_oracle.py` (`price-weather` + `d15-installs`)

- Stock `regret_oracle.py grid --repo . --plane price-weather`: `40/40` examined, `MEAN regret=0.0201 2se=0.0226 floor=0.0000 gap=0.0000` (see `D0-s3-73`).
- `regret_oracle.py installs --repo .`: `install-1 2026-10-14 round=10 steps=M1,M2,M3,M4,M6,M7` returns `not read: no --bundle for install-1`, `RESULT read=regret-installs universe=1 examined=0 value=NO-READ` (note `enumerate.py d15-installs` no longer refuses on the stripped export, though the bundle is absent). `C12`, `C13`, `C18` remain `not_reached`.
- `regret_oracle.py grid --plane price-weather --plant-error 1.25 --jobs 1` timed out at 10 min under shared-box load without output.

## Non-findings

1. **Known open `D0-s3-02` did not reproduce at `9b111749`:** `checked=48 worse_than_off=0` across 4 storage plants × 3 weathers × 2 zones × 2 dhw on `summer_negative` 24h (`_lower_bound_start` and `_lowest_arm` present at `optimizer.py:1978,2008,2033,4885`).
2. **Tightening L-BFGS-B `ftol` (`1e-6 -> 1e-9`) hurts closed-loop money (`D0.md` Trap #2):** on 5 `plain` 24h (`rp=2.0h`) loops: `shoulder/wc/tz=1/dhw` `-0.0222 SEK (-0.04%)`, `summer_typical/wc/tz=1/dhw` `+0.9620 SEK (+3.90%)`, `shoulder/wc/tz=0/no-dhw` `-0.0378 SEK (-0.10%)`, `flat/wc/tz=1/dhw` `-2.6164 SEK (-2.48%)`, `flat/wc/tz=0/no-dhw` `-2.1469 SEK (-2.93%)`.
3. **Raising `maxiter` `300 -> 1200` on top `plain` 48h cells is identical:** `shoulder` `126.18519622473467` (`nit=8, nfev=66`), `summer_typical` `56.04445634191216` (`nit=16, nfev=111`) — exits on `FACTR*EPSMCH` (`ftol=1e-6`).
4. **Dropping `warm_start` in `_solve_space` (`finding_coopt_warmstart.py`):** 9 cells, `nonflat_loo_mean_gap_obj=-0.104497`, `flat_gap_obj=+0.242625`, `positive_gaps=2`.
5. **`arm == _OFF` `_space_avail` freshness:** `16/16` tested in `m7_decomp_terminal.py`, `decomp_arm_off_stale_avail_count=0` (`rescope(guess)` sets it).
6. **`valve-storage` `neg_max` pre-repair artifact:** earlier `0.1365`/`0.2731` hits were `call_idx=1/3` (`captured[0]`); re-checked on `captured[-1:]`, all 4 cells read `0.000000`.
7. **`C10` `Jr` valve-target `None -> 0.0` artifact:** mapping missing `vt=None` to `default_vt=21.0` yields `0.389%-0.683%` diff (earlier `768.468` blowup came from mapping `None -> 0.0`).

## Timing / Contention Notes (`provisional: true`)

All runs occurred on a shared 4-vCPU, 15 GiB Linux x86_64 container; `load1` ranged from `2.44` to `10.234`, `swapins=0`. On `D0-s3-71` (6h horizon, 24 vars), `thread_factor` was `1.1945-1.2041` because `_multi_start_minimize` dispatches `run_in_order` threads when `len(bounds) < 64` (`optimizer.py:1657,1675`); on 24h/48h runs (`len(bounds) >= 64`), `thread_factor` was `1.0000-1.0107` (parallel `ProcessPoolExecutor` sweeps reported aggregate process-pool ratios `1.3116-2.6542`).

## Harnesses

- `dev/audit/rounds/round13/D0/s3-twin/d0_s3_common.py`
- `dev/audit/rounds/round13/D0/s3-twin/m4_m5_grid.py`
- `dev/audit/rounds/round13/D0/s3-twin/m6_mpc.py`
- `dev/audit/rounds/round13/D0/s3-twin/m7_decomp_terminal.py`
- `dev/audit/rounds/round13/D0/s3-twin/m8_oracle.py`
- `dev/audit/rounds/round13/D0/s3-twin/finding_neg_refill_price.py`
- `dev/audit/rounds/round13/D0/s3-twin/finding_deferred_survival.py`
- `dev/audit/rounds/round13/D0/s3-twin/finding_closed_loop_regret.py`
- `dev/audit/rounds/round13/D0/s3-twin/finding_coopt_warmstart.py`
