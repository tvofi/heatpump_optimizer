Fix review: blocked b3f00d856d76548f0a6dd31e9e88a9f12c26e7ce ciproxy-waiver: layout guard red on orchestrator.md, fail-open edges in P-R12-CIPROXY-SELFTEST-CANCELLED, and SLOW_RUNNER has no retry consumer
bus-nonce: 9a4c951e85cecc8f0c87cf9fea11a731
Round: 1

Reviewed commit `b3f00d856d76548f0a6dd31e9e88a9f12c26e7ce` (parent `b1664ef07e3fa44f15db86339a46a1a063e71bfd`) on `refs/heads/handoff/r12-owner-merge-methods` from a detached worktree (`refs/heads/handoff-body/r12-owner-merge-methods` absent on origin).
`git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`: empty (current with `origin/main` `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`).
`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/`, and `*_budgets.json`: untouched.
`git merge-tree --write-tree origin/main b3f00d856d76548f0a6dd31e9e88a9f12c26e7ce`: exit 0 (`befd4ffa8db0d0515019cd95675df0a8e0e66c48`, clean merge).

## Blockers

1. **Retired path reference breaks required `tests / fast (3.14)` (`tests/layout.py --guard`)**:
   - `python3 -I tests/layout.py --guard --base b1664ef07e3fa44f15db86339a46a1a063e71bfd` exits 1 (`ev/layout_guard.txt`):
     `new-reference: dev/governance/roles/orchestrator.md cites retired path docs/decisions/`
   - `python3 tools/pr/ci_predict.py --base b1664ef07e3fa44f15db86339a46a1a063e71bfd --only layout` exits 1 predicting red on `tests / fast (3.14)` (`ev/ci_predict_arms.txt`).
   - Re-point to `dev/governance/decisions/0010-merge-commits-on-main.md` (which exists on disk; `docs/decisions/0010-merge-commits-on-main.md` does not).

2. **Fail-open edges in `tools/audit/seat/merge_train.py` `P-R12-CIPROXY-SELFTEST-CANCELLED` (lines 1100-1153, reproduced in `ev/ciproxy_waiver_probe.txt`)**:
   - **(2a) `Selftest-Status: FAIL` receipt still waives cancelled `instrument-self-tests`**: `head_ready.parse_ci_receipt` (lines 148-150) returns `state="pass"` when `Gate-Status: PASS`, `Status: FAIL`, and `Selftest-Status: FAIL`. `_result_dict` drops `selftest_status`, and `merge_train.py:1112` checks only `cp.get("state") == "pass"`, allowing a receipt whose own self-tests failed to waive GitHub's cancelled `governance / instrument-self-tests`.
   - **(2b) Non-`failure` red conclusions bypass `no_non_gate_failure`**: `merge_train.py:1103` checks `c.get("conclusion") != "failure" or n == GATE`. Both `action_required` and `startup_failure` are classified `red` by `run_state` (line 442) yet satisfy `no_non_gate_failure`. Case `A6-action_required` (`other-check=action_required`, `tests / fast=success`, `SELFTESTS=cancelled`, `GATE=failure`) waives both `SELFTESTS` and `GATE` to `merge=ready`. Case `A1-startup_failure` (`tests / fast=startup_failure`) still waives `SELFTESTS` and pops `GATE` to `pending` (only `tests / fast` remains `introduced`). Allowlist non-gate conclusions (`{"success", "skipped", "neutral", "cancelled", "timed_out"}`) instead of rejecting only `"failure"`.
   - **(2c) Cancelled `pr-contract / pr-contract` (and `budget-raise-gate` / `arch-score`) waived to `merge=ready` on `ciproxy_lane=True`**: Cases `A2-pr-contract-cancelled` and `A3-budget-raise-cancelled` waive cancelled non-ciproxy governance checks into `pending`, which `head_ready.decide` skips under `cp_eff == "pass"` + `ciproxy_lane=True`, yielding `merge=ready` without those checks running (note `approval_owed` independently covers `budget-raise-gate`, not `pr-contract`).
   - **(2d) Cancelled `SELFTESTS` dropped instead of queued as `pending`**: `merge_train.py:1115` assigns `intro = []` instead of `intro = None`, so `SELFTESTS` is never added to `pending_t`/`unit_pending_t` (lines 1151-1152). Case `A4-selftest-dropped-gate-green` (`GATE=success`, `tests / fast=success`, `SELFTESTS=cancelled`, `ciproxy_lane=False`) returns `merge=ready` with `pending=()`, and `A9` omits `SELFTESTS` from `waits_mrg=('gate', 'tests / fast')`, contradicting `merge_train.py.md:235`.
   - **(2e) Carried ciproxy PASS receipt waives cancelled `SELFTESTS`**: `merge_train.py:1101` and `merge_train.py.md:233` specify exact non-DIRTY head verification, yet line 1112 omits `cp.get("carried_from") is None` / `cp.get("head") == live`. Case `A5-carried-ciproxy-waives` waives cancelled `SELFTESTS` at `live` using an ancestor receipt (`carried_from='b'*40`).
   - Null controls verified: `NULL-real-failure`, `NULL-nonreq-failure`, and `A7-selftest-timed_out` all fail closed with `Stop("selftests: ...")`.

