Fix review: blocked 8b2ac2127f1a441c00908070c3539cce4f75722e tests-red: price_model.py R10 N-log-flood barrier, tariff.py P2 peak_tie_rule owner, and features.py #216/#2233 fail

PR: #4809 (`fix/r12-seam-money-tariff`, round 3)
Head: `8b2ac2127f1a441c00908070c3539cce4f75722e` (re-read live before publish; unchanged)
Prior head: `5d68aa9b0770e0ed887327bdf2021ae85d2b1768` (round 2 verdict `origin/probe/rev-4809-5d68aa9b:VERDICT.md`)
Base: `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` (`origin/main`)
Group: `R12-SEAM-money-tariff`
Delta: `5d68aa9b0770e0ed887327bdf2021ae85d2b1768...8b2ac2127f1a441c00908070c3539cce4f75722e` (1 commit, 14 files, +79/-1)

## Blocking findings (present at 8b2ac2127f; unaddressed by round 3)

Round 2 CI (`50896678463` on `5d68aa9b07`, `evidence/prior_ci_5d68aa9b.txt`) failed three fast shards (`1/4`, `2/4`, `3/4`). Round 3 fixed only `2/4` (`tests/guard_pins.py`). The failures in `1/4` (`tests/entities.py`, 3 of 3240) and `3/4` (`tests/features.py`, 2 of 6488) remain unchanged and were reproduced at `8b2ac2127f1a441c00908070c3539cce4f75722e` (`evidence/repro_blockers.txt`):

1. **`custom_components/heatpump_optimizer/price_model.py:804` (`_keep_plausible_rows`) — unlatched warning fails `R10 N-log-flood barrier` (`tests/entities.py`, `fast 1/4`):**
   - PR #4809 added `_LOGGER.warning('Dropped %d price row(s) exceeding %.0f per kWh (largest magnitude %.3g)', dropped, bound, worst)` without routing through `log_held` and without an allowlist entry in `tests/entities.py`.
   - Prior CI job `157111052257`: `FAIL R10 N-log-flood barrier: every unlatched WARNING/ERROR is on the reasoned list with its exact count -- a persisting condition goes through log_held  [mismatch {('price_model.py', '_keep_plausible_rows'): (1, 0)}; read 81 sites]`.
   - Reproduced at `8b2ac2127f` (`evidence/repro_blockers.txt`): AST inspection finds the 1 warning call in `_keep_plausible_rows`, and `_keep_plausible_rows` is absent from `tests/entities.py`.
   - Note: rounds 1 and 2 carried this as a non-blocking `Note: warning-unlatched`, missing that `R10 N-log-flood barrier` rejects it in CI.

2. **`custom_components/heatpump_optimizer/tariff.py:790-791` (`_tie_blend`) — `_PEAK_TIE_BAND` loaded outside `peak_tie_rule` owners (`tests/entities.py:4230-4235`, `fast 1/4`):**
   - PR #4809 extracted `_tie_blend` in `tariff.py:784-792`, moving `_PEAK_TIE_BAND` loads out of `tariff.py::_plateau_aware_topk_sum` and `tariff.py::_plateau_aware_topk_sum_batch` without registering `tariff.py::_tie_blend` in `peak_tie_rule`'s owners/dispositions.
   - Prior CI job `157111052257`: `FAIL P2 owners: peak_tie_rule ... [SEAM ['tariff.py:790 in _tie_blend', 'tariff.py:791 in _tie_blend'] OWNER-MISSING [] STALE-DISPOSITION [] DEAD-RULE False (hits=6)]`, cascading into `FAIL and each P2 fact fails on a new sibling outside its owner, and each refusal fires on its planted skip (null controls)` (reporting `peak_tie_rule` in every planted/unfenced/renamed set).
   - Reproduced at `8b2ac2127f` (`evidence/repro_blockers.txt`): `_PEAK_TIE_BAND` loads at `_tie_blend` lines `790` and `791` (plus lines `1031`, `1032`, `1054`, `1057`), and `_tie_blend` is absent from `tests/entities.py`.

3. **`tests/features.py:31207-31300` (`#216` recovery) — fails under `coordinator.py:6799` `covers_now` guard (`fast 3/4`):**
   - `_TIBBER_OK_PAIR` hardcodes a single row `"startsAt": "2026-09-02T00:00:00Z"`, and `_drive_outage_polls` executes with unfrozen `dt_util.now()`.
   - Prior CI job `157111052455`: `FAIL recovery after five failures reports 'after 5 failed cycle(s)' once (#216)  [INFO records: []]`.
   - Reproduced at `8b2ac2127f` (`evidence/repro_blockers.txt`): `covers_now(_TIBBER_OK_PAIR, now=unfrozen)` returns `False` at `2026-12-21T22:18:04.356235+00:00`, so `_fetch_tibber_prices` calls `_tibber_fetch_failed` instead of `_tibber_fetch_recovered`.

