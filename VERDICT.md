Fix review: blocked 4c7418a5b6ef654ce57844de85cb0af535814604 harness: dev/audit/rounds/round4/D6/claims.py:623 still reads deleted OPTIONS._MENU_LABELS, crashing tests/harness_headers.py (tests / fast (3.14, 4/4))
Note: red-check: tests / fast (3.14, 4/4) (job 157060799591 on 0fb23b749921) failed on tests/harness_headers.py because dev/audit/rounds/round4/D6/claims.py:623 reads deleted HeatPumpOptimizerOptionsFlow._MENU_LABELS; PR body ## Red checks omits tests / fast (3.14, 4/4).
Note: red-check: tests / fast (3.14, 3/4) node tests/card_drift.mjs 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 was pre-existing on v11.0.0 (heatpump-optimizer-card.js is 1114050 bytes, exceeding default 1 MiB maxBuffer in showAt()); fixed on origin/main by #4806 (954510d617).
Note: red-check: tests / replay (job 157060799537 on 0fb23b749921) failed 1/225 checks on synthetic-dhw-only.json cpu_ratio 2.434 > 2.274; unrelated host timing spike.
Note: red-check: governance / env-matrix (job 157051107325) and tests / nightly-status (job 157051107435) are pre-existing/unrelated to PR #4810.
Note: env-drift-two-dot: tests/env_drift.py --claims-only origin/main exits 1 only because #4806 (954510d617) added 60 lines to tests/golden/card_claimed_drift.txt on origin/main after merge-base 8178ae9f363ace2c6a66a59ee2322d0c08012cb7; --claims-only against the merge-base exits 0 (ok) and both claim files are byte-identical to merge-base.
Note: historical-harnesses: non-live-header dev/audit/rounds/ scripts (round3, round9, round10, round11) still reference deleted _MENU_LABELS, _TOP_MENU, or const.PLATFORMS; none are executed by tests/harness_headers.py.
Note: ci-pending: checks for 4c7418a5b6ef654ce57844de85cb0af535814604 were still queued/in_progress at verdict time (evidence/local_checks.txt).

Round: 2
PR: #4810 (fix/r12-seam-dead-state)
Head: 4c7418a5b6ef654ce57844de85cb0af535814604
Previous head: 0fb23b749921d5eaeb5a161235e48d43770d2905
Merge-base: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7
Origin/main: 89df4c1b29d87e25e92ff3b0a435cff51c461535 (role delta empty; merge-tree exit 0)
Issue: #4674

Blocker (reproduced at 4c7418a5b6ef654ce57844de85cb0af535814604):
- `tests / fast (3.14, 4/4)` (job 157060799591 on run 50879441378) failed `tests/harness_headers.py` (12 of 112 checks failed) because `dev/audit/rounds/round4/D6/claims.py` (a `live-header` harness in `tests/harness_headers.py`'s `REGISTER_DIRS`) exits 1 at line 623:
  `for _step in OPTIONS._MENU_LABELS:` -> `AttributeError: type object 'HeatPumpOptimizerOptionsFlow' has no attribute '_MENU_LABELS'`.
- Directly reproduced at 4c7418a5b6ef654ce57844de85cb0af535814604 (`evidence/claims_py_repro.txt`). Round 2 modified only `tests/features.py` and did not update `dev/audit/rounds/round4/D6/claims.py`.
- `dev/audit/rounds/round4/D6/claims.py` is the only `live-header` harness under `dev/audit/rounds/` referencing any of the 10 deleted symbols.
- `a16:debug_inline` / `a16:debug_capped` `FAIL` lines in job 157060799591 are passing self-test fixture output inside `harness_headers.py`, not failures.

Delta verification (0fb23b749921d5eaeb5a161235e48d43770d2905...4c7418a5b6ef654ce57844de85cb0af535814604):
- Scope: `tests/features.py` only (7 insertions, 7 deletions); production files are byte-identical to 0fb23b749921d5eaeb5a161235e48d43770d2905 (`evidence/delta_diff.txt`).
- `tests / fast (3.14, 3/4)` (`tests/features.py`, job 157060799638):
  - Removed deleted `("dhw_temperature", "_dhw_temperature", 53.75)` from `_T6_PROPERTY_PAIRS` and updated label `six` -> `five`; verified all 5 remaining entries exist as properties on `HeatPumpOptimizerCoordinator` and `dhw_temperature` is absent.
  - Added `async_wait_for_read` to `_T2Store` (compacting lines to keep the frozen 106226-line cap) and `_T4FullStore`, and subclassed `_T3SavingStore` in `_T3FullStore` (inheriting `__init__`, `async_load`, and `async_wait_for_read`, overriding `async_save` to raise `RuntimeError("no space left on device")`); verified via direct class/method checks (`evidence/local_checks.txt`).
  - `tests/card_drift.mjs` failure against `8178ae9f363ace2c6a66a59ee2322d0c08012cb7` confirmed pre-existing (`heatpump-optimizer-card.js` is 1114050 bytes > Node's 1 MiB default `maxBuffer` in `showAt()`; fixed on `origin/main` in #4806 / 954510d617).
- `tests / coverage-ratchet` (job 157099260947):
  - Caused by `tests / coverage` (job 157060799490) logging `ran tests/features.py exit=1 wall=1744s` when `tests/features.py` crashed at `W5-G7 t6` (line ~57630), leaving modules tested after line 57650 under-covered (all 15 modules reported below 95.0 % have references after line 57650; e.g., `early_cutoff`, `flow_limit`, `room_record`, `duty_legs` have 0 references before line 57650). Resolved by the `_T6_PROPERTY_PAIRS` fix pending green CI.
- `tests / replay` (job 157060799537):
  - Failed 1 of 225 checks: `synthetic-dhw-only.json: cycle_cost [1 offender(s): cpu_ratio 2.434 over its budget 2.274]`. Host timing spike; PR #4810 deletes only dead/test-only symbols and Round 2 touches only `tests/features.py`.

Required checks run at 4c7418a5b6ef654ce57844de85cb0af535814604 (`evidence/local_checks.txt`):
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (all 21 metrics at budget, `recorded_at 8178ae9f363a`).
- `python3 tests/env_drift.py --claims-only origin/main`: exit 1 due to two-dot comparison against #4806's `card_claimed_drift.txt` additions on `origin/main`; `python3 tests/env_drift.py --claims-only 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `claims hygiene: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 ok` (exit 0).
- `python3 tests/closure.py no-copies`: passed (exit 0).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (106226 lines).
- `python3 tools/audit/seat/ref_privacy.py --check --ref HEAD`: `0 refused` (exit 0).
- `VERSION` (11.0.0), `custom_components/heatpump_optimizer/manifest.json` (`"version": "11.0.0"`), `RELEASE_NOTES.md` (`## v11.0.0`), `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt`: untouched relative to merge-base.
- `tests/features.py` Round 2 fakes and `_T6_PROPERTY_PAIRS`: verified directly (full `features.py --sample` cited to CI rather than re-run locally).
- `dev/audit/rounds/round4/D6/claims.py`: exit 1 (`AttributeError` on deleted `OPTIONS._MENU_LABELS`).

Action needed to unblock:
- Update `dev/audit/rounds/round4/D6/claims.py:623` to read the owning production structure instead of the deleted `OPTIONS._MENU_LABELS` (and add `tests / fast (3.14, 4/4)` to `## Red checks` if answering prior-head red checks).
- Note that CI `tests / card_drift.mjs` will also clear once `origin/main` (#4806) is merged or rebased in.
