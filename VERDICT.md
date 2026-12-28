Fix review: blocked 7b54c19573e5ed71701ea52e1d919b754fb1765b merge-conflict: dev/governance/roles/standing-dispatch.md conflicts with origin/main (b94d5b453d8fe8f802266602f403484c6741490f)
bus-nonce: 5e3a9f1c
Round: 3

Delta review of `3af4ce039cec4ba3e73fd24241c5c8b206b35889..7b54c19573e5ed71701ea52e1d919b754fb1765b` (`refs/heads/handoff/r12-owner-merge-methods-r3`) against Round 2 verdict `origin/probe/rev-pr-mm-r2-9aec0826` (`3090572ebb69953d44c06b569dd60f36080f99f1`).
Merge commit `7c027d0a548cc2f34b0c5355081e8b83a5b87e4e` is a clean merge of prior `origin/main` `0e416f880c488d0d67600b2907b38a4f490a7830` (`git show --remerge-diff --stat 7c027d0a54` empty).
Branch delta commit `7b54c19573e5ed71701ea52e1d919b754fb1765b` touches 3 files: `.github/workflows/tests.yml`, `tools/ci/sweep.py`, and `tools/ci/sweep_selftest.py`.
`git diff --stat origin/main...7b54c19573e5ed71701ea52e1d919b754fb1765b -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md tests/golden/ '*_budgets.json'`: empty (untouched).
`git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`: non-empty (`origin/main` advanced from `0e416f880c` to `b94d5b453d8fe8f802266602f403484c6741490f`, modifying `designer.md`, `fix-review.md`, `orchestrator.md`, `proposal-triage.md`, and `standing-dispatch.md`).

## Prior Round 2 blocker status

1. **Invalid YAML in `.github/workflows/tests.yml:1018` (`workflow-yaml`)**: **RESOLVED.** Line 1018 quotes `- name: "SLOW_RUNNER: fail fast for single retry"`. All 20 workflow files under `.github/workflows/*.yml` parse cleanly with `yaml.safe_load`, and the parsed step name matches `tools/ci/sweep.py:125` `SLOW_RUNNER_STEP` verbatim (`ev/workflows_yaml.txt`).
2. **Round 2 `host-probe-double-run` note**: **RESOLVED.** `.github/workflows/tests.yml:986` skips `Probe the runner's speed (python 3.13)` when `github.run_attempt == 1 && github.event_name != 'push' && github.event_name != 'merge_group'`, and `SLOW_RUNNER` line 1025 runs `python3 tests/host_probe.py` once and reuses `$probe_out`. The `tests/entities.py:45309` regex still matches `['3.13']` on `coverage`.
3. **Round 2 `sweep-unrelated-conclusions` note**: **RESOLVED.** `tools/ci/sweep.py:129` defines `SLOW_RUNNER_CLEAN_CONCL = frozenset({None, "success", "skipped", "neutral", "cancelled"})` and line 185 blocks retry when any job outside `SLOW_RUNNER_DOWNSTREAM` has a conclusion not in that set. `tools/ci/sweep_selftest.py` tests `startup_failure`, `action_required`, and `timed_out`; 4/4 in-memory mutants (`drop_clean_allowlist_back_to_failure_only`, `allow_startup_failure`, `allow_timed_out`, `allow_action_required`) are killed (`ev/sweep_mutants_r3.txt`).

## Blocker (Round 3)

1. **Merge conflict with `origin/main` (`b94d5b453d8fe8f802266602f403484c6741490f`) in `dev/governance/roles/standing-dispatch.md` (`ev/merge_tree.txt`)**:
   - `git merge-tree --write-tree --messages origin/main 7b54c19573e5ed71701ea52e1d919b754fb1765b` exits `1`:
     - `Auto-merging dev/governance/roles/orchestrator.md`
     - `Auto-merging dev/governance/roles/standing-dispatch.md`
     - `CONFLICT (content): Merge conflict in dev/governance/roles/standing-dispatch.md`
   - Cause: PR #4963 (`b94d5b453d8fe8f802266602f403484c6741490f`) edited lines 3-7 of `dev/governance/roles/standing-dispatch.md` (adding `**Routing:** 3 queues checked via queue_pre_flight.py ...`), conflicting with this branch's wording edit on lines 3-4 (`ev/standing_dispatch_main_diff.txt`, `ev/standing_dispatch_head_diff.txt`).
   - Current `standing-dispatch.md` budget on `7b54c19573`: 35/39 lines, ~503/509 tokens (`ev/policy_lint_budgets.txt`); merging both edits requires keeping the file within its cap.
   - Per `fix-review.md` step 13, a content conflict off the two claim files blocks merge.