4. **`tests/features.py:85629-85639` (`#2233` empty days) — freezing `dt_util` around both fetches triggers bridging on the second fetch (`fast 3/4`):**
   - PR #4809 wrapped both `_fd_fetch` calls in `dt_util.freeze(_fd_mid + timedelta(hours=1))` (`2026-01-15T01:00Z`). The first fetch populates 96 held rows covering `2026-01-15T01:00Z`, so on the second (empty-days) fetch `_tibber_fetch_failed` sees `self._known_prices_for([plan_step_start(dt_util.now())])` is truthy and bridges instead of raising `UpdateFailed`.
   - Prior CI job `157111052455`: `FAIL #2233: an HTTP 200 with empty days fails the fetch and keeps the 96 held rows; the good fetch before it (null control) succeeds  [['ok', 96, 'ok', 96, 1]]`.
   - Reproduced at `8b2ac2127f` (`evidence/repro_blockers.txt`): returns `['ok', 96, 'ok', 96, 1]` instead of `['ok', 96, 'failed', 96, 1]`.

## Round 3 delta verification (all passed)

- **`tests/guard_pins.py:6702` (`threshold_kw` stub):** updated `threshold_kw=lambda tariff: 5.0` to `threshold_kw=lambda tariff, when=None: 5.0`. `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` (`evidence/guard_pins_tail.txt`): `ALL 606 GUARD PIN CHECKS PASSED` (resolves `R11-MUTPIN-coordinator ff55e496`).
- **13 `tests/features_cycle.py` mutant pins:** replayed every single-line mutation named in the 13 new `tests/mutation_ledger/killed_by/**/*.json` files against `tests/features_cycle.py` (`evidence/mutant_pins_13.txt`): baseline `rc=0`, `13/13 KILLED` (`rc=1`), worktree restored clean. Note: `coordinator.py:6799 GUARD_OFF d0359f82` crashed with `AttributeError: 'FakeHass' object has no attribute 'issues'`.
- **`tests/structure.py`** (`evidence/structure_tail.txt`): `STRUCTURE RATCHET PASSED` (21/21 metrics within budget, `class_excess_loc 16407 <= 16407`).
- **`tests/env_drift.py`** (`evidence/delta_and_hygiene.txt`): `python3 tests/env_drift.py --claims-only $(git merge-base origin/main HEAD)` exited `0` (`claims hygiene: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 ok`). Two-dot `python3 tests/env_drift.py --claims-only origin/main` exited `1` only because `origin/main` added 60 lines to `tests/golden/card_claimed_drift.txt` since merge-base `8178ae9f363a`; the PR's three-dot diff leaves both claim files untouched.
- **Protected files** (`evidence/delta_and_hygiene.txt`): `VERSION` (`11.0.0`), `custom_components/heatpump_optimizer/manifest.json` (`"11.0.0"`), `RELEASE_NOTES.md` (`## v11.0.0`), `tests/golden/claimed_drift.txt` (`# claims-for: 11.0.0`), and `tests/golden/card_claimed_drift.txt` have 0 diff lines against merge-base `8178ae9f363a`.
- **`tools/audit/seat/ref_privacy.py --check --ref HEAD`** (`evidence/delta_and_hygiene.txt`): `rc=0` (`34 file(s) with a push site, 13 guarded, 1282 line(s) added since 8178ae9f363a judged, 0 refused`).
- **`tests/closure.py no-copies`** (`evidence/delta_and_hygiene.txt`): passed.
- **`git merge-tree --write-tree origin/main 8b2ac2127f1a441c00908070c3539cce4f75722e`** (`evidence/delta_and_hygiene.txt`): clean (`799695fe82cd1dc68451f7f7f7350e097f80a464`, `LEDGER-MERGE: resolved tests/closures.json`).

## Non-blocking notes

Note: ci-pending: CI code run `50911436136` at `8b2ac2127f1a441c00908070c3539cce4f75722e` was still `queued`/`in_progress` at verdict write (`cancel-superseded`, `prelude`, `validate / validate-hacs` passed; 0 failed so far; `evidence/ci_live_8b2ac212.json`). Carry: dismissed: pending CI completion
Note: pr-body-red-checks: the PR body `## Red checks` section at `8b2ac2127f` does not account for the `tests / fast (3.14, 1/4)` (`tests/entities.py`) and `tests / fast (3.14, 3/4)` (`tests/features.py`) failures from run `50896678463`. Carry: #4809
Note: ci-mutation-autofix: remaining unpinned sites (outside the 13 pinned in round 3) wait on CI `mutation-autofix` once fast shards pass. Carry: dismissed: pending mutation-autofix
Note: ci-nightly-status: `tests / nightly-status` was inherited red from `origin/main`. Carry: dismissed: inherited
Note: unused-local: `grid_fee.py:222` assigns `seg_s` without reading it (carried from round 2). Carry: #4665
Note: round-limit: this is round 3; from round 4 onward, `fix-review.md` requires a re-cut. Carry: #4809

## Result lines

RESULT verdict=blocked
RESULT head=8b2ac2127f1a441c00908070c3539cce4f75722e
RESULT round=3
RESULT blocking_count=4
RESULT guard_pins=606/606
RESULT delta_mutants_killed=13 of 13
RESULT structure_ratchet=PASS
RESULT env_drift_merge_base=PASS
RESULT ref_privacy=PASS
