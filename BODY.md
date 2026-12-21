Fixes the 9 pricing and tariff defects (10 findings) in `R12-SEAM-money-tariff` at base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:

- Closes #4653 (`D2-k2-3`): `coordinator.py::_fold_capacity_envelope` normalizes folded `thermal_kw` from the delivery COP (with `buffer_tank_temperature`) to the bucket-floor COP, and `_capacity_caps` divides by the bucket-floor COP without the redundant `1e-6` guard. Prework `prework/r12/4653` taken (no `STATUS` line; re-verified before use), including `dev/audit/harnesses/r12_capacity_envelope_roundtrip.py` and `dev/audit/harnesses/r12_capacity_envelope_solve.py` registered in `tests/closures.json` (with `tests/class_ratchet.py` inert reads added via `tools/pr/ci_predict.py --apply-inert`).
- Closes #4663 (`D2-k3-7`): `PeakTracker.today_peak` supplies today's already-billed `(ordinal, kW)` peak through `_tariff_fields`, `OptimizationConfig.peak_today`, `PeakBilling.today_peak`, and `tariff.py::_window_thresholds` so `distinct_days=True` shields today's windows while leaving tomorrow at the k-th day peak and keeping `PeakTracker.threshold_kw` unchanged.
- Closes #4659 (`D2-k3-3`): `tariff.py::_tie_blend` replaces the count-based exact/smooth top-k switch with a C^1 smoothstep blend across `[_PEAK_TIE_BAND / 2, _PEAK_TIE_BAND]` in both `_plateau_aware_topk_sum` and `_plateau_aware_topk_sum_batch` with scalar/batch parity and NaN preserved.
- Closes #4692 (`D7-k1-38`): extracts shared `tariff.py::_logistic_weights` and `tariff.py::_rows_with_positive` used across `_smooth_topk_sum`, `_smooth_topk_sum_batch`, and `peak_cost_batch`.
- Closes #4665 (`D2-k3-9`): adds `FeeRule.coverage` (with `_day_covered_seconds` helper) and `GridFeeSchedule.interval_fee`, and integrates `GridFeeSchedule.fee_vector` as the exact piecewise time-mean over each step. Downstream `R12-SEAM-money-settlement` can consume `GridFeeSchedule.interval_fee`.
- Closes #4439 (`D17-k1-D1`): `grid_fee.py::parse_rules` splits on CR, LF, and `;` before applying the decimal-comma split per chunk. Prework `prework/r12/4439` taken (no `STATUS` line; re-verified before use) with CR separator added.
- Closes #4725 (`D3-k1-4`): pins `grid_fee.min_component` tie-breaking between equal negative fixed and rule/entity rates (keeps source `'fixed'`) in `tests/features_plan.py`.
- Closes #4489 (`D1-k2-10`, `D1-k3-3`): moves `known_prices_for` into `price_model.py`, adds `covers_now` (avoiding a duplicate `[plan_step_start(dt_util.now())]` literal spec with `_tibber_fetch_failed` while keeping `_tibber_fetch_failed`'s ledger pins intact), and refuses payloads covering no step at now via `_tibber_fetch_failed`. Freezes `dt_util` around legacy `_fetch_tibber_prices` calls in `tests/features.py` and `tests/entities.py`.
- Closes #4502 (`D1-k3-11`): adds `MAX_ABS_PRICE_SEK_PER_KWH = 1000.0`, `price_bound`, and `_keep_plausible_rows` scaled by declared currency across `prices_from_tibber_payload`, `apply_price_adjustments`, `prices_from_entity_attributes`, and `prices_from_entity_state`.

Also removes 17 stale mutation ledger pins under `tests/mutation_ledger/` invalidated by the modified functions, adds the `#4489` test span to `tests/features_cycle.py` per `dev/audit/harnesses/features_freeze.py`, and records 4 improved `tests/structure_budgets.json` rows (`class_excess_loc` 16437->16422, `in_function_copies` 10->8, `max_class_loc` 7443->7419, `module_excess_loc` 21584->21566).

## Head

24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf

## Mutation proof

Tracked `mutant_run.py --probe` proofs against `8178ae9f363ace2c6a66a59ee2322d0c08012cb7...HEAD`:

- `PROOF custom_components/heatpump_optimizer/coordinator.py:9096 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:6799 GUARD_OFF: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit`

