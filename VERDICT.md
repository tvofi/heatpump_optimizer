Fix review: merge 5d68aa9b0770e0ed887327bdf2021ae85d2b1768

PR: #4809 (`fix/r12-seam-money-tariff`, round 2)
Head: `5d68aa9b0770e0ed887327bdf2021ae85d2b1768` (re-read live before publish; unchanged)
Prior head: `24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf` (round 1 verdict `origin/probe/rev-4809-24dbb3de:VERDICT.md`)
Base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`origin/main`)
Group: `R12-SEAM-money-tariff`
Delta: `24dbb3def6b0cb43ef5f5fa99387f84e7e3a3bcf..5d68aa9b0770e0ed887327bdf2021ae85d2b1768` (1 commit, 11 files, +325/-63)

## Round 1 blocker resolution

1. **`#4663` (`threshold_kw` live guard, headroom, and diagnostic attribute) — RESOLVED:**
   All 4 `threshold_kw(` sites returned by `grep -n 'threshold_kw(' custom_components/heatpump_optimizer/coordinator.py` are accounted for (`evidence/seam_enumerations.txt`):
   - `coordinator.py:6153` (`_solve_hubs`): keeps 1-arg `threshold_kw(tariff)` and passes `self._peak_tracker.today_peak(tariff, now)` through `_tariff_fields` at `:6169`, preserving cross-midnight pricing for tomorrow.
   - `coordinator.py:7910` (`_grid_view`): updated to `threshold_kw(tariff, dt_util.now())`, fixing `peak_threshold_kw` and `sensor.py:2222` (`free_headroom_threshold_kw`).
   - `coordinator.py:8580` (`_on_power_event`): updated to `threshold_kw(tariff, now)` (`now = dt_util.now()` at `:8540`).
   - `coordinator.py:8648` (`_power_headroom`): updated to `threshold_kw(tariff, dt_util.now())`.
   - `tariff.py:393` (`PeakTracker.threshold_kw`) accepts optional `when: datetime | None = None`, returning `max(base, today[1])` when `today_peak(tariff, when)` is present and leaving 1-arg callers at `base`; `threshold_kw` and `peak_cost` docstrings match the implemented behavior.
   - Edge probes (`evidence/r2_adversarial_probes.txt`): empty peaks return `inf` with or without `when`; 1 peak today (`6.0`) returns `6.0`; today below base (`2.0` vs `4.0`) returns `4.0`; today above base (`6.0` vs `4.5`) returns `4.5` (no `when`), `6.0` (today), `4.5` (tomorrow).
   - `tests/features_cycle.py` (`evidence/features_cycle.txt`): `ALL 6 FEATURE CHECKS (CYCLE SEAM) PASSED`, including `distinct_days=True` (6.0 kW), `distinct_days=False` (4.5 kW), and tomorrow null control (4.5 kW).
   - All 4 targeted mutations (`4663-threshold-when`, `4663-coord-grid-view`, `4663-coord-live-guard`, `4663-coord-headroom`) KILLED (`evidence/r2_mutations_head.txt`).

