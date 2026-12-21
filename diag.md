# R12-SEAM-solver-objective diagnostic (`707b8abfc0`)

- Status: `diag` (design revision required for `#4658`; also documents 1 pre-existing cap bug exposed by `#4658` and 4 stale/sensitive checks in `tests/features_plan.py`).
- Head measured: `707b8abfc0bda680d28db51c7b3045d4cc3f75e7`
- Branch commits since `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:
  - `d0e99a6ecf` `fix(solver): implement R12-SEAM-solver-objective`
  - `8bd35f9905` `test(solver): claim 26 golden drifts, update optimality cert claims, kill 4 mutant survivors`
  - `707b8abfc0` `fix(solver): pass tail_floor by keyword and update _rh_settle stub`
- Approved design: `refs/heads/design/r12-seam-solver-objective` (`a89032dab0daa943bd4651ff60949ef323c52a01`).
- Environment: Linux x86_64, `numpy 2.5.5`, `scipy 1.18.1`, `OPENBLAS_NUM_THREADS=1` for split `features_plan.py` diagnostics.

## Summary

| Suite / check | Result | Root cause | Classification |
|---|---|---|---|
| `tests/backtest.py:379` (`typical - flat > 1.0`) | FAIL (`typical -1.58` vs `flat +0.86`, diff `-2.44`) | `#4658` couples `plan_price_fn(min(upper, lower))` to all stores including `buffer` (`38.28 kWh_th` deficit, `cop_buf=1.17`) and `slab`; endogenous `d(rp)/d(lo)` drives `V=750` into net surplus (`+3.26 kWh`) parked at kink `18.98 C`. Excluding `buffer` (`ENV-ONLY`) still gives `-0.11` vs `+0.86` (`-0.97`). | Design conflict (`#4658`) |
| `tests/backtest.py:385` (`extreme > typical`) | FAIL (`extreme -1.68` vs `typical -1.58`, diff `-0.10`) | Same `#4658` mechanism: `V=750` buys `+15.03 kWh` (`+27.04 SEK`) to lift `lo` from `17.46` to kink `18.98 C` (`dE=+12.42`). | Design conflict (`#4658`) |
| `tests/features_plan.py:2429` (`choice is live`) | FAIL (`[[19.897547, 19.992759], [24.505118, 24.505585]]`) | `#4658` flipped `-1.0 C` cold-day commit margin by `0.000467` (`24.505955` vs `24.505168` without `#4658`). Main invariant at `:2416` passes. | Witness sensitivity |
| `tests/features_plan.py:3785` (`branched <= unbranched`) | FAIL (`27.660444 > 27.563043`) | Line `:3787` compares raw `objective_value` instead of `_sco_rank` (`objective_value + dhw_breach_cost`). `operand` eliminated a `986.058351` DHW breach (`27.660444 + 0.0` vs `27.563043 + 986.058351`). `#4590` `rp_cache` had zero effect. | Stale test assertion |
| `tests/features_plan.py:4227` (`clamped floor`) | FAIL (`over=12`, `sub=0`, `space=166.500`, `max_tot=3.500 > 3.0`) | `optimizer.py:599` subtracts unprojected `dhw_plan` (`[2.8, 1.8529, 1.8055, 2.8, 1.8]`) from `power_caps_extra` (`3.0`), unlike `:624` which projects before subtracting from `p_max`; `_realize_joint` (`:184-185`) projects DHW up to `p_min=3.0` without re-clipping `space` against `power_caps_extra`. With `#4658` disabled: `over=0`, `space=114.000`. | Real pre-existing bug exposed by `#4658` |
| `tests/features_plan.py:6703` (`combi store at 0 C`) | FAIL (`calls [9.064, 9.15]`, `published [9.150009360557966]`, `unpriced [25.94376239005065]`) | Caused by `#4451` (not `#4658`). Both candidates dropped from `14.988 / 18.874 K` to `9.0644 / 9.15 K`. Test checks single-step max shortfall (`0.086 K > 0.05`); production ranks on summed `dhw_breach_cost + objective_value` (`23060.3 + 9.95` vs `35716.8 + 11.328`). | Stale test proxy |
| `tests/features_plan.py:6864` (`_co_optimize` 120 L tank) | FAIL (`priced=True` and `priced=False` both adopt) | `#4658` + `#4451` combined shifted `inc_obj=12.9862`, `cand_obj=12.9773` (candidate cheaper by `0.0089`). Disabling either restores the reversal witness. | Witness sensitivity |