Plan-seam mutations verified against the added `tests/features_plan.py` sections (lines 7907-end; full `tests/features_plan.py` execution deferred to CI under shared-VM CPU load 7-12 and 10-minute command timeout):

- `KILLED #4439 (custom_components/heatpump_optimizer/grid_fee.py:300): rc=1` (`24/24 misparsed` and null control `[]`)
- `KILLED #4439-sep (custom_components/heatpump_optimizer/grid_fee.py:296): rc=1` (`12/24 misparsed`, restores `replace(";", ",").replace("\n", ",")`)
- `KILLED #4725 (custom_components/heatpump_optimizer/grid_fee.py:478): rc=1` (`<` -> `<=` returns `(-0.1, 'rules')`)
- `KILLED #4665 (custom_components/heatpump_optimizer/grid_fee.py:226): rc=1` (`max_dev=0.3000`, `fri_mid=0.0`)
- `KILLED #4663 (custom_components/heatpump_optimizer/tariff.py:1017): rc=1` (`thr=4.5 today=50.0 2d=50.0`, reverts `_window_thresholds` to `bill.threshold_kw`)
- `KILLED #4659 (custom_components/heatpump_optimizer/tariff.py:1049): rc=1` (`max_jump=0.015898 eq=False`, drops `_tie_blend`)
- `KILLED #4692 (custom_components/heatpump_optimizer/tariff.py:788): rc=1` (`max_jump=0.050740`, `lw=[0. 0. 0.]`)
- `KILLED #4692-rows (custom_components/heatpump_optimizer/tariff.py:793): rc=1` (`rp=[0 1 2]`)
- `KILLED #4502 (custom_components/heatpump_optimizer/price_model.py:915): rc=1` (keeps `1e+300` rows, `all_bad` returns list)

## Null control

All 10 findings reproduced at base `8178ae9f363ace2c6a66a59ee2322d0c08012cb7`:

- `#4653` (`D2-k2-3`): `direct.same.violations=978` (of 15360, `min_ratio=0.9897`), `direct.shifted.violations=784` (`min_ratio=0.9721`), `valve.same.violations=44696` (of 76800, `min_ratio=0.7195`), `valve.shifted.violations=34962` (`min_ratio=0.7143`).
- `#4663` (`D2-k3-7`): `distinct1_today6_ratio_range=[2.5000,2.5000]` (`8 of 8` off); null `distinct1_today1_ratio_range=[1.0000,1.0000]` (`0 of 8` off); `distinct0_today1=[1.0909,1.0909]` (`8 of 8`), `distinct0_today6=[1.1111,1.1111]` (`8 of 8`); `ledger_capacity_line_err=0.000e+00 SEK`.
- `#4659` (`D2-k3-3`): `maxJ[capacity_tariff_15min]=2.7001e-01` (`n_steps_with_jump=2`, `at_step=15`, `x=5.63754`); controls `capacity_tariff=4.7351e-11`, `tariff_plus_two_zone=5.6772e-11`, `winter_single_no_dhw=4.3130e-12`.
- `#4692` (`D7-k1-38`): `m7_p4_tariff_kernels.patch` `duplication_copies 9->7 literal_clone_copies 107->107 shape_copies 29->29 coord_footprint 2520->2520`.
- `#4665` (`D2-k3-9`): `rules2_offgrid_steps=10`, `rules2_offgrid_max_dev=0.2000 SEK/kWh`, `week_energy_weighted_bias=+0.1250 SEK per kW constant`.
- `#4439` (`D17-k1-D1`): `refused=8/8`, `misplanned=8/8`, `null_refused=0/8`, `null_misplanned=0/8`.
- `#4725` (`D3-k1-4`): `orig.sign_issue_source=fixed`, `mutant.sign_issue_source=rules`, `null.sign_issue_source=fixed` (all `-0.10 SEK/kWh`).
- `#4489` (`D1-k2-10`): `frozen_raised=0`, `frozen_issue_after=0`, `frozen_covered_now=0`; empty `1`/`1`/`0`.
- `#4489` (`D1-k3-3`): `known_steps_before=192`, `known_steps=0`, `solves_skipped=2`, `outage_cycles=0`.
- `#4502` (`D1-k3-11`): `absurd_published=1` (`baseline_cost=5.2313412439524836e+300`, step 8 `1e+300`), `control_absurd_published=0`.

## Figures

