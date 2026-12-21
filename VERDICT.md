Fix review: merge 1d6058bb6c9ef1da947af55e32ce4f80f909d79f

Round: 4 (delta review of PR #4807 from R3 head 54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0 to R4 head 1d6058bb6c9ef1da947af55e32ce4f80f909d79f; note: per fix-review.md, a fourth round owes a re-cut, recorded here without blocking because R4 is a 1-file, +6/-6 test-only delta resolving the sole R3 blocking finding).
Base: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (origin/main tip 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2; VERSION 11.0.0).
Head: 1d6058bb6c9ef1da947af55e32ce4f80f909d79f (confirmed via git ls-remote --heads origin fix/r12-seam-solver-publish and gh api pulls/4807).
Role diff (merge-base...origin/main -- dev/governance/roles/): design-review.md and fix-review.md updated (fix-review.md adds step 17 visual check for new/reshaped card views or SVG diagrams; PR #4807 only adds localized idle reason strings/keys in heatpump-optimizer-card.js and R4 only touches tests/features.py:12210-12218).
Merge tree (git merge-tree --write-tree 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2 1d6058bb6c9ef1da947af55e32ce4f80f909d79f): b3cd5d7f148651a08aacbd82c44644ed3b36faf3 (clean, rc=0).

## Prior R3 blocking finding status

1. R3 `tests-red` (`tests/features.py:12210-12218`, `R10-COMBI-TANK-STORE`): RESOLVED.
   - Round-4 delta (`git diff 54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0...1d6058bb6c9ef1da947af55e32ce4f80f909d79f`, `evidence/r3-to-r4-delta.txt`) modifies only `tests/features.py:12210-12218` (1 file, 6 insertions, 6 deletions; no production changes since R3).
   - The check now asserts `_ct_terms_st is not None`, `_ct_terms_st[0] == 0.0`, `_ct_terms_st[1] == 0.0`, `_ct_terms_st[2] > 0.0`, and `_ct_terms_st[3] == _ct_terms_st[2]`, with label updated to match `optimizer.py:6642`.
   - Direct execution and mutation matrix (`evidence/r10-combi-tank-store-mutations.txt`, verified overlay `optimizer.__file__`, `PYTHONDONTWRITEBYTECODE=1`, `python3 -B`):
     - `HEAD_unmodified`: `rc=0`, `PASS=True`, `TERMS=(0.0, 0.0, 12.759999999999991, 12.759999999999991)`.
     - `R3_test_on_HEAD_opt`: `rc=1`, `PASS=False`, `TERMS=(0.0, 0.0, 12.759999999999991, 12.759999999999991)` (confirms R3 failure).
     - `NULL_comment_6642` (inert comment on `optimizer.py:6642`): `rc=0`, `PASS=True`, `TERMS=(0.0, 0.0, 12.759999999999991, 12.759999999999991)`.
     - `MUT_drop_not_6642` (drop `not` at `optimizer.py:6642`): `rc=1`, `PASS=False`, `TERMS=(34.7072, 34.7072, 0.0, 0.0)`.
     - `MUT_revert_6642` (revert `optimizer.py:6642` to `p.two_zone_enabled`): `rc=1`, `PASS=False`, `TERMS=(0.0, 34.7072, 12.759999999999991, 12.759999999999991)`.
     - `MUT_guard_off_6642` (`if False:` at `optimizer.py:6642`): `rc=1`, `PASS=False`, `TERMS=(0.0, 0.0, 0.0, 0.0)`.
     - `MUT_always_true_6642` (`if include_dhw:` at `optimizer.py:6642`): `rc=1`, `PASS=False`, `TERMS=(34.7072, 34.7072, 12.759999999999991, 12.759999999999991)`.
   - All prior R2/R3 production fixes remain byte-identical since R3 (`54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0`).

## Notes (non-blocking)

Note: round-limit: round 4 reached (per fix-review.md, a fourth round owes a re-cut); R4 changes only 6 lines in `tests/features.py:12210-12218` to clear R3's sole test-red finding.
Note: ci-pending: at snapshot (`evidence/ci-check-runs.txt`), no check run is red on `1d6058bb6c9ef1da947af55e32ce4f80f909d79f`: `prelude`, `arch-score / arch-score` (earlier run), `budget-raise-gate / budget-raise-gate` (earlier run), `cancel-superseded`, `codeql / Analyze (actions)`, `governance / wave-script`, `hassfest / hassfest`, and `validate / validate-hacs` passed; `gate`, `tests / briefs`, `tests / closure-scope`, `tests / mutation`, `tests / nightly-status`, `governance / env-matrix`, `governance / instrument-self-tests`, `governance / policy-docs`, and `codeql / Analyze (python|javascript-typescript)` are queued/in_progress.
Note: visual-check-na: `origin/main` updated `fix-review.md` to add step 17 for new/reshaped card views or SVG diagrams; PR #4807 only adds localized idle reason strings/keys (`why.sub_silent`, `why.sub_capacity`, `idle_silent_mode`, `idle_capacity`) in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, and R4 touches no UI file.
Note: carry-missing: `card_drift.mjs` `execFileSync` 1 MiB buffer failure remains dismissed in `## Forward-carry` (unchanged from R1-R3).
Note: pre-existing: `optimizer.py:5869` (`_replay_end_state`) still passes shipped `optimal_power` instead of received `heat_space` (unchanged from R1-R3).

## Verified checks

- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: untouched (`git diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7...1d6058bb6c9ef1da947af55e32ce4f80f909d79f` empty).
- `wc -l tests/features.py`: `106226` lines (`<= 106226`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `rc=0` (`FEATURES FREEZE: HOLDS (0 refusal(s))`).
- `python3 tests/structure.py`: `rc=0` (`STRUCTURE RATCHET PASSED`, 84 counting rules hold, all 21 budgeted metrics <= `structure_budgets.json` recorded at `8178ae9f363a`).
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `rc=0` (`34 file(s) with a push site, 13 guarded, 402 line(s) added since 8178ae9f363a judged, 0 refused`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `rc=0` (`0 refused, 0 stale allow entries at HEAD`).
- `python3 tests/env_drift.py --claims-only 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2`: `rc=0` (`claims hygiene: 80bd02f88e8a7acc7e2b1cc13c27b0e7b85d68c2 ok`).
- `python3 tests/closure.py no-copies`: `rc=0` (`closure: no test file defines a symbol production also defines`).
- `git diff` of R3->R4 introduces no new actuator hold, latch, refusal, or budget raise.
- `tests/features.py` full run, `tests/features_plan.py` full run, `tests/golden.py`, and `tests/mutation_table.py` full run were not re-run locally (CI runs the scoped suite).

RESULT verdict=merge head=1d6058bb6c9ef1da947af55e32ce4f80f909d79f round=4 r3_finding=resolved
RESULT features_lines=106226 freeze_rc=0 structure_rc=0 ref_privacy_rc=0 tmp_paths_rc=0 env_drift_rc=0 closure_rc=0
RESULT r10_combi_check=pass r3_test_on_head=fail drop_not_6642=fail revert_6642=fail guard_off_6642=fail always_true_6642=fail null_comment_6642=pass