## 1. `tests/backtest.py` (2/25 failed, `BT_RC=1`)

Exact failing output:

```
  FAIL storage pays where the spread is wide, beyond any arm asymmetry  [typical -1.58 vs flat null +0.86 SEK/day at 750 L]
  FAIL and an extreme spread is worth more than a typical one  [extreme -1.68 vs typical -1.58 SEK/day]
2 of 25 BACKTEST CHECKS FAILED
```

All 18 scenario checks, 3 comfort checks, and 2 wood-furnace checks passed.

### Implementation matches `design.md` item 5

`custom_components/heatpump_optimizer/heat_price.py:139-193` and `custom_components/heatpump_optimizer/optimizer.py:3675-3702,4009-4099,6355-6404` implement `design.md` item 5 as written:

- `p_deferred = p25`, `p_immediate = p50` (`mean(prices)` is strictly higher and worsens the effect: `1.4596` vs `1.1500` on `winter_typical`, `2.8708` vs `1.8000` on `winter_extreme`).
- `margin_k = max(0.0, min(upper_end, lower_end) - tail_floor)` (`two_zone=True`).
- `plan_refill_price` is passed to `row_cost(term_values, plan_refill_price)` and multiplies all store deficits (`upper`, `lower`, `slab`, and `buffer`).

### Parameters on `_storage_arm` (`winter_cold`, `two_zone=True`, `dhw=False`, `buffer_max_temperature=70.0`, `mixing_valve_mode="manual"`)

- `tail_floor = 16.5`, `u_eff = 0.1900`, `c_env = 12.5000`, `margin_scale_k = 2.484 K`, kink `tail_floor + margin_scale_k = 18.984 C`, `cop_end = 1.84`.
- `V=99`: `buf_cap = 24.52 C`, `c_buf = 0.115 kWh/K`, `buf_def@26 C = 0.00 kWh_th`, `cop_buf = 1.84`.
- `V=750`: `buf_cap = 70.00 C`, `c_buf = 0.870 kWh/K`, `buf_def@26 C = 38.28 kWh_th` (`32.72 kWh_el` at `cop_buf = 1.17`).
- `winter_typical`: `p25 = 0.9075`, `p50 = 1.1500`, `mean = 1.4596`, slope `0.0976/K`; `slope * buf_def / cop_end = 2.03 SEK/K`, `slope * buf_def / cop_buf = 3.19 SEK/K`.
- `winter_extreme`: `p25 = 1.2000`, `p50 = 1.8000`, `mean = 2.8708`, slope `0.2415/K`; `slope * buf_def / cop_end = 5.03 SEK/K`, `slope * buf_def / cop_buf = 7.90 SEK/K`.
- `flat` (null): `p25 = p50 = mean = 1.2000`.

### Ablation (`dis=True` patches `heat_price.refill_price_fn -> None`; `ENV-ONLY` holds `buffer` at `p25` and applies `plan_price_fn` to `upper`/`lower`/`slab` only)

