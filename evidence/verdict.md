Fix review: merge 84d5833db0cb7cd01cb2701d825f99753f93cc40
bus-nonce: 69da87c5f4916fe7ba6f3c607269a79f

Round: 4 (delta review of `2ba4f9dd0899..84d5833db0cb7cd01cb2701d825f99753f93cc40` on PR #4963, Tools Batch 6).

RESULT delta_files=2 count
RESULT delta_closures_added=379 count
RESULT delta_closures_removed=0 count
RESULT entities_harness_py_total=385 count
RESULT closure_layout_errors=0 count
RESULT closure_phantoms=0 count
RESULT closure_selftest_passed=137 count
RESULT closure_selftest_total=137 count
RESULT structure_ratchet_rc=0 count
RESULT policy_lint_errors=0 count
RESULT ci_predict_rc=0 count
RESULT ci_predict_under_scoped=0 count
RESULT prepr_bash_n_rc=0 count
RESULT pinert_mjs_predict_rc=1 count
RESULT pinert_mjs_apply_inert_rc=0 count
RESULT pinert_mjs_repredict_rc=0 count
RESULT pinert_py_mutant_rc=0 count
RESULT pleft_predict_rc=1 count
RESULT pleftrec_repredict_rc=0 count
RESULT body_push_pinert_refuse_rc=1 count
RESULT custom_components_files_changed=0 count

Checks performed:
- Delta `2ba4f9dd0899..84d5833db0cb7cd01cb2701d825f99753f93cc40` touches only `tests/closures.json` (+379/-0, strictly `closures["tests/entities.py"]`, `inert_reads` unchanged) and `tools/pr/prepr.sh` (+4/-4, switching `pinert` fixture from `dev/audit/harnesses/zz_planted.py` to `dev/audit/harnesses/zz_planted.mjs`). See `ev/delta_and_merge.txt`.
- `tests/closures.json`: all 379 added paths exist on disk, are top-level `dev/audit/harnesses/*.py` (no `__init__.py`), match `closure._is_header_corpus()`, are sorted with 0 duplicates, 0 `layout_errors`, 0 phantoms across the entire table, and 0 top-level `dev/audit/harnesses/*.py` remaining under `inert_reads`. Combined with 6 pre-existing entries, `closures["tests/entities.py"]` holds all 385 top-level `dev/audit/harnesses/*.py` files, equal to `closures["tests/harness_headers.py"]`, `closures["tests/class_ratchet.py"]`, and `git ls-files`. See `ev/closures_audit.txt`.
- `git merge-tree --write-tree origin/main HEAD`: clean via `LEDGER-MERGE` (`closures.tests/entities.py`: `1132 - 2` retired carries on `origin/main` = `1130`). `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `custom_components/` are untouched vs merge base `555db4e38bb400f5d30012912511ef78b0aa6c05`. `dev/governance/roles/` has no drift vs `origin/main`.
- `python3 tests/closure.py selftest`: ALL 137 closure shrink pins PASSED (`rc=0`).
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`rc=0`, all 25 budget metrics within `recorded_at d8f38327b872`).
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`, `rc=0` (emits non-fatal `fatal: Not a valid object name audit-round2-evidence` under `--no-tags`).
- `python3 tools/pr/ci_predict.py --base origin/main`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 555db4e38bb4` (`rc=0`, 0 `UNDER-SCOPED`). Direct checks of `under_scoped`, `inert_siblings`, `left_inert`, and `self_test_reads` return 0 at both `2ba4f9dd0899` and `84d5833db0cb`.
- Targeted `pinert` adversarial proof (`ev/pinert_targeted.txt`): `dev/audit/harnesses/zz_planted.mjs` is INERT (beside 19 listed `.mjs` siblings) and triggers `INERT READS` for `tests/class_ratchet.py` and `tests/harness_headers.py` (`rc=1`), clears cleanly with `--apply-inert` (`rc=0`, `layout_errors: 0`), and `body_push.sh` refuses the un-applied head (`rc=1`). Mutant control `dev/audit/harnesses/zz_planted.py` triggers no `INERT READS` (`rc=0`), confirming the prior fixture went vacuous after `_is_header_corpus()` moved top-level `dev/audit/harnesses/*.py` out of `INERT`. `pleft` (`agreement_two_pr.mjs`) triggers `UNDER-SCOPED` (`rc=1`) and `pleftrec` clears (`rc=0`).

Note: round-4: this is review round 4 on PR #4963; per `fix-review.md`, a re-cut is owed if another round is required.
Note: unverified-count: full `bash tools/pr/prepr.sh --self-test` (claimed 632/632) hit the 600s command timeout under shared host load (load avg 6.96-9.47 on 4 cores), completing 69 `ok` lines and 0 `FAIL` lines before timeout. `bash -n tools/pr/prepr.sh` and the targeted `pinert`/`--apply-inert`/`pleft`/`body_push.sh` suite passed directly (`ev/pinert_targeted.txt`).
Note: closure-evidence: `ci_predict.py` predicts 0 `UNDER-SCOPED` at both parent `2ba4f9dd0899` and head `84d5833db0cb` because data-file reads are unseen statically. `tests/entities.py` has no `inert_reads` for top-level `dev/audit/harnesses/*.py` at `555db4e38bb4` or `2ba4f9dd0899`; runtime necessity depends on the Linux CI `strace` recording (`4064.8s` recorded, not re-run per `fix-review.md` step 11). If unused at runtime, the 379 entries are a safe over-approximation (editing a top-level `dev/audit/harnesses/*.py` also selects `tests/entities.py`).
Note: selftest-probe: `tools/ci/selftest_closures.json` line 18258 still lists `dev/audit/harnesses/zz_planted.py` under `probes` (absorb-managed).
Note: live-checks: GitHub check-runs are outside this cloud worker's boundary; confirm required checks green before merge.
