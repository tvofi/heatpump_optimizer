Fix review: merge f0ebb9673cce8c28da3fa9c80c57ed9567822b94
pending-ci: gate
Note: ci-pending: synchronize run 51946699676 still has tests / closures and tests / coverage in progress, governance / instrument-self-tests cancelled, and tests / nightly-status and tests / replay failed at snapshot time; all 4 tests / fast shards and tests / mutation passed.
Note: local-timeout: tests/structure.py timed out at 600s locally under shared-VM contention (all 4 CI tests / fast shards passed at this head).

Adversarial delta fix-review of PR #4940 (`fix/r12-batch-g`) at `f0ebb9673cce8c28da3fa9c80c57ed9567822b94` covering ONLY the conflict-resolution delta between the previously reviewed head `29f5879b27cb59b8885d99bdaf42b9dd6fa72c4d` (verdict comment `8090501370`) and the merge with `#4937` (`1482198b4657f1c12480ac8984bd4d99700bf03b`, tree-identical to `origin/main` `0bba75592750000e6ef6c349aba9be5db8cb853a`).

## Delta Findings

None.

## Verification

1. **4 hand-resolved conflict files (`evidence/remerge.diff`, `evidence/symmetry_audit.txt`)**:
   - `git diff --name-only` between `git merge-tree --write-tree` (with `ledgermerge` driver) and `f0ebb9673cce8c28da3fa9c80c57ed9567822b94` lists exactly the 4 conflict files: `coordinator.py`, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_surface.py`.
   - `custom_components/heatpump_optimizer/coordinator.py` (`_record_accuracy`, lines 8716-8778): dropping the duplicate `elapsed = _utc_age_seconds(...)` and nested `if pairs_interval(...)` block from `#4937`'s side preserves both `#4940` and `#4937` semantics. `opened = (pending or {}).get("when")` is captured before `if not pairs_interval(elapsed, _longest_h(self, PAIR_MAX_H)): pending = None`, so `power_frozen` and `indoor_frozen` receive `since=opened` identically to `#4937` whether paired or unpaired; `_fold_flow_lift`, `space_frozen`, and `_ceiling_frozen` execute only when paired and receive `opened`/`since=opened`; `interval_cost(...)` and `cycle_draw.mean_kw(...)` from `#4940` run directly on the hoisted `elapsed`. The only line-multiset difference is `#4937`'s shortened 1-line comment kept at `#4940`'s 8-space indent.
   - `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_surface.py`: exact line-multiset matches for both `#4940` (`abdbc164..29f5879b` vs `1482198b..f0ebb967`) and `#4937` (`abdbc164..1482198b` vs `29f5879b..f0ebb967`). Disjoint helper prefixes (`_sb_`/`_rs_`, `_jg_`/`_lb_`, `_wp_`/`_why_`) with no global-state leak across section boundaries.
2. **All other shared files and invariants (`evidence/symmetry_audit.txt`, `evidence/structure_budgets_check.txt`)**:
   - All 7 other files touched by both PRs (`dhw_learning.py`, `tests/closures.json`, `tests/entities.py`, `tests/features.py`, `tests/features_actuation.py`, `tests/features_plan.py`, `tests/mutation_survivors.json`) are exact line-multiset matches on both sides. File sets before and after merge are identical (`[]` differences).
   - `tests/structure_budgets.json` resolved via `ledgermerge` (`recorded_at` unchanged from `#4940`); all 25 numeric metrics are downward or equal vs both `0bba75592750` (`class_excess_loc` 15414->15400, `max_class_loc` 6630->6626, `module_excess_loc` 19764->19720) and `29f5879b27cb` (`class_excess_loc` 15415->15400, `max_class_loc` 6633->6626, `max_method_loc` 340->333, `module_excess_loc` 19747->19720, `seam_cut_total` 401->400).
   - `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, and `tests/golden/card_claimed_drift.txt` are untouched vs `0bba75592750`.
3. **Targeted checks (`evidence/targeted_checks.txt`, `evidence/features_*_tail.txt`)**:
   - `tests/features_inputs.py`: `ALL 380 FEATURE CHECKS (inputs) PASSED`
   - `tests/features_model.py`: `ALL 713 FEATURE CHECKS (MODEL SEAM) PASSED`
   - `tests/features_surface.py`: `ALL 1360 FEATURE CHECKS (surface) PASSED`
   - `py_compile`, `tests/entities.py:52898` AST guard tokens, single `pairs_interval` call check, and 4-case `_record_accuracy` probe (paired, unpaired, `pending=None`, `mean_kw=None`): all OK.
4. **Live CI snapshot (`evidence/ci_snapshot.txt`)**:
   - All 4 `tests / fast (3.14, 1/4..4/4)` shards and `tests / mutation` passed on run `51946699676`.
   - `tests / nightly-status` and `tests / replay` failed (note: PR body and comment `8090501370` attribute `replay` `cycle_cost` to pre-existing main behavior; logs are unavailable until run `51946699676` completes). `governance / instrument-self-tests` was cancelled; `tests / closures` and `tests / coverage` were in progress.

## Round

Delta conflict-resolution review on PR #4940 after merging `#4937` (`origin/main` `0bba75592750`). Prior verdict on `29f5879b27cb` (`8090501370`) stands for non-conflicting code.
