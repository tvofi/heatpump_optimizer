Fix review: blocked 24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf class-open: #4663 threshold_kw() live guard/headroom/attr unenumerated; #4665 DST transition error in grid_fee._day_covered_seconds; #4502 currency dropped at live callers and bool-number P1 ratchet failure; tests/typing no-any-return in tariff.py

PR: #4809 (`fix/r12-seam-money-tariff`, round 1)
Head: `24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf` (re-read live before publish; unchanged)
Base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`origin/main`)
Group: `R12-SEAM-money-tariff` (`origin/handoff/audit-r12-roster`, `c54792d325ed`)
Issues: #4653 (`D2-k2-3`), #4663 (`D2-k3-7`), #4659 (`D2-k3-3`), #4692 (`D7-k1-38`), #4665 (`D2-k3-9`), #4439 (`D17-k1-D1`), #4725 (`D3-k1-4`), #4489 (`D1-k2-10`, `D1-k3-3`), #4502 (`D1-k3-11`)

## Blocking findings

1. **`class-open` (#4663 seam rule unenumerated and live seams unguarded):**
   Issue #4663 defines the seam rule `grep -n 'threshold_kw(' custom_components/heatpump_optimizer/coordinator.py`, which returns 4 sites (`evidence/seam_enumerations.txt`):
   - `coordinator.py:6153` (solve): updated via `_tariff_fields(..., self._peak_tracker.today_peak(tariff, now))` at `:6169`.
   - `coordinator.py:8580` (live peak guard): NOT updated and NOT dispositioned in the PR body. Under `distinct_days=True`, when today already holds a 6.0 kW billed peak and the k-th peak is 4.5 kW (`evidence/adversarial_probes.txt`), the solver prices today's windows against 6.0 kW while the live guard still compares `projection * factor` against `4.5` kW and suppresses the heat pump.
   - `coordinator.py:8648` (`_power_headroom`): NOT updated and NOT dispositioned in the PR body; reports headroom against `4.5` kW instead of `max(4.5, 6.0) = 6.0` kW.
   - `coordinator.py:7910` (`peak_threshold_kw` diagnostic attribute): NOT updated and NOT dispositioned in the PR body.

2. **DST transition bug in `grid_fee.py::_day_covered_seconds` (#4665):**
   `FeeRule.coverage` (`grid_fee.py:207-226`) and `GridFeeSchedule.fee_vector` (`grid_fee.py:401-430`) explicitly convert timezone-aware `ZoneInfo` timestamps through UTC, but `_day_covered_seconds` (`grid_fee.py:229-241`) computes `h1 = 24.0 if end_local.date() != local.date() else min(24.0, h0 + seg_s / 3600.0)`, assuming wall-clock hours advance 1:1 with elapsed UTC seconds inside a calendar day. Measured in `Europe/Stockholm` (`evidence/adversarial_probes.txt`):
   - Spring-forward `2026-03-29 [01:50 CET, 03:10 CEST)` (20 real min):
     - rule `03:00-04:00`: `coverage=0.000000` vs exact `0.500000`.
     - rule `02:00-03:00`: `coverage=0.500000` vs exact `0.000000`.
   - Fall-back `2026-10-25 [02:50 CEST, 02:05 CET)` (15 real min):
     - rule `02:00-03:00`: `coverage=0.666667` vs exact `1.000000`.
   - Fall-back `2026-10-25 [01:50 CEST, 03:10 CET)` (140 real min):
     - rule `02:00-03:00`: `coverage=0.428571` vs exact `0.857143` (120/140 min).
     - rule `03:00-04:00`: `coverage=0.428571` vs exact `0.071429` (10/140 min).

3. **Currency dropped at live callers and `bool` accepted by `_keep_plausible_rows` (#4502):**
   - `price_model.py:1034, 1048` (`pull_prices` Tibber path) calls `prices_from_tibber_payload(payload)` with `currency=None`; valid VND rows `[2500.0, 3000.0]` return `('fail', 'Tibber returned no usable price rows')`, whereas `prices_from_tibber_payload(payload, currency='VND')` retains them (`evidence/adversarial_probes.txt`).
   - `price_model.py:1016` (`pull_prices` entity path) calls `prices_from_entity_state(entity_state, vat, extra)` with `currency=None`; a unitless entity on a high-scale currency instance drops valid rows > 1000 (`('fail', 'Price entity published no today/tomorrow series')`).
   - `scenario_savings.py:196` (`_resolve_entity_price`) calls `apply_price_adjustments(scaled, vat, surcharge)` with `currency=None` even when `unit_of_measurement="VND/kWh"` and `feed_currency="VND"`; measured `(None, 'entity_unavailable')` for 2500 VND/kWh (`scenario_savings.py:152` also omits `feed_currency`).
   - `price_model.py:795` (`_keep_plausible_rows`) uses `isinstance(total, (int, float))` without excluding `bool`; measured `_keep_plausible_rows([{'total': True, ...}], 1000.0)` retains `True`.

4. **Required CI failures at `24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf` (`evidence/ci_checks.txt`):**
   - `tests / fast (3.14, 2/4)` FAILED (`evidence/ci_fast2_failure.txt`): `tests/class_ratchet.py` failed with `SEAM P1 bool-number custom_components/heatpump_optimizer/price_model.py::_keep_plausible_rows` and `FAIL P1: seams_flagged=52 above its recorded 51 (#3757)`.
   - `tests / typing` FAILED (`evidence/ci_typing_failure.txt`): `tests/typing_ruler.py` reported `tariff.py 1`, `FAIL errors did not grow [recorded 0, measured 1 (+1)]`, `FAIL by_code[no-any-return] did not grow [recorded 0, measured 1 (+1)]` (`_logistic_weights(x: np.ndarray, mid: Any, scale: Any) -> np.ndarray`).
   - `tests / mutation` FAILED (`evidence/ci_mutation_summary.txt`): 64 added unpinned sites (acknowledged in PR body for mutation-autofix; `mutation-pins (1..12)` still in progress/queued).
   - `tests / nightly-status` FAILED (unowed unless `REPORTER_INPUTS` touched).

## Independent finder harness verification (base `8178ae9f363a` vs head `24dbb3def6b0`)

- `#4653` (`m2_capacity_envelope.py --cell winter_cold:auto`, `evidence/m2_cap_env_base.txt`, `evidence/r12_cap_env_head.txt`, `evidence/r12_cap_env_head_weak90.txt`):
  - BASE: `direct.same=978/15360 (min_ratio=0.9897)`, `direct.shifted=784/15360 (0.9721)`, `valve.same=44696/76800 (0.7195)`, `valve.shifted=34962/76800 (0.7143)`.
  - HEAD (unmodified finder stub): `AttributeError: 'types.SimpleNamespace' object has no attribute 'buffer_tank_temperature'`.
  - HEAD (ported `dev/audit/harnesses/r12_capacity_envelope_roundtrip.py`): `0` violations and `min_ratio=1.0000` on all 4 arms; `--perturb weak90`: `min_ratio=0.9000` on all 4 arms (`9944`, `8096`, `54004`, `42792` violations); `plan_cop_law_matches_simulate_step=30 of 30`.
  - Edge probes (`evidence/probe9_cap_env.txt`): `direct` and `valve` with `ambient_humidity=50` learned at `hum=90`, `direct` with `flow_curve_cop=True`, all returned `ratio=1.0000`; `valve` with `buffer_tank_temperature=None` did not raise.
- `#4663` (`capacity_once.py`, `evidence/capacity_once_base.txt`, `evidence/capacity_once_head.txt`, `evidence/capacity_once_companion_head.txt`):
  - BASE: `distinct1_today6_ratio_range=[2.5000,2.5000]` (`8 of 8` off); null `distinct1_today1=[1.0000,1.0000]`.
  - HEAD (unmodified 2-arg `_tariff_fields` caller): `distinct1_today6=[2.5000,2.5000]`.
  - HEAD (companion passing `tr.today_peak(tariff, START)`): `distinct1_today6=[1.0000,1.0000]` (`0 of 8` off), `distinct1_today1=[1.0000,1.0000]` (`0 of 8` off), `distinct0_today1=[1.0909,1.0909]`, `distinct0_today6=[1.1111,1.1111]`, `ledger_capacity_line_err=0.000e+00 SEK`.
  - 3-day `PeakTracker` vs `peak_cost` parity check: `peak_cost=20.0000 delta_bill=20.0000`.
- `#4659` (`peak_jump.py`, `evidence/peak_jump_base.txt`, `evidence/peak_jump_head.txt`):
  - BASE: `maxJ[capacity_tariff_15min]=2.7001e-01` (`n_steps_with_jump=2`, `at_step=15`, `gs=2.7185e+03`, `gc=5.6541e+00`, `spike_rel=3.357e+02`).
  - HEAD: `maxJ[capacity_tariff_15min]=1.5761e-05` (`n_steps_with_jump=0`); controls `capacity_tariff=4.7223e-11`, `tariff_plus_two_zone=5.9103e-11`, `winter_single_no_dhw=4.3130e-12`.
  - Continuity probe (`evidence/adversarial_probes.txt`): `k=3 [10,5,5,5+t,2]` `max_jump=1.000000e-06`, `k=3 [5,5,5,5+t,2]` `max_jump=7.500938e-06`, `parity=True`, NaN preserved in scalar and batch.
- `#4692` (`m7_prototype.py m7_p4_tariff_kernels.patch`, `evidence/m7_prototype_base.txt`):
  - BASE standalone patch: `duplication_copies 9->7 literal_clone_copies 107->107 shape_copies 29->29 coord_footprint 2520->2520`.
- `#4665` (`grid_fee_windows.py`, `evidence/grid_fee_windows_base.txt`, `evidence/grid_fee_windows_head.txt`):
  - BASE: `rules2_offgrid_steps=10`, `rules2_offgrid_max_dev=0.2000 SEK/kWh`.
  - HEAD: `rules2_offgrid_steps=0`, `rules2_offgrid_max_dev=0.0000 SEK/kWh`, `rules_mismatches=0`, `entity_mismatches=0`, `none_mismatches=0`. (DST transition failure documented in Blocking #2.)
- `#4439` (`fee_rules_line_join.py`, `evidence/fee_rules_line_join_base.txt`, `evidence/fee_rules_line_join_head.txt`):
  - BASE: `refused=8/8`, `misplanned=8/8`, `null_refused=0/8`, `null_misplanned=0/8`.
  - HEAD: `refused=0/8`, `misplanned=0/8`, `null_refused=0/8`, `null_misplanned=0/8`.
- `#4725` (`grid_fee_419_CMP_BOUND.py`, `evidence/grid_fee_419_CMP_BOUND_base.txt`, `evidence/grid_fee_419_CMP_BOUND_head.txt`):
  - BASE: `orig.sign_issue_source=fixed`, `mutant.sign_issue_source=rules`, `null.sign_issue_source=fixed` (all `-0.10 SEK/kWh`).
  - HEAD (unmodified): hardcoded line 419 moved to line 478 (`if rule.rate < lowest:`); mutated independently at line 478 (`evidence/mutations_head.txt`): `KILLED`.
- `#4489` (`price_frozen.py`, `stale_price_replace.py`):
  - `price_frozen.py`: BASE `frozen_raised=0 frozen_issue_after=0 frozen_covered_now=0` -> HEAD `1 / 1 / 0`; empty arm `1 / 1 / 0` in both.
  - `stale_price_replace.py`: BASE `known_steps=0 solves_skipped=2 outage_cycles=0` -> HEAD `known_steps=192 solves_skipped=0 outage_cycles=2` (`known_steps_before=192`).
- `#4502` (`price_magnitude_unbounded.py`):
  - BASE: `absurd_published=1` (`baseline_cost=5.2313412439524836e+300`, step 8 `1e+300`), `control_absurd_published=0`.
  - HEAD: `absurd_published=0` (step 8 `0.6`), `control_absurd_published=0`. (Currency/bool defects documented in Blocking #3.)

## Independent mutations (`evidence/mutations_head.txt`)

All 13 mutations KILLED (`rc=1`) against unmutated green slices (`features_plan.py` lines 7907-end, `features_model.py` `#4653` section, `features_cycle.py`):
- `4439-parse-join`: KILLED
- `4439-cr-sep`: KILLED
- `4725-min-component-tie`: KILLED
- `4665-coverage-return`: KILLED
- `4663-window-thresholds`: KILLED
- `4659-tie-blend`: KILLED
- `4692-logistic-weights`: KILLED
- `4692-rows-with-positive`: KILLED
- `4502-plausible-rows`: KILLED
- `4502-tibber-plausible`: KILLED
- `4653-fold-normalize`: KILLED
- `4653-cap-floor-cop`: KILLED
- `4489-covers-now`: KILLED (via `AttributeError: 'FakeHass' object has no attribute 'issues'`)

## Repository checks

- `git merge-tree --write-tree origin/main HEAD`: clean (`46a92dd15bebbf820748a4971f6505ecf79a42ab`).
- `dev/governance/roles/`: unchanged between merge-base and `origin/main`.
- `VERSION` (`11.0.0`), `manifest.json` (`"11.0.0"`), `RELEASE_NOTES.md` (`## v11.0.0`), `tests/golden/claimed_drift.txt` (`claims-for: 11.0.0`), `tests/golden/card_claimed_drift.txt`: untouched.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`evidence/structure.txt`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (`evidence/features_freeze.txt`).
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.5548 IMPROVES` (`duplication_copies 9 -> 8 +1.3570`, `coord_footprint 2520 -> 2511 +0.0052`, `private_cross_module 7 -> 6 +0.1926`) (`evidence/archscore_diff.txt`).
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused`.

## Non-blocking notes

Note: docstring-stale: `tariff.py:1141-1143` (`peak_cost`) and `tariff.py:399-401` (`threshold_kw`) still state that today is unshielded against today's recorded peak. Carry: #4663
Note: warning-unlatched: `price_model.py:801` emits `_LOGGER.warning` on every fetch dropping implausible rows instead of latching once as `#4502` suggested. Carry: #4502
Note: timezone-note: `PeakTracker.today_peak(tariff, when)` uses `when.date().isoformat()`, matching `PeakTracker._window_key[:10]` for local `dt_util.now()`, but disagrees if a UTC `datetime` crosses local midnight (`2026-01-15 00:30 CET` -> `None`, UTC same instant -> `(739630, 6.0)`). Carry: #4663
Note: archscore-delta: `duplication_copies` moves `9 -> 8` (vs `9 -> 7` in standalone `#4692` patch) because `_window_thresholds` produces the shared `threshold_excess` clone between `_peak_excess` and `peak_cost_batch`; `structure.py` holds `duplication_copies 3 <= 3`. Carry: dismissed: explained and within `structure_budgets.json`
Note: mutant-error-shape: `4489-covers-now` fails `tests/features_cycle.py` with `AttributeError` (`FakeHass.issues`) instead of reaching `R.check`. Carry: #4489
Note: overlapping-rule-windows: directly constructed `FeeRule(hours=((6.0, 12.0), (8.0, 14.0)))` double-counts overlap inside `_day_covered_seconds` before `min(seg_s, ...)`; `parse_rules` merges overlaps via `dhw_schedule._normalize`. Carry: #4665
Note: harness-adaptation: unmodified `m2_capacity_envelope.py` lacks `buffer_tank_temperature`, unmodified `capacity_once.py` calls 2-arg `_tariff_fields`, and unmodified `grid_fee_419_CMP_BOUND.py` asserts line 419 (now 478). Carry: dismissed: expected interface/line drift verified with ported companions and targeted mutation
Note: root-cause-detectable: `tests / typing` (`no-any-return` in `tariff.py::_logistic_weights`) and `tests / fast (3.14, 2/4)` (`tests/class_ratchet.py` `P1 bool-number` in `price_model.py::_keep_plausible_rows`) are locally detectable via `tests/typing_ruler.py --mypy` and `python3 tests/class_ratchet.py`. Carry: R12-SEAM-money-tariff
Note: env-drift-deferred: `tests/env_drift.py --all` was canceled under shared-VM CPU load; both claim files are byte-identical vs `origin/main` and `capacity_tariff_15min`, `tariff_plus_two_zone`, `everything_on` are existing `# may-drift:` entries in `tests/golden/claimed_drift.txt`. Carry: dismissed: claim files untouched
Note: ci-pending: `tests / fast (3.14, 1/4, 3/4, 4/4)`, `tests / closures`, `tests / coverage`, `tests / replay`, `governance / instrument-self-tests`, and `tests / mutation-pins (1..12)` were still in progress/queued at verdict write. Carry: dismissed: PR is already blocked on the code and CI failures above
Note: doc-note: `docs/configuration.md` was listed in the roster `files` for `R12-SEAM-money-tariff` but untouched; existing wording does not conflict with the change. Carry: dismissed: no mismatch introduced

## Result lines

RESULT verdict=blocked
RESULT head=24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf
RESULT blocking_count=4
RESULT mutants_killed=13 of 13
RESULT archscore_ds=+1.5548
RESULT structure_ratchet=PASS
RESULT features_freeze=HOLDS