## Verification results

- `RESULT workflows_yaml=0` (20/20 `.github/workflows/*.yml` valid via `yaml.safe_load`; `SLOW_RUNNER_STEP` exact match `True`; `ev/workflows_yaml.txt`)
- `RESULT sweep_selftest=0` (`170 checks, 0 failed`; `ev/sweep_selftest.txt`)
- `RESULT sweep_mutants_r3=4/4` killed (`drop_clean_allowlist_back_to_failure_only`, `allow_startup_failure`, `allow_timed_out`, `allow_action_required`; `ev/sweep_mutants_r3.txt`)
- `RESULT merge_train_selftest=0` (`1002 checks, 0 failed`; `ev/merge_train_selftest_tail.txt`)
- `RESULT layout_guard=0` (`0 refusal(s) against 0e416f880c48`; `ev/layout_guard.txt`)
- `RESULT selftest_wiring=0` (`185 self-testing, 185 wired, 0 unwired; 5 control(s) that need a run line, 0 without one; 0 index gap(s)`; `ev/selftest_wiring.txt`)
- `RESULT policy_lint_budgets=0` (`corpus: ~71436 tokens, cap 71488 +band 500 = 71988`; `standing-dispatch.md` 35/39 lines, ~503/509 tokens; `ev/policy_lint_budgets.txt`)
- `RESULT rules_sync=0` (`RULES-SYNC ok`; `ev/rules_sync.txt`)
- `RESULT ref_privacy=0` (`38 file(s) with a push site, 14 guarded, 1774 line(s) added since 0e416f880c48 judged, 0 refused`; `ev/ref_privacy_check.txt`)
- `RESULT merge_tree=1` (`CONFLICT (content): Merge conflict in dev/governance/roles/standing-dispatch.md` vs `origin/main` `b94d5b453d8fe8f802266602f403484c6741490f`; `ev/merge_tree.txt`)

## Notes

- Note: host-probe-skipped-pr-attempt1: On attempt-1 PR/dispatch runs, skipping `Probe the runner's speed (python 3.13)` leaves no `PROBE_STEP` success step for `tests/ci_ratchet.py:644` (`reference_work`) or `tools/audit/seat/probe_bridge.py:95` (`probe_s`), so those readers see `None` on attempt-1 PR/dispatch runs (`ci-ratchet` runs on `push` to `main`, which still runs the named step). Carry: O1
- Note: slow-runner-host-probe-error: If `python3 tests/host_probe.py` exits non-zero (e.g., checksum failure) in `.github/workflows/tests.yml:1025`, `SLOW_RUNNER` fails on `bash -e` and `sweep.py` treats it as a slow-runner failure and retries once (bounded by `run_attempt == 1`). Carry: O1
- Note: ciproxy-empty-selftest-header: Unchanged from Round 2; `tools/audit/seat/merge_train.py:1114` (`exact_cp_selftest_pass`) accepts `selftest_status == ""` matching `merge_train.py.md:305`. Carry: O1
- Note: orchestrator-docs-decisions: Unchanged from Round 2; `dev/governance/roles/orchestrator.md:59` cites `docs/decisions/0010-merge-commits-on-main.md` (actual file: `dev/governance/decisions/0010-merge-commits-on-main.md`). Carry: O1
- Note: roles-diff-on-main: `origin/main` (`b94d5b453d8fe8f802266602f403484c6741490f`) updated `dev/governance/roles/{designer,fix-review,orchestrator,proposal-triage,standing-dispatch}.md` since `0e416f880c`; merging `origin/main` brings the branch current with those role updates. Carry: O1
- Note: plan-page-budgets-conservative: Unchanged from Round 2 (`plan_page.py:260` filename-only routing fails safe toward serial). Carry: dismissed: filename-only heuristic fails safe toward serial
- Note: study-f4-snapshot: Unchanged from Round 2 (`dev/audit/rounds/round12/merge-methods-study.md` F4 snapshot predates roster sync). Carry: dismissed: snapshot captured prior to roster sync
