Fix review: merge 07761b5142015ba0e9e5234181932b0f02e719f3

Round: pre-PR local adversarial review (1/2) of `R12-TEXT-comments-tooling` (`tests/` and `dev/audit/harnesses/`).
Code ref: `origin/handoff/r12-text-comments-tooling-tests` at `07761b5142015ba0e9e5234181932b0f02e719f3`.
Body ref: `origin/handoff-wip/r12-text-comments-tooling-tests-body` at `b9b537158cdc2171aa4b76a1f2a04df801f4782f`.
Stacked base: `65294ac8711492abc95e776a61b03ed4205fbeae` (criss-cross merge of `25e21cba8e36db9b252c6994eee083f595340870` and `266b007092f0f92ba9a32388a397227a610d4a72`, both ancestors of `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`).

Note: body-inaccurate: BODY.md states it restored the opening docstring delimiter in `dev/audit/harnesses/budget_share.py` and rewrote historical scratch path comments in `dev/audit/harnesses/thermal_parity.py`. Against both `65294ac8711492abc95e776a61b03ed4205fbeae` and `5b44b10d9568`, `budget_share.py` already had its opening triple-quote delimiter, and `thermal_parity.py` line 9 (`seat scratch`) is unchanged while line 24 updated `tools/audit/README.md` to `dev/audit/README.md` (which exists).
Note: comment-wording: `dev/audit/harnesses/cop_duty_floor.py` reworded "a day's solve per tick is the open loop's runtime times ~15, so the horizon is shortened" to "shorter than a day to keep runtime ~15x lower" (`HORIZON_H = 3.0`), slightly altering the stated baseline of the ~15x factor.
Note: body-refusal-stale: `REFUSAL` in the body ref records a conflict against `v11.3.1` (`d8f38327b872`) in `tools/ci/selftest_closures.json`; current `origin/main` (`aa618b5ad1461b66b60f3ced11609eff1dbfab0d`) merges cleanly with exit 0.
Note: unrun-heavy: Under the light-seat constraint, `tests/entities.py` (~67m recorded runtime) was cancelled after passing initial checks with `PYTHONPATH=tests/hastub` (running without `PYTHONPATH=tests/hastub` failed on `ModuleNotFoundError: No module named 'homeassistant'`). `tests/comment_ratchet.py`, `tests/layout.py`, `tests/structure.py`, `rules_sync.mjs`, `check-wave-script.mjs`, `shell_hazard.py`, and D5 harnesses C1-C6 were not re-run; BODY.md's quoted `comment_ratchet.py` counts (`long_units_base=2222` to `long_units_head=1947`) are not re-derived here.
Note: pre-existing-privacy-context: One wrapped docstring line in `dev/audit/harnesses/dhw_short_charge.py` retains a contributor handle already present in the base commit; it is not newly introduced, and `ref_privacy.py guard` exited 0.

RESULT scope files=317 status=M tests=20 dev_audit_harnesses=297 py=283 sh=21 mjs=13 other=0
RESULT sensitive_files_vs_65294ac=0 sensitive_files_vs_266b007092f=0 (VERSION, manifest.json, RELEASE_NOTES.md, *_budgets.json, claimed_drift)
RESULT py_syntax_base_errors=0 py_syntax_head_errors=0 py_ast_diffs_ignoring_docstrings=0 py_directive_diffs=0
RESULT mjs_node_check_failures=0 sh_bash_n_failures=0 non_py_non_comment_lines_changed=0 non_py_directive_diffs=0
RESULT comment_ratchet_code_of_exact_diffs=0 comment_ratchet_code_of_nonblank_diffs=0
RESULT git_diff_check_exit=0
RESULT merge_tree_origin_main exit=0 tree=c1f8ef30dd3fbe632338183dbdce42df791f15ab ledger_merge_resolved="tests/closures_recorded/tests/features_surface.py.json,tests/closures.json,tests/case_closures.json"
RESULT policy_lint exit=0 errors=0 files=58 known_bad=5/5 fixture_ok=98_errors_329_pins
RESULT brief_lint exit=0 errors=0 files=43
RESULT ref_privacy_guard_over_25e21cba8e36 exit=0
RESULT ref_privacy_guard_over_65294ac87114 exit=0
RESULT tmp_paths_check exit=0 refused=0 stale_allow=0 ledger_lines_added_since=25e21cba8e36
RESULT entities_py status=skipped_light_seat_constraint

Spot-checks verified:
- `dev/governance/roles/` drift `25e21cba8e36...origin/main`: empty.
- `dev/audit/README.md` exists (`thermal_parity.py`, `k1725_blas_kernel_gap.py`).
- `7d1303e774` (`classify_busy_domain.py`): confirmed commit removed `blind_classify_readers`; absent under `tools/`.
- `a49c3d5c07` (`cop_duty_floor.py`): confirmed commit removed `dev/programme/carries/carry-2065.json`.
- `4056a2c5e2` (`r10_ci_slim/c7_replay.py`): confirmed commit dropped C7(c); `pins_due` and `pins_measured` absent from `tools/ci/prelude.py`.
- `409bbe9298` (`r10_codescan_wait_race.py`): confirmed commit renamed `wait_earlier` to `wait_sources`; later changed in `72241ef201f`.
- `coordinator._fold_flow_lift` (`r10_cop_gate_vent.py`): confirmed defined at `custom_components/heatpump_optimizer/coordinator.py:929`.
- `tests/card.mjs` link-census comment matches lines 523-524 (block and line comment blanking preserving newlines).
- `tests/closure.py` `#1243` numbers (`976`, `978`, `78`, `898`) and `#229`/`#951` references remain present after re-wrapping.
- `tests/arch_score.py` line 12 trimmed ", even to the right verdict," while preserving the rule that any case that turns fails until `calibrate.py --record`.
