Round 2 repair for PR #4809 (`fix/r12-seam-money-tariff`, group `R12-SEAM-money-tariff`), resolving all 4 blocking findings from `refs/heads/probe/rev-4809-24dbb3de:VERDICT.md` on top of `24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf`.

Closes #4653, #4663, #4659, #4692, #4665, #4439, #4725, #4489, #4502.

Summary of Round 2 changes:
- #4663 (`tariff.py`, `coordinator.py`): added optional `when: datetime | None = None` to `PeakTracker.threshold_kw` so today's threshold under `distinct_days=True` is `max(k-th, today_peak)` while 1-arg callers keep the month's k-th peak for cross-midnight planning. Updated all 3 remaining `threshold_kw(` sites in `coordinator.py`: `_grid_view` (`peak_threshold_kw`), `_on_power_event` (live peak guard), and `_power_headroom`; `_solve_hubs` already passes `today_peak` separately via `_tariff_fields`. Updated stale docstrings on `PeakTracker.threshold_kw` and `peak_cost`. Removed 2 stale `PeakTracker.threshold_kw` mutation pins (`ea09d31b`, `70d03479`).
- #4665 (`grid_fee.py`): added `_segment_covered_seconds` to split single-day timezone-aware intervals on exact UTC offset transitions (UTC binary search on `utcoffset()` changes) before evaluating `_day_covered_seconds`, removing the 1:1 wall-clock hour assumption across DST transitions while keeping `FeeRule.coverage` CC <= 15.
- #4502 (`price_model.py`, `coordinator.py`, `scenario_savings.py`): rejected `bool` in `_keep_plausible_rows` (`isinstance(total, bool) or not isinstance(total, (int, float)) or not np.isfinite(total)`), restoring `P1 bool-number` ratchet to `51`; added `currency: Any = None` to `pull_prices` and forwarded it to `prices_from_entity_state` and both `prices_from_tibber_payload` calls; passed `figure_currency(hass, price_feed(cfg))` from `_fetch_tibber_prices` (zero new cross-seam `self.currency` edge); passed `currency=feed_currency` at `scenario_savings._entity_price_check` and `_resolve_entity_price`.
- #4692 / typing (`tariff.py`): annotated `_logistic_weights(x: np.ndarray, mid: float | np.ndarray, scale: float | np.ndarray) -> np.ndarray`, clearing mypy `no-any-return`.
- Structure budget (`tests/structure_budgets.json`): recorded improved `class_excess_loc` `16422 -> 16407` (`-15`).

## Head

5d68aa9b0770e0ed887327bdf2021ae85d2b1768

## Mutation proof

Failing-first reproduction on `24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf` before the round-2 edits:
- `#4663` (`tests/features_cycle.py`): `FAIL live guard, headroom, and peak_threshold_kw use 6.0 kW today and 4.5 kW otherwise (#4663)` with `d1=(4.5, {'available': True, 'limit_kw': 4.5, 'headroom_kw': 0.0, ...}, True, True)` (suppressed at 5.2 kW despite today holding 6.0 kW).
- `#4502` (`tests/features_cycle.py`): `_c_vnd_e._fetch_tibber_prices()` raised `UpdateFailed: Price entity published no today/tomorrow series`.
- `#4665` (`VERDICT.md` probe on `24dbb3def6b0`): spring-forward `[01:50 CET, 03:10 CEST)` returned `0.000000` (want `0.500000`) for `03:00-04:00` and `0.500000` (want `0.000000`) for `02:00-03:00`; fall-back `[02:50 CEST, 02:05 CET)` returned `0.666667` (want `1.000000`) for `02:00-03:00`; fall-back `[01:50 CEST, 03:10 CET)` returned `0.428571` for both `02:00-03:00` (want `120/140`) and `03:00-04:00` (want `10/140`).
- `#4502` (`tests/class_ratchet.py` on `24dbb3def6b0`): `SEAM P1 bool-number custom_components/heatpump_optimizer/price_model.py::_keep_plausible_rows`, `seams_flagged=52` (recorded `51`).
- Typing (`tests/typing_ruler.py --mypy` on `24dbb3def6b0`): `tariff.py 1`, `errors [recorded 0, measured 1 (+1)]`, `by_code[no-any-return] [recorded 0, measured 1 (+1)]`.