- `python3 dev/audit/harnesses/r12_capacity_envelope_roundtrip.py --cell winter_cold:auto`: `0` violations and `min_ratio=1.0000` on `direct.same`, `direct.shifted`, `valve.same`, `valve.shifted` (`plan_cop_law_matches_simulate_step=30 of 30`).
- `python3 dev/audit/harnesses/r12_capacity_envelope_solve.py --climate=winter_cold`: `winter_cold.valve.ua0.3.tlearn55.0.cap.below_floor=1.440` (`== nocap 1.440`, `== tankcop 1.440`, `cap_min=6.00 kW`); `tlearn45.0`: `1.638` across all 3; direct `ua0.3`: `2.466` (`cap == nocap`).
- `#4663` companion (calling `PeakTracker.today_peak` and 3-arg `_tariff_fields`, because the unmodified finder script reads `threshold_kw` and 2-arg `_tariff_fields`): `distinct1_today1_ratio_range=[1.0000,1.0000] off=0/8`, `distinct1_today6_ratio_range=[1.0000,1.0000] off=0/8`, `distinct0_today1=[1.0909,1.0909] off=8/8`, `distinct0_today6=[1.1111,1.1111] off=8/8`.
- `#4659` (`peak_jump.py`): `maxJ[capacity_tariff_15min]=1.5761e-05` (`n_steps_with_jump=0`); controls `capacity_tariff=4.7223e-11`, `tariff_plus_two_zone=5.9103e-11`, `winter_single_no_dhw=4.3130e-12`.
- `#4665` (`grid_fee_windows.py`): `rules_mismatches=0`, `entity_mismatches=0`, `none_mismatches=0`, `rules2_offgrid_steps=0`, `rules2_offgrid_max_dev=0.0000 SEK/kWh`, `week_energy_weighted_bias=+0.0000`.
- `#4439` (`fee_rules_line_join.py`): `refused=0/8`, `misplanned=0/8`, `null_refused=0/8`, `null_misplanned=0/8`.
- `#4489` (`price_frozen.py`): `frozen_raised=1`, `frozen_issue_after=1`, `frozen_covered_now=0`; empty `1`/`1`/`0`.
- `#4489` (`stale_price_replace.py`): `known_steps_before=192`, `known_steps=192`, `solves_skipped=0`, `outage_cycles=2`.
- `#4502` (`price_magnitude_unbounded.py`): `absurd_published=0` (plan price step 8=`0.6`), `control_absurd_published=0`.
- `python3 tests/features_model.py`: `ALL 326 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `python3 tests/features_cycle.py`: `ALL 4 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `tests/features_plan.py` lines 7907-end (sliced run): `ALL 10 FEATURE CHECKS (PLAN SEAM) PASSED`.
- `python3 tests/guard_pins.py`: `ALL 606 GUARD PIN CHECKS PASSED`.
- `python3 tests/finite_boundary.py`: `ALL 138 FINITE BOUNDARY CHECKS PASSED`.
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (4 rows improved: `class_excess_loc` 16437->16422, `in_function_copies` 10->8, `max_class_loc` 7443->7419, `module_excess_loc` 21584->21566; `functions_cc_over_15` 25<=25).
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.5548 IMPROVES` (`duplication_copies 9 -> 8 +1.3570`, `coord_footprint 2520 -> 2511 +0.0052`, `private_cross_module 7 -> 6 +0.1926`; measured at `b4eaa3d5ac`, before collapsing one import line onto an existing line in `coordinator.py` with identical AST for `24dbb3def6`).
- `python3 tools/pr/ci_predict.py --base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 8178ae9f363a` (64 unpinned sites listed below).
- Targeted base-vs-head `tests/golden.py` capture diff (9 scenarios): `capacity_curve`, `capacity_tariff`, `coord_all_features`, `coord_grid_fee`, `peak_masked`, `winter_single_no_dhw` UNCHANGED; `capacity_tariff_15min` (`predicted_cost` `37.691169 -> 29.53129`, `predicted_savings` `59.364979 -> 59.877217`), `tariff_plus_two_zone` (`predicted_cost` `85.562775 -> 82.273421`, `predicted_savings` `58.477771 -> 61.53633`), and `everything_on` (`predicted_cost` `60.14698 -> 60.831216`) moved on non-judged keys only; all 3 are existing `# may-drift:` entries in `tests/golden/claimed_drift.txt` (left byte-identical).

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:6799 GUARD_OFF: if not covers_now(payload, dt_util.now(), dt_util.as_local):`
- `custom_components/heatpump_optimizer/coordinator.py:7096 RETURN_DEL: return known_prices_for(self._prices, step_starts, dt_util.a`
- `custom_components/heatpump_optimizer/coordinator.py:9052 GUARD_OFF: if not ctx._config.capacity_curve_enabled or self._measured_`
- `custom_components/heatpump_optimizer/grid_fee.py:213 CMP_BOUND: if total_s <= 0.0:`
- `custom_components/heatpump_optimizer/grid_fee.py:213 GUARD_OFF: if total_s <= 0.0:`
- `custom_components/heatpump_optimizer/grid_fee.py:216 CMP_BOUND: while cur < stop:`
- `custom_components/heatpump_optimizer/grid_fee.py:219 CLAMP_DROP: seg_end = min(stop, next_day.astimezone(timezone.utc) if awa`
- `custom_components/heatpump_optimizer/grid_fee.py:220 CMP_BOUND: if seg_end <= cur:`
- `custom_components/heatpump_optimizer/grid_fee.py:220 GUARD_OFF: if seg_end <= cur:`
- `custom_components/heatpump_optimizer/grid_fee.py:223 BOOLOP: if (self.months is None or local.month in self.months) and (`
- `custom_components/heatpump_optimizer/grid_fee.py:223 GUARD_OFF: if (self.months is None or local.month in self.months) and (`
- `custom_components/heatpump_optimizer/grid_fee.py:226 RETURN_DEL: return covered_s / total_s`
- `custom_components/heatpump_optimizer/grid_fee.py:233 GUARD_OFF: if hours is None:`
- `custom_components/heatpump_optimizer/grid_fee.py:236 CLAMP_DROP: h1 = 24.0 if end_local.date() != local.date() else min(24.0,`
- `custom_components/heatpump_optimizer/grid_fee.py:239 CMP_BOUND: for s_lo, s_hi in (((lo, 24.0), (0.0, hi)) if hi < lo else (`
- `custom_components/heatpump_optimizer/grid_fee.py:240 CLAMP_DROP*3: hit_h += max(0.0, min(h1, s_hi) - max(h0, s_lo))`
- `custom_components/heatpump_optimizer/grid_fee.py:241 CLAMP_DROP: return min(seg_s, hit_h * 3600.0)`
- `custom_components/heatpump_optimizer/grid_fee.py:241 RETURN_DEL: return min(seg_s, hit_h * 3600.0)`
- `custom_components/heatpump_optimizer/grid_fee.py:299 GUARD_OFF: if line:`
- `custom_components/heatpump_optimizer/grid_fee.py:395 GUARD_OFF: if self.mode != MODE_RULES:`
- `custom_components/heatpump_optimizer/grid_fee.py:397 GUARD_OFF: if not self.rules:`
- `custom_components/heatpump_optimizer/grid_fee.py:399 RETURN_DEL: return self.fixed + sum(rule.rate * rule.coverage(start, end`
- `custom_components/heatpump_optimizer/price_model.py:61 CONST: MAX_ABS_PRICE_SEK_PER_KWH = 1000.0`
- `custom_components/heatpump_optimizer/price_model.py:66 RETURN_DEL: return MAX_ABS_PRICE_SEK_PER_KWH * money_scale(currency)`
- `custom_components/heatpump_optimizer/price_model.py:795 CMP_BOUND: if not isinstance(total, (int, float)) or not np.isfinite(to`
- `custom_components/heatpump_optimizer/price_model.py:795 GUARD_OFF: if not isinstance(total, (int, float)) or not np.isfinite(to`
- `custom_components/heatpump_optimizer/price_model.py:797 BOOLOP: if isinstance(total, (int, float)) and np.isfinite(total):`
- `custom_components/heatpump_optimizer/price_model.py:797 GUARD_OFF: if isinstance(total, (int, float)) and np.isfinite(total):`
- `custom_components/heatpump_optimizer/price_model.py:798 CLAMP_DROP: worst = max(worst, abs(float(total)))`
- `custom_components/heatpump_optimizer/price_model.py:801 GUARD_OFF: if dropped:`
- `custom_components/heatpump_optimizer/price_model.py:806 RETURN_DEL: return out`
- `custom_components/heatpump_optimizer/price_model.py:826 GUARD_OFF: if idx is None:`
- `custom_components/heatpump_optimizer/price_model.py:829 RETURN_DEL: return known`
- `custom_components/heatpump_optimizer/price_model.py:836 RETURN_DEL: return bool(known_prices_for(entries, [plan_step_start(now)]`
- `custom_components/heatpump_optimizer/price_model.py:915 RETURN_DEL: return _keep_plausible_rows(out, price_bound(currency))`
- `custom_components/heatpump_optimizer/price_model.py:950 GUARD_OFF: if not adjusted:`
- `custom_components/heatpump_optimizer/price_model.py:952 RETURN_DEL: return adjusted`
- `custom_components/heatpump_optimizer/tariff.py:432 GUARD_OFF: if not tariff.distinct_days:`
- `custom_components/heatpump_optimizer/tariff.py:436 CMP_BOUND: return (when.toordinal(), float(best)) if best > 0.0 else No`
- `custom_components/heatpump_optimizer/tariff.py:436 RETURN_DEL: return (when.toordinal(), float(best)) if best > 0.0 else No`
- `custom_components/heatpump_optimizer/tariff.py:788 RETURN_DEL: return 1.0 / (1.0 + np.exp(-z))`
- `custom_components/heatpump_optimizer/tariff.py:793 CMP_BOUND: return np.flatnonzero(np.any(matrix > 0, axis=1))`
- `custom_components/heatpump_optimizer/tariff.py:793 RETURN_DEL: return np.flatnonzero(np.any(matrix > 0, axis=1))`
- `custom_components/heatpump_optimizer/tariff.py:804 CLAMP_DROP: t = np.clip((_PEAK_TIE_BAND - gap) / half, 0.0, 1.0)`
- `custom_components/heatpump_optimizer/tariff.py:805 RETURN_DEL: return t * t * (3.0 - 2.0 * t)`
- `custom_components/heatpump_optimizer/tariff.py:934 GUARD_OFF: if not bill.distinct_days or bill.today_peak is None or bill`
- `custom_components/heatpump_optimizer/tariff.py:937 CMP_BOUND: if day_kw <= bill.threshold_kw or not np.isfinite(bill.thres`
- `custom_components/heatpump_optimizer/tariff.py:937 GUARD_OFF: if day_kw <= bill.threshold_kw or not np.isfinite(bill.thres`
- `custom_components/heatpump_optimizer/tariff.py:940 CMP_BOUND: if days.size < n_windows:`
- `custom_components/heatpump_optimizer/tariff.py:940 GUARD_OFF: if days.size < n_windows:`
- `custom_components/heatpump_optimizer/tariff.py:942 GUARD_OFF: if not np.any(days == day_ord):`
- `custom_components/heatpump_optimizer/tariff.py:944 RETURN_DEL: return np.where(days == day_ord, float(day_kw), bill.thresho`
- `custom_components/heatpump_optimizer/tariff.py:1040 CMP_BOUND: if x.shape[1] <= k:`
- `custom_components/heatpump_optimizer/tariff.py:1040 GUARD_OFF: if x.shape[1] <= k:`
- `custom_components/heatpump_optimizer/tariff.py:1044 CMP_BOUND: pure = gap <= 0.5 * _PEAK_TIE_BAND`
- `custom_components/heatpump_optimizer/tariff.py:1045 CMP_BOUND: blend = (~pure) & (gap < _PEAK_TIE_BAND)`
- `custom_components/heatpump_optimizer/tariff.py:1047 GUARD_OFF: if need.size:`
- `custom_components/heatpump_optimizer/tariff.py:1064 CMP_BOUND: if s.size <= k:`
- `custom_components/heatpump_optimizer/tariff.py:1064 GUARD_OFF: if s.size <= k:`
- `custom_components/heatpump_optimizer/tariff.py:1067 CMP_BOUND: if not (gap < _PEAK_TIE_BAND):`
- `custom_components/heatpump_optimizer/tariff.py:1067 GUARD_OFF: if not (gap < _PEAK_TIE_BAND):`
- `custom_components/heatpump_optimizer/tariff.py:1070 CMP_BOUND: if gap <= 0.5 * _PEAK_TIE_BAND:`
- `custom_components/heatpump_optimizer/tariff.py:1070 GUARD_OFF: if gap <= 0.5 * _PEAK_TIE_BAND:`
- `custom_components/heatpump_optimizer/tariff.py:1073 RETURN_DEL: return (1.0 - w) * exact + w * smooth`

## Red checks

- `tests / mutation` at 24dbb3def6b0: red by construction on the 64 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