| Variant | Profile | V | cost | kWh | up | lo | slab | buf | dE (r, s, b) | rp | set25 | set50 | obj | gain(p25) | gain(p50) |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|
| `#4658` off | `winter_typical` | 99 | 57.13 | 65.04 | 17.43 | 17.69 | 20.60 | 20.96 | -20.58 (-18.13, -1.99, -0.46) | 1.059 | 67.30 | 70.01 | 83.04 | +2.93 | +2.14 |
| `#4658` off | `winter_typical` | 750 | 51.23 | 61.80 | 17.08 | 17.26 | 19.72 | 26.02 | -26.60 (-21.10, -6.39, +0.89) | 1.094 | 64.36 | 67.87 | 109.95 | | |
| `707b8abfc0` | `winter_typical` | 99 | 64.68 | 72.44 | 18.67 | 18.57 | 21.79 | 19.88 | -7.07 (-10.45, +3.97, -0.59) | 0.948 | 68.17 | 69.11 | 83.66 | -1.58 | -0.22 |
| `707b8abfc0` | `winter_typical` | 750 | 71.36 | 78.38 | 19.52 | 18.98 | 22.20 | 28.74 | +3.26 (-6.02, +6.02, +3.25) | 0.908 | 69.75 | 69.32 | 112.69 | | |
| `ENV-ONLY` | `winter_typical` | 99 | 64.68 | 72.44 | 18.67 | 18.57 | 21.79 | 19.88 | -7.07 | - | 68.17 | - | - | -0.11 | - |
| `ENV-ONLY` | `winter_typical` | 750 | 66.30 | 74.23 | 18.91 | 18.59 | 21.59 | 28.03 | -4.02 | - | 68.28 | - | - | | |
| `#4658` off | `winter_extreme` | 99 | 92.69 | 70.21 | 18.89 | 18.08 | 21.62 | 24.30 | -8.91 (-11.94, +3.12, -0.08) | 1.417 | 98.51 | 101.42 | 118.32 | +5.70 | +3.58 |
| `#4658` off | `winter_extreme` | 750 | 82.74 | 64.96 | 18.26 | 17.46 | 20.73 | 27.96 | -15.42 (-16.66, -1.34, +2.57) | 1.568 | 92.81 | 97.84 | 152.02 | | |
| `707b8abfc0` | `winter_extreme` | 99 | 99.83 | 74.01 | 19.61 | 18.68 | 22.43 | 22.33 | -0.24 (-7.09, +7.16, -0.31) | 1.273 | 99.99 | 100.07 | 120.53 | -1.68 | +2.46 |
| `707b8abfc0` | `winter_extreme` | 750 | 109.78 | 79.99 | 20.33 | 18.98 | 22.95 | 32.20 | +12.42 (-3.59, +9.74, +6.27) | 1.200 | 101.67 | 97.61 | 158.05 | | |
| `ENV-ONLY` | `winter_extreme` | 99 | 99.83 | 74.01 | 19.61 | 18.68 | 22.43 | 22.33 | -0.24 | - | 99.99 | - | - | +3.49 | - |
| `ENV-ONLY` | `winter_extreme` | 750 | 98.72 | 73.85 | 19.84 | 18.35 | 22.39 | 29.99 | +3.39 | - | 96.51 | - | - | | |
| both | `flat` (null) | 99 | 94.31 | 78.59 | 21.00 | 19.91 | 23.69 | 22.06 | +15.74 (+2.60, +13.47, -0.34) | 1.200 | 84.03 | 84.03 | 104.57 | +0.86 | +0.86 |
| both | `flat` (null) | 750 | 101.38 | 84.48 | 21.06 | 19.65 | 23.68 | 39.85 | +27.89 (+1.58, +13.39, +12.92) | 1.200 | 83.17 | 83.17 | 138.91 | | |

Key findings:

1. Both `V=750` winter solves under `707b8abfc0` park `lo = 18.98 C` (exact kink `18.984 C`), spending `+20.13 SEK` (`+16.58 kWh`) on `winter_typical` and `+27.04 SEK` (`+15.03 kWh`) on `winter_extreme` to push `rp` down to `p25` across the entire `38.28 kWh_th` buffer deficit (`3.19 SEK/K` typical, `7.90 SEK/K` extreme phantom gradient from `d(rp)/d(lo)`).
2. Even excluding `buffer` (`ENV-ONLY`), `winter_typical` still gets `gain(p25) = -0.11` vs `flat = +0.86` (`-0.97 < +1.0`), because `room + slab` still carries `d(rp)/d(lo)` and pushes `V=750` from `61.80 -> 74.23 kWh` (`+15.07 SEK` for `+22.58 kWh_th`, marginal `1.23 SEK/kWh_el > p50 = 1.15 > p25 = 0.907`).
3. `tests/backtest.py:361` settles symmetrically at `p25`, creating an objective-vs-settlement mismatch when `#4658` prices deficits above `p25` and drives `V=750` to net surplus (`dE = +3.26` / `+12.42`).
4. Corroboration in `8bd35f9905` (`tests/optimality.py`): the starved-budget check (`:161-170`) was lowered from `c0 <= c3 * 0.95` (raw bill) to `r.objective_value <= r3.objective_value * 0.99` (`65.56` vs `65.75`, 0.3% bill gap), and `_CERT_CLAIMS` added new gaps from `#4658`'s `margin_scale_k` kink:
   - `one|winter_typical|winter_cold`: re-polish `+0.2435%`, ladder `+0.0879%`
   - `dhw|one|shoulder|winter_cold`: re-polish `+0.8420%`, ladder `+0.9171%`

