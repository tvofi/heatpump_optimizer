Fix review: blocked 3af4ce039cec4ba3e73fd24241c5c8b206b35889 workflow-yaml: unquoted colon-space in .github/workflows/tests.yml:1018 step name breaks YAML parsing
bus-nonce: 9aec0826fc0d37750d2f77629b9be6e3
Round: 2

Delta review of `3af4ce039cec4ba3e73fd24241c5c8b206b35889` (`refs/heads/handoff/r12-owner-merge-methods-r2`) over Round 1 head `b3f00d856d76548f0a6dd31e9e88a9f12c26e7ce` (prior verdict `origin/probe/rev-pr-mm-9a4c951e` at `c422467c797d51dc68e1cb542dc127f8d228350f`).
Merge commit `4142437f57` is a clean merge of `origin/main` `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` (`git show --remerge-diff --stat 4142437f57` empty); PR delta is `3af4ce039cec4ba3e73fd24241c5c8b206b35889` (11 files, +302/-122).
`git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`: empty (current with `origin/main`).
`git diff --stat origin/main...3af4ce039cec4ba3e73fd24241c5c8b206b35889 -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md tests/golden/ '*_budgets.json'`: empty (untouched).
`git merge-tree --write-tree origin/main 3af4ce039cec4ba3e73fd24241c5c8b206b35889`: exit 0 (`a2b0bdb0cccd93936604d1e3adcea7b343de985a`, clean merge).

## Prior Round 1 blocker status

1. **Retired path in `dev/governance/roles/orchestrator.md` (`tests/layout.py --guard`)**: **RESOLVED.** Section 4 was restored verbatim from `origin/main`; `python3 -I tests/layout.py --guard --base origin/main` exits 0 (`0 refusal(s)`, `ev/layout_guard.txt`; also `0 refusal(s)` vs `b1664ef07e3f`).
2. **Fail-open edges in `tools/audit/seat/merge_train.py` `P-R12-CIPROXY-SELFTEST-CANCELLED` (2a-2e)**: **RESOLVED.** Reproduced in `ev/ciproxy_waiver_probe_r2.txt`:
   - (2a) `selftest_status="fail"` and (2f) `selftest_status="skipped"` both fail closed with `Stop("selftests: ...")`.
   - (2b) `startup_failure`, `action_required`, `timed_out`, and `failure` all fail closed with `Stop("selftests: ...")`.
   - (2c) Cancelled `pr-contract / pr-contract`, `budget-raise-gate / budget-raise-gate`, and `codeql / Analyze (python)` all return `not-ready/red-introduced` even on `ciproxy_lane=True`.
   - (2d) `intro = None` keeps `governance / instrument-self-tests` in `pending` and `waits_mrg` on `ciproxy_lane=False` (`A4` and `A9` both return `pending/checks`).
   - (2e) Carried ancestor receipt (`carried_from='b'*40`) and (2h) `head != live` both fail closed with `Stop("selftests: ...")`.
   - Positive exact-head control (`POS-exact-pass`) returns `ready/None` with `governance / instrument-self-tests` in `pending`.
3. **`SLOW_RUNNER` retry consumer (`tools/ci/sweep.py`)**: **Consumer RESOLVED, but new YAML blocker introduced in `.github/workflows/tests.yml:1018` (see below).** `sweep.py` detects `SLOW_RUNNER_STEP` failure on `run_attempt == 1` with no unrelated code job failures and calls `rerun-failed-jobs` once; `sweep.py --self-test` passes `169/169`, and 3/3 in-memory mutants (`slow_runner=False`, `no_attempt_cap`, `ignore_unrelated_failure`) are killed (`ev/sweep_mutants.txt`).

## Remaining Blocker (Round 2)

1. **Invalid YAML in `.github/workflows/tests.yml:1018` breaks workflow parsing (`ev/tests_yml_yaml.txt`)**:
   - Line 1018 reads `- name: SLOW_RUNNER: fail fast for single retry` (unquoted colon-space inside a plain YAML scalar).
   - `yaml.safe_load` fails with `yaml.scanner.ScannerError: mapping values are not allowed here in ".github/workflows/tests.yml", line 1018, column 26`.
   - `.github/workflows/ci.yml` and `.github/workflows/gate-sweep.yml` both parse cleanly.
   - Fix: quote the step name on line 1018 as `- name: "SLOW_RUNNER: fail fast for single retry"` (verified in-memory that quoting line 1018 alone makes `tests.yml` valid YAML while preserving the exact string matched by `sweep.py:125`).