3. **`.github/workflows/tests.yml` `SLOW_RUNNER` guard has no retry consumer (lines 1054-1068)**:
   - `tests.yml:1064-1068` exits 1 when `github.run_attempt == 1`, `FULL_RUN == 1`, and `HOST_PROBE_DT > 35`, logging `failing fast for single retry` / `re-queue once`, and `dev/audit/rounds/round12/merge-methods-study.md:262` states *"a single automated retry (`max_attempts = 1`) re-queues the job at minute 3"*.
   - `rg -n "SLOW_RUNNER" .github/ tools/` finds zero consumers in any workflow or `tools/ci/sweep.py` (`sweep.py` re-runs only `gate` jobs or deferred runs). At attempt 1 on a contended runner, `coverage` exits 1 with no `coverage.json`, reddening `coverage-ratchet`, `pr-contract`, and `gate` without any automatic retry.

## Verification results

- `RESULT policy_lint_budgets=0` (0 budget raises; `ev/policy_lint_budgets.txt`)
- `RESULT rules_sync=0` (`RULES-SYNC ok`; `ev/rules_sync.txt`)
- `RESULT brief_lint=0` (50 files checked; internal fixture assertions ok)
- `RESULT batch_build_selftest=0` (`156 checks, 0 failed`; `ev/batch_build_selftest_tail.txt`)
- `RESULT batch_build_mutants=5/5` killed in-memory (`is_track_b_file`, `serial_reason`, `member_closing_issues`, `closing_issues`, `prod_metrics`; `ev/batch_build_mutants.txt`)
- `RESULT roster_sync_selftest=0` (`106 checks, 0 failed` clean re-run after concurrent mutant runner restored; `ev/roster_sync_selftest.txt`)
- `RESULT r10_roster_sync_mutants=0` (`plants: 29, bad: none`, 101 failing assertions across 29 killed mutants; `ev/r10_roster_sync_mutants_summary.txt`)
- `RESULT postmerge_selftest=0` (`97 checks, 0 failed`, including `mutant batch_issues_skipped` killed; `ev/postmerge_selftest_tail.txt`)
- `RESULT merge_train_selftest=0` (`998 checks, 0 failed`, though bypassed by blocker 2 cases; `ev/merge_train_selftest_tail.txt`)
- `RESULT plan_page_selftest=0` (`174 checks, 0 failed`; `ev/plan_page_selftest_tail.txt`)
- `RESULT plan_public_selftest=0` (`all checks passed`; `ev/plan_public_selftest_tail.txt`)
- `RESULT state_docs_selftest=0` (`all checks passed`; `ev/state_docs_selftest_tail.txt`)
- `RESULT selftest_wiring=0` (`184 self-testing, 184 wired, 0 unwired; 5 control(s) that need a run line, 0 without one; 0 index gap(s)`; `ev/selftest_wiring.txt`)
- `RESULT structure=0` (`STRUCTURE RATCHET PASSED`; `ev/structure.txt`)
- `RESULT codeowners_gap=0` (`uncovered_files=0`, `stale_residue_entries=0`; `ev/codeowners_gap.txt`)
- `RESULT layout_guard=1` (blocker 1; `ev/layout_guard.txt`)
- `RESULT ci_predict_arms`: `orphans=0`, `layout=1` (blocker 1), `privacy=0`, `wiring=0`, `left-inert=0`, `inert-siblings=0`, `no-recording=0`, `under-scoped=0` (`ev/ci_predict_arms.txt`); `agreement` and `selftest-scope` were cancelled after running long without terminating, `tests/entities.py` hit command timeout after 600s, and full `policy_lint.mjs` failed to resolve `audit-round2-evidence` under `--no-tags` fetch.
- `RESULT plan_page_visual=ok` (Chromium headless screenshots in `ev/plan_page_{light,dark}_{desktop,mobile}.png` and `ev/plan_page_mini_{light,dark}.png`; `svg_geometry_issues=[]`, `plan_public.refusal=None`, `node --check` rc 0; wave chips, batch stripes, merge-target brackets, batch pills, track filter toolbar, and dark/light CSS variables render without overlap or contrast defects).
- `RESULT study_f1=exact` (`8178ae9f363a..b1664ef07e3f` re-derives `[96, 15, 8, 16, 5, 15, 7, 0] 162`).