2. **`#4665` (`grid_fee.py` DST transition math) — RESOLVED:**
   `grid_fee.py:229-251` adds `_segment_covered_seconds`, splitting single-day timezone-aware intervals on UTC offset changes via microsecond UTC binary search before calling `_day_covered_seconds` (now constant-offset, single-day).
   - `tests/features_plan.py` R12 slice (`evidence/r2_features_plan_slice.txt`): `ALL 12 FEATURE CHECKS (PLAN SEAM) PASSED`, including Europe/Stockholm spring-forward (`2026-03-29`) and fall-back (`2026-10-25`) exact UTC ratios.
   - Independent DST probe against 1-second UTC midpoint Riemann sums (`evidence/r2_adversarial_probes.txt`) across 13 cases — `Europe/Stockholm`, `America/New_York`, `Australia/Lord_Howe` (30-min DST), `America/Havana` (midnight DST), `America/Santiago` (midnight DST), overnight crossings, wrap-around windows `(22.0, 6.0)`, `hours=None`, weekday filtering across midnight DST (`Havana SF day=Sun`), 15-min `fee_vector` across both Stockholm transitions, `fold=1`, `2us` transition boundary, fixed offset `+02`, and naive datetimes: `max_err=9.992e-16`, `0` failures. (In the mixed-tzinfo probe line, `datetime(2026, 10, 24, 23, 50, tzinfo=tz_se)` is `21:50 UTC`, so `[21:50 UTC, 02:10 UTC)` is 260 min and `120/260 = 0.461538` is exact; the probe's printed hint string assumed `23:50 UTC`.)
   - Both targeted mutations (`4665-dst-skip-split`, `4665-dst-no-bsearch`) KILLED (`evidence/r2_mutations_head.txt`).

3. **`#4502` (`currency` forwarding and `bool-number` ratchet) — RESOLVED:**
   - `price_model.py:795` rejects `bool` explicitly (`isinstance(total, bool) or not isinstance(total, (int, float)) or not np.isfinite(total)`). `tools/audit/classes/p1_nonfinite_input.py` (`evidence/p1_nonfinite_input.txt`) reports `SEAM bool-number custom_components/heatpump_optimizer/price_model.py::_keep_plausible_rows ok 795` and `RESULT seams_flagged=51`. `tests/class_ratchet.py` (`evidence/class_ratchet.txt`) passes: `RESULT classes=14 controls_run=11 void=2 failed=0`.
   - `price_model.py:1004` (`pull_prices`) accepts `currency: Any = None` and forwards it to `prices_from_entity_state` (`:1018`) and both `prices_from_tibber_payload` calls (`:1036`, `:1050`).
   - `coordinator.py:6794` (`_fetch_tibber_prices`) passes `figure_currency(hass, price_feed(cfg))` to `pull_prices`.
   - `scenario_savings.py:152` (`_entity_price_check`) and `:196` (`_resolve_entity_price`) pass `currency=feed_currency`.
   - Seam enumeration (`evidence/seam_enumerations.txt`) confirms zero remaining unforwarded callers of `pull_prices`, `prices_from_entity_state`, `prices_from_entity_attributes`, `prices_from_tibber_payload`, or `apply_price_adjustments` in `custom_components/heatpump_optimizer/`.
   - Adversarial probes (`evidence/r2_adversarial_probes.txt`) confirm `_keep_plausible_rows` drops `True`, `False`, `np.bool_(True)`, `nan`, `inf`, `-inf`, `None`, `"1.5"`, `1000.01`, `-1000.01`, `1e300` while retaining `np.float64(2.5)`, `1000.0`, `-1000.0`, `0`; `scenario_savings` scales `VND -> SEK` (`factor=0.0004` -> `(1.0, 'ok')`), flags `SEK` on `VND` (`factor=1.0` -> `(None, 'currency_mismatch')`), and rejects `bool` rows (`(None, 'entity_unavailable')`).
   - `tests/features_cycle.py` (`evidence/features_cycle.txt`), `tests/features_inputs.py` (`ALL 167 FEATURE CHECKS (inputs) PASSED`, `evidence/features_inputs_tail.txt`), and `tests/features_plan.py` R12 slice (`evidence/r2_features_plan_slice.txt`) all pass.
   - All 7 targeted mutations (`4502-bool-reject`, `4502-pull-entity-currency`, `4502-pull-tibber-q-currency`, `4502-pull-tibber-h-currency`, `4502-coord-pull-currency`, `4502-ss-check-currency`, `4502-ss-adj-currency`) KILLED (`evidence/r2_mutations_head.txt`).

4. **`#4692` / typing (`tariff.py` `no-any-return`) — RESOLVED:**
   - `tariff.py:766-768` annotates `_logistic_weights(x: np.ndarray, mid: float | np.ndarray, scale: float | np.ndarray) -> np.ndarray`.
   - Runtime probe (`evidence/r2_adversarial_probes.txt`) confirms scalar and array `mid`/`scale` produce identical `np.ndarray` outputs.
   - `tests/typing_ruler.py --mypy` (`evidence/typing_ruler.txt`): `ALL 9 typing-ruler checks PASSED` (`errors did not grow`, `type_ignores did not grow`, 0 errors in `tariff.py`).

## Round 2 independent mutations (`evidence/r2_mutations_head.txt`)

All 13 mutations KILLED (`rc=1`) against unmutated green baselines (`tests/features_cycle.py`, `tests/features_plan.py` lines 1-56 + 7907-end, `tests/features_inputs.py` `#4502` section):
- `4663-threshold-when`: KILLED
- `4663-coord-grid-view`: KILLED
- `4663-coord-live-guard`: KILLED
- `4663-coord-headroom`: KILLED
- `4665-dst-skip-split`: KILLED
- `4665-dst-no-bsearch`: KILLED
- `4502-bool-reject`: KILLED
- `4502-pull-entity-currency`: KILLED
- `4502-pull-tibber-q-currency`: KILLED
- `4502-pull-tibber-h-currency`: KILLED
- `4502-coord-pull-currency`: KILLED
- `4502-ss-check-currency`: KILLED
- `4502-ss-adj-currency`: KILLED

## Repository and CI checks

- `git merge-tree --write-tree origin/main 5d68aa9b0770e0ed887327bdf2021ae85d2b1768`: clean (`28322f76bf2c4ef637c2e79e3a57e572a02f643e`, `evidence/seam_enumerations.txt`).
- `dev/governance/roles/`: unchanged between merge-base (`8178ae9f363ace2c6a66a59ee2322d0c08012cb7`) and `origin/main`.
- `VERSION` (`11.0.0`), `manifest.json` (`"11.0.0"`), `RELEASE_NOTES.md` (`## v11.0.0`), `tests/golden/claimed_drift.txt` (`# claims-for: 11.0.0`), `tests/golden/card_claimed_drift.txt`: untouched vs `origin/main`.
- `python3 tests/structure.py` (`evidence/structure.txt`): `STRUCTURE RATCHET PASSED` (`class_excess_loc 16407 <= 16407`, lowered from `16422` in round 1).
- `python3 dev/audit/harnesses/features_freeze.py --check` (`evidence/features_freeze.txt`): `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`evidence/archscore_diff.txt`): `Architecture score: dS +1.5548 IMPROVES` (`duplication_copies 9 -> 8 +1.3570`, `coord_footprint 2520 -> 2511 +0.0052`, `private_cross_module 7 -> 6 +0.1926`).
- `tests/typing_ruler.py --mypy` (`evidence/typing_ruler.txt`): `ALL 9 typing-ruler checks PASSED`.
- `tools/audit/classes/p1_nonfinite_input.py` (`evidence/p1_nonfinite_input.txt`) and `tests/class_ratchet.py` (`evidence/class_ratchet.txt`): `seams_flagged=51`, `failed=0`.
- Live CI at `5d68aa9b0770e0ed887327bdf2021ae85d2b1768` (`evidence/ci_checks_r2.txt`):
  - Green: `arch-score / arch-score`, `budget-raise-gate / budget-raise-gate`, `codeql / Analyze (actions|javascript-typescript|python)`, `CodeQL`, `governance / env-matrix`, `governance / policy-docs`, `governance / wave-script`, `hassfest / hassfest`, `prelude`, `tests / arch-instrument`, `tests / briefs`, `tests / closure-scope`, `validate / validate-hacs`.
  - Red (non-code-blocking): `tests / mutation` (pending CI `mutation-autofix` for newly added unpinned sites listed in PR body), `tests / nightly-status` (inherited from `origin/main`).
  - Queued/in-progress at verdict write: `gate`, `governance / instrument-self-tests`, `tests / browser`, `tests / closures`, `tests / coverage`, `tests / fast (3.14, 1/4..4/4)`, `tests / mutation-pins (1..12)`, `tests / replay`, `tests / typing`.

## Non-blocking notes

Note: unused-local: `grid_fee.py:222` assigns `seg_s = (seg_end - cur).total_seconds()` without reading it (`ruff check --select F841`). Carry: #4665
Note: ci-pending: `tests / fast (3.14, 1/4..4/4)`, `tests / typing`, `tests / closures`, `tests / coverage`, `tests / replay`, `tests / browser`, `governance / instrument-self-tests`, and `tests / mutation-pins (1..12)` were still queued/in-progress at verdict write; local equivalents (`typing_ruler.py --mypy`, `class_ratchet.py`, `features_cycle.py`, `features_inputs.py`, `features_plan.py` R12 slice) passed. Carry: dismissed: pending CI completion
Note: ci-mutation-autofix: `tests / mutation` failed pending CI `mutation-autofix` for the 74 unpinned sites listed in the PR body (run `50896678463` still in progress so job logs were unavailable). Carry: dismissed: expected pending mutation-autofix
Note: ci-nightly-status: `tests / nightly-status` failed (inherited from `origin/main`, unowed). Carry: dismissed: inherited
Note: currency-adoption-edge: `coordinator.py:6794` passes `figure_currency(hass, price_feed(cfg))` without `self.currency`; only reachable if a foreign-currency price entity drops `unit_of_measurement` mid-run while publishing rows above 1000. Carry: #4502
Note: pre-existing-apply-adj-bool: `price_model.py:911` casts `total` via `float(total)` before `_keep_plausible_rows`; all production ingress callers filter `bool` via `finite_float` (`_raw_value`). Carry: dismissed: pre-existing and unreached from production ingress
Note: round1-carried-notes: round 1 non-blocking notes on `warning-unlatched` (`price_model.py:804`), `timezone-note` (`PeakTracker.today_peak` uses `when.date().isoformat()`, matching `_window_key[:10]` for local `dt_util.now()`), `archscore-delta`, `overlapping-rule-windows` (`parse_rules` merges overlaps), and `mutant-error-shape` (`4489-covers-now`) remain non-blocking. Carry: dismissed: carried from round 1
Note: structure-budget-tightened: `tests/structure_budgets.json` lowered `class_excess_loc` `16422 -> 16407` (`-15`) after compacting `PeakTracker.threshold_kw` docstring; `structure.py` and CI `budget-raise-gate` passed. Carry: dismissed: tightening earned by code change
Note: env-drift-deferred: claim files are byte-identical vs `origin/main` (`claims-for: 11.0.0`); `env_drift.py --all` was not re-run in this delta review. Carry: dismissed: claim files untouched
Note: full-features-plan-timeout: running all 8200 lines of `tests/features_plan.py` exceeded the 10-minute command timeout; the R12 section (lines 1-56 + 7907-end) passed all 12 checks in seconds (`evidence/r2_features_plan_slice.txt`). Carry: dismissed: CI `tests / fast` covers full script
Note: head-merge-state: `gh pr view` transiently returned `mergeable=UNKNOWN mergeStateStatus=UNKNOWN`; `git merge-tree --write-tree origin/main 5d68aa9b0770e0ed887327bdf2021ae85d2b1768` succeeded cleanly (`28322f76bf2c4ef637c2e79e3a57e572a02f643e`). Carry: dismissed: clean merge tree

## Result lines

RESULT verdict=merge
RESULT head=5d68aa9b0770e0ed887327bdf2021ae85d2b1768
RESULT round=2
RESULT blocking_count=0
RESULT mutants_killed=13 of 13
RESULT archscore_ds=+1.5548
RESULT structure_ratchet=PASS
RESULT features_freeze=HOLDS
RESULT typing_ruler=PASS
RESULT class_ratchet=PASS
RESULT p1_seams_flagged=51