## Verification results

- `RESULT tests_yml_yaml=1` (blocker above; `ci.yml` and `gate-sweep.yml` ok; `ev/tests_yml_yaml.txt`)
- `RESULT layout_guard=0` (`0 refusal(s)` against `origin/main` `0a62438dcd9d`; `ev/layout_guard.txt`)
- `RESULT policy_lint_budgets=0` (0 budget raises; `corpus: ~71329 tokens, cap 71488 +band 500 = 71988`; `ev/policy_lint_budgets.txt`)
- `RESULT rules_sync=0` (`RULES-SYNC ok`; `ev/rules_sync.txt`)
- `RESULT sweep_selftest=0` (`169 checks, 0 failed`; `ev/sweep_selftest.txt`)
- `RESULT sweep_mutants=3/3` killed (`slow_runner=False`, `no_attempt_cap`, `ignore_unrelated_failure`; `ev/sweep_mutants.txt`)
- `RESULT merge_train_selftest=0` (`1002 checks, 0 failed`; `ev/merge_train_selftest_tail.txt`)
- `RESULT batch_build_selftest=0` (`158 checks, 0 failed`, including `MUTATION TABLE INCONCLUSIVE` refusal and `NOTE roster unread`; `ev/batch_build_selftest_tail.txt`)
- `RESULT roster_sync_selftest=0` (`107 checks, 0 failed`, including `pr-<N>` item resolution; `ev/roster_sync_selftest.txt`)
- `RESULT plan_page_selftest=0` (`174 checks, 0 failed`; `ev/plan_page_selftest_tail.txt`; CODEOWNERS paths aligned in `ev/routing_comparison_r2.txt`; no CSS/SVG/JS/template layout changes in `3af4ce039c`, so Round 1 visual check carries)
- `RESULT selftest_wiring=0` (`184 self-testing, 184 wired, 0 unwired; 5 control(s) that need a run line, 0 without one; 0 index gap(s)`; `ev/selftest_wiring.txt`)
- `RESULT structure=0` (`STRUCTURE RATCHET PASSED`; `ev/structure_tail.txt`)
- `RESULT codeowners_gap=0` (`uncovered_files=0`, `stale_residue_entries=0`; `ev/codeowners_gap_tail.txt`)

## Notes

- Note: host-probe-double-run: `.github/workflows/tests.yml:1041` invokes `python3 tests/host_probe.py` a second time on attempt-1 full PR runs after line 989 already ran it, adding one extra probe duration (~20-40s). Carry: O1
- Note: sweep-unrelated-conclusions: `tools/ci/sweep.py:665` checks `j.get("conclusion") == "failure"` rather than allowlisting non-failure conclusions, so an unrelated job concluding `startup_failure` or `action_required` would not block the `SLOW_RUNNER` retry. Carry: O1
- Note: ciproxy-empty-selftest-header: `tools/audit/seat/merge_train.py:1114` (`exact_cp_selftest_pass`) accepts `selftest_status == ""` (absent `Selftest-Status:` header), matching `merge_train.py.md:305`; confirm legacy receipts omitting that header are intended to waive cancelled `instrument-self-tests`. Carry: O1
- Note: plan-page-budgets-conservative: `tools/audit/seat/plan_page.py:260` still routes any `*_budgets.json` file to Track S (including lowers) because `plan_page.py` inspects filenames rather than diffs, while CODEOWNERS and unowned `.github/` paths now match `batch_build.py` (`ev/routing_comparison_r2.txt`). Carry: dismissed: filename-only heuristic fails safe toward serial
- Note: study-f4-snapshot: `dev/audit/rounds/round12/merge-methods-study.md` F4 retains the earlier snapshot `open_groups=73, stale_merged=21` (enumerator at `b1664ef07e3f` / `origin/main` yields `open_groups=72, stale_merged=4`). Carry: dismissed: snapshot captured prior to roster sync
- Note: orchestrator-docs-decisions: `dev/governance/roles/orchestrator.md:59` restored the verbatim `origin/main` line citing `docs/decisions/0010-merge-commits-on-main.md` (passes `layout.py --guard` vs `origin/main`, though the file lives at `dev/governance/decisions/0010-merge-commits-on-main.md`). Carry: O1