## Notes

- Note: routing-drift: `plan_page.py:1243-1247` hardcodes `_TRACK_S_POLICY_FILES = {"CLAUDE.md"}` and `_TRACK_S_POLICY_PREFIXES = ("dev/governance/rules/", "dev/governance/roles/")` instead of reading `.github/CODEOWNERS`, so `tools/ci/prelude.py`, `AGENTS.md`, `dev/governance/dimensions/*`, `dev/governance/decisions/*`, and `tools/release/stamp.py` show as Track A in `plan_page.py` while `batch_build.py` excludes them as Track S `SERIAL`; meanwhile `.github/ISSUE_TEMPLATE/*` (unowned) and lowered `*_budgets.json` show as Track S in `plan_page.py` while `batch_build.py` keeps them in Track B (`ev/routing_comparison.txt`). Carry: O1
- Note: loc-wording: `batch_build.py:518` sums `added + deleted` (gross changed LOC), while `orchestrator.md`, `merge-methods-study.md:215`, and `plan_page.py:1789` state `net production LOC`. Carry: O1
- Note: roster-silent-none: `batch_build.py:1118-1121` swallows `(Unavailable, RosterNotFound)` into `roster = None` during `check --plan` without warning, silently skipping roster `issues`/`fixes` union checks. Carry: O1
- Note: mutation-inconclusive: `batch_build.py:912` runs `tests/mutation_table.py --scope changed --base <base> --max 0`, which exits 0 on `MUTATION TABLE INCONCLUSIVE` (`tests/mutation_table.py:3940`); inspect stdout or reject inconclusive output so a red baseline never prints `MUTATION ok: 0 unpinned changed sites`. Carry: O1
- Note: host-probe-timing: `tests.yml:984-995` computes `HOST_PROBE_DT` with integer `date +%s` across three separate workflow steps (adds step-transition overhead and truncation versus `host_probe.py`'s own `perf_counter()` output). Carry: O1
- Note: roster-sync-pr-item: `roster_sync.py:305` checks `item.lstrip("#").isdigit()`, missing `pr-<N>` names if passed in `## What it holds`. Carry: O1
- Note: study-f4-snapshot: `dev/audit/rounds/round12/merge-methods-study.md` F4 cites `open_groups=73, stale_merged=21`; running the F4 enumerator at `b1664ef07e3f` and `origin/main` yields `open_groups=72, stale_merged=4`. Carry: dismissed: snapshot captured prior to roster sync
- Note: orchestrator-batch-note: `dev/governance/roles/orchestrator.md` merge-routing rewrite dropped the explicit `merge_train.py batch` proved-batch tree-equality sentence while keeping `standing-merge.md` on `train.sh`. Carry: O1