## 2. `tests/features_plan.py` (5 failures observed)

Executed across lines `1-7325` and `7628-7982` (split runs with `OPENBLAS_NUM_THREADS=1` after full single-process runs hit the 10-minute command timeout). Lines `7326-7627` (`R11-NIGHTLY-COLD-RANK P2` coil self-pricing checks) did not complete within the timeout. All `R12 #4590` checks (`:7911-7982`) passed.

1. **Line `2429` (`and the choice is live`)**:
   - Output: `[[[19.897547, 19.992759], [24.505118, 24.505585]]]`
   - Ablation (`clamp_planned_levels=False`):
     - `dis4658=False, dis4451=False`: `live=False`, `mild [[19.897547, 19.992759]]`, `cold [[24.505118, 24.505585]]`
     - `dis4658=True, dis4451=False`: `live=True`, `mild [[20.03653, 20.100876]]`, `cold [[24.505955, 24.505168]]`
     - `dis4658=False, dis4451=True`: `live=True`, `mild [[24.469489, 24.468922], [24.333243, 24.333243]]`, `cold [[30.188378, 30.076576], [30.024126, 30.017348]]`
     - `dis4658=True, dis4451=True`: `live=True`, `mild [[24.474909, 24.460794], [24.323643, 24.323473]]`, `cold [[29.70709, 29.755027], [29.123383, 29.123377]]`
   - Classification: witness sensitivity (`0.000467` margin on `-1.0 C` day). Main invariant at `:2416` passed.

2. **Line `3785` (`a branched first solve publishes at most the same solve unbranched`)**:
   - Output: `[27.660443926043857 27.5630425408253 [True]]`
   - Ablation (`_SCO_PAIR=(1.0, 0.0)`, `_SCO_OFF=(501.0, 0.0)`):
     - `dis4658=False, dis4590=False, dis4451=False`: `br=27.660444 [('off', 12455.267573, 986.058351), ('both', 27.563043, 986.058351), ('operand', 27.660444, 0.0), ('unpriced', 27.563043, 986.058351)]`, `un=27.563043 [('off', 12455.267573, 986.058351), ('both', 27.563043, 986.058351)]`
     - `dis4658=False, dis4590=True, dis4451=False`: identical (`rp_cache` had zero effect)
     - `dis4658=True, dis4590=False, dis4451=False`: `br=un=27.328586` (all arms had `dhw_breach_cost=986.058351`)
     - `dis4658=False, dis4590=False, dis4451=True`: `br=un=31.888484` (all arms had `dhw_breach_cost=986.058351`)
   - Classification: stale test comparison (`:3787` checks raw `objective_value` instead of `_sco_rank(x) = objective_value + dhw_breach_cost`).

3. **Line `4227` (`clamped floor: under the envelope floored at p_min the clamped pump keeps heating, under the cap, none in (0, p_min)`)**:
   - Output: `[over=12 sub=0 space=166.500]`
   - Ablation (`cap=3.0`, `p_min=3.0`, `p_max=3.5`):
     - `head` / `no4451`: `over=12`, `space=166.500` (`169.500`), `dhw=48.000`, `over_idx=[0, 1, 17, 27, 58, 59, 60, 61, 80, 81, 82, 83]`, `max_tot=3.500`
     - `no4658` / `neither`: `over=0`, `space=114.000`, `dhw=48.000`, `max_tot=3.000`
   - Trace on `[0, 1, 17, 58, 80]`:
     - `_solve_space` input `dhw_plan`: `[2.8, 1.8528579557093088, 1.8054561836365721, 2.8000000000000003, 1.7999999999999998]`
     - `_commit_runs` output `space`: `[0.20000000000000018, 0.5, 0.5, 0.19999999999999973, 0.5]`
     - Final shipped `dhw`: `[3.0, 3.0, 3.0, 3.0, 3.0]`, final `space`: `[0.2, 0.5, 0.5, 0.2, 0.5]` (`total = 3.2..3.5 > 3.0`)
   - Classification: real pre-existing cap-enforcement bug newly exposed by `#4658`. `optimizer.py:599` subtracts unprojected `dhw_plan` from `h.power_caps_extra` (whereas `:624-625` projects `dhw` before subtracting from `p_max`), and `_realize_joint` (`:184-185`) projects `dhw` to `p_min` without re-clipping `space` against `power_caps_extra`.