Post-fix checks at `5d68aa9b0770e0ed887327bdf2021ae85d2b1768`:
- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: `ALL 6 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `features_plan.py` R12 section (lines 7907-end): `ALL 12 FEATURE CHECKS (PLAN SEAM) PASSED`
- `features_inputs.py` `#4502` section: `ALL 1 FEATURE CHECKS (inputs) PASSED`
- `python3 tools/audit/classes/p1_nonfinite_input.py`: `SEAM bool-number custom_components/heatpump_optimizer/price_model.py::_keep_plausible_rows ok 795`, `RESULT seams_flagged=51`
- `python3 tests/class_ratchet.py`: `RESULT classes=14 controls_run=11 void=2 failed=0`
- `$HPO_TYPING_PYTHON tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED`
- `python3 tests/structure.py --record`: `class_excess_loc=16407` (`was 16422`), `functions_cc_over_15=25`, `max_class_loc=7419`, `module_excess_loc=21566`, `seam_cut_total=416`
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.5548 IMPROVES`

## Null control

- `#4663` (`tests/features_cycle.py`): `distinct_days=False` with same peaks keeps `peak_threshold_kw=4.5`, `limit_kw=4.5`, and suppresses at `5.2 kW`; `distinct_days=True` on tomorrow (no peak recorded yet) keeps `peak_threshold_kw=4.5` and `limit_kw=4.5`.
- `#4665`: naive datetimes bypass DST splitting (`01:50-03:10` with `02:00-03:00` returns `0.75`); `fee_vector` across Europe/Stockholm spring-forward and fall-back transitions matches 1-minute UTC sample mean within `5.55e-17`.
- `#4502`: `scenario_savings._resolve_entity_price` still rejects `1e300` as `(None, 'entity_unavailable')` under `VND/kWh`; `_keep_plausible_rows` drops `True` and `False` and keeps `1.5`.

## Figures

- `grep -n 'threshold_kw(' custom_components/heatpump_optimizer/coordinator.py`: 4 sites, all dispositioned (`_solve_hubs` passes `today_peak` via `_tariff_fields`; `_grid_view`, `_on_power_event`, and `_power_headroom` pass `now`).
- `FeeRule.coverage` DST probe (Europe/Stockholm): spring-forward `[01:50 CET, 03:10 CEST)` -> `03:00-04:00: 0.5`, `02:00-03:00: 0.0`, `02:30-04:00: 0.5`; fall-back `[02:50 CEST, 02:05 CET)` -> `02:00-03:00: 1.0`, `02:30-03:30: 0.6666666666666661`; fall-back `[01:50 CEST, 03:10 CET)` -> `02:00-03:00: 0.8571428571428571`, `03:00-04:00: 0.07142857142857155`.
- `python3 tools/audit/classes/p1_nonfinite_input.py`: `RESULT seams_flagged=51` (`price_model.py::_keep_plausible_rows ok 795`).
- `python3 tests/structure.py`: `class_excess_loc=16407` (`16422 -> 16407`, `-15`), `functions_cc_over_15=25`, `max_class_loc=7419`, `module_excess_loc=21566`, `seam_cut_total=416`.
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.5548 IMPROVES`.

## Red checks

- `tests / mutation`: expected to report added unpinned sites for `mutation-autofix` (the 2 stale pins invalidated by editing `PeakTracker.threshold_kw` were deleted in this commit).
- `governance / wave-script` local prediction (`ci_predict.py`): fails locally in `--no-tags` clones only because `agreement_py.py` runs `git describe --tags --abbrev=0 --match v6.5.0`; `agreement_py restore` reported `28 closure file(s), 28 covered, 0 missing`.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