4. **Line `6703` (`combi store at 0 C: the published plan is the candidate least under its hot-water requirement`)**:
   - Output: `[calls [9.064, 9.15] published [9.150009360557966] unpriced [25.94376239005065]]`
   - Ablation `(max_short_k, objective_value, dhw_breach_cost)`:
     - `dis4658=False, dis4451=False`: `[(9.0644, 11.328, 35716.8), (9.15, 9.95, 23060.3)]`, `pub=[(9.15, 9.95, 23060.3)]`
     - `dis4658=True, dis4451=False`: `[(9.015, 11.342, 36645.5), (9.1382, 9.965, 21683.5)]`, `pub=[(9.1382, 9.965, 21683.5)]`
     - `dis4658=False, dis4451=True`: `[(14.6006, 22.972, 74759.5), (18.5424, 18.014, 233063.4)]`, `pub=[(14.6006, 22.972, 74759.5)]`
     - `dis4658=True, dis4451=True`: `[(14.988, 22.773, 81564.1), (18.874, 17.819, 258337.8)]`, `pub=[(14.988, 22.773, 81564.1)]`
   - Classification: stale test proxy caused by `#4451` (not `#4658`). Production ranks on summed `dhw_breach_cost + objective_value` (`23070.25` vs `35728.13`); `:6703` checks only single-step `max(req - tank)`.

5. **Line `6864` (`_co_optimize ranks its re-planned hot-water candidate with each walk's priced shortfall`)**:
   - Output: `[[([(True, False, True)], [(True, True, None)]), ([(True, True, None)], [(True, True, None)])]]`
   - Ablation on row 2 (`{"dhw_tank_volume": 120.0}`, `-10.0 C`, `clamp=True`):
     - `dis4658=False, dis4451=False`: `inc_obj=12.9862`, `cand_obj=12.9773` (both `priced=True` and `priced=False` adopt)
     - `dis4658=True, dis4451=False`: `inc_obj=12.8938`, `cand_obj=12.9260` (`True` adopts, `False` refuses)
     - `dis4658=False, dis4451=True`: `inc_obj=15.8040`, `cand_obj=15.8547` (`True` adopts, `False` refuses)
     - `dis4658=True, dis4451=True`: `inc_obj=15.6074`, `cand_obj=15.6505` (`True` adopts, `False` refuses)
   - Classification: witness sensitivity (`#4658` + `#4451` moved `cand_obj` `0.0089` below `inc_obj`).

## Why a design revision is required

- `#4658` as specified in `design.md` item 5 couples `plan_price_fn(room_end)` multiplicatively to every store's deficit (`upper`/`lower`, `slab`, `buffer`, and `dhw` in `_deferred_energy_cost`) with a piecewise-linear ramp (`p50 -> p25` over `margin_scale_k`).
- That coupling creates an endogenous derivative `d(rp)/d(room_end) * total_deficit / COP` dominated by non-envelope stores (`buffer`), inverting the 750 L vs 99 L winter storage advantage in `tests/backtest.py` (`+2.93 -> -1.58` typical, `+5.70 -> -1.68` extreme) and introducing new optimality certificate kinks in `tests/optimality.py`.
- Excluding `buffer` alone (`ENV-ONLY`) still fails `tests/backtest.py:379` (`-0.11` vs `+0.86`, diff `-0.97 < +1.0`), and `mean(prices)` is strictly worse than `p50`.
- Candidate directions for the designer:
  1. Decouple the floor-margin urgency price from `buffer`/`dhw`/`slab` deficits (or price only the envelope shortfall without the `d(rp)/d(room_end)` multiplier across unrelated stores), and check consistency against `tests/backtest.py:361`'s `p25` settlement.
  2. Fix the pre-existing clamped-DHW cap bug at `optimizer.py:599` (project `dhw_plan` before subtracting from `h.power_caps_extra`, matching `:624-625`, and enforce `power_caps_extra` in `_realize_joint` or post-projection).
  3. Update the 2 stale assertions (`tests/features_plan.py:3787` to use `_sco_rank`; `:6703` to rank/check `dhw_breach_cost` rather than single-step max shortfall) and refresh the 2 witness fixtures (`:2429`, `:6864`) once `#4658`'s revised design is fixed.
