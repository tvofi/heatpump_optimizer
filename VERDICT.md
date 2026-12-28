Fix review: merge dc8717010efbbfad6a0be0c4d481426d290452f4
bus-nonce: a0d11aff7a255c819cade5dbcb58573d
Round: 4

Delta review of `7b54c19573e5ed71701ea52e1d919b754fb1765b..91b422493a83e98a7c5002629efe65fff1a6ef1a` (`origin/handoff/r12-owner-merge-methods-r4`) against Round 3 verdict `origin/probe/rev-pr-mm-r3-5e3a9f1c` (`c17edaa35f933c16d42834806ef68b526518de6d`).
`91b422493a` merges parent 2 `62b51e3f1ce65566eca33b3759f5a4ebd76b1aaf` (`#4955 r6`, including `#4961 r6` `1ff327eb162e` and `origin/main` `5316ce35843dce194572cc44c6ccf5796ab4b40a`) into Round 3 `7b54c19573e5ed71701ea52e1d919b754fb1765b`.
Common merge base `MB(7b54c19573, 62b51e3f1c)`: `0e416f880c488d0d67600b2907b38a4f490a7830`.
Overlapping paths between `0e416f880c..7b54c19573` and `0e416f880c..62b51e3f1c`: `dev/governance/roles/orchestrator.md` and `dev/governance/roles/standing-dispatch.md` (17/17 files in `62b51e3f1c..91b422493a` match `0e416f880c..7b54c19573`).
`git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/`: empty (current with `origin/main` `5316ce35843d`).
`git diff --stat origin/main...91b422493a -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md tests/golden/ '*_budgets.json'`: empty (untouched).

## Prior Round 3 blocker status

1. **Merge conflict with `origin/main` in `dev/governance/roles/standing-dispatch.md` (`merge-conflict`)**: **RESOLVED.**
   - `git merge-tree --write-tree --messages origin/main 91b422493a83e98a7c5002629efe65fff1a6ef1a` exits `0` (tree `4eea3572b0619831647b860a2586baeb1f4e375a`); `5316ce35843dce194572cc44c6ccf5796ab4b40a` is an ancestor of `HEAD`.
   - `git show --remerge-diff 91b422493a` shows a single conflict resolution in `dev/governance/roles/standing-dispatch.md` (`ev/standing_dispatch_remerge.txt`).
   - Union verification: retains PR-MM's `(PR, head, role, or relay)` input clause and `Join review (Track B)` paragraph alongside `#4963`'s `**Routing:** 3 queues checked via queue_pre_flight.py (mechanical: low, fixes: mid, design/review: top).` line (`tools/audit/seat/queue_pre_flight.py` exists in tree), plus all `Dispatch`, `Relay`, `Read the ref, not the record`, `You never`, and `Restart` rules.
   - Budget verification (`policy_lint.mjs --budgets`): `standing-dispatch.md` is `35/39` lines, `~488/509` tokens (headroom: 4 lines, 21 tokens).
   - `dev/governance/roles/orchestrator.md` auto-merged cleanly; diff `7b54c19573..HEAD` matches `0e416f880c..62b51e3f1c` verbatim (both hunks preserved: `## 2b. You execute the approved plan` and `ACCEPTs are triaged and built before the round closes`); budget `262/295` lines, `~4216/4251` tokens.
   - Previously resolved Round 2 items (`workflow-yaml`, `host-probe-double-run`, `sweep-unrelated-conclusions`) remain intact: 20/20 `.github/workflows/*.yml` parse cleanly, `SLOW_RUNNER_STEP` matches `.github/workflows/tests.yml` verbatim, and `sweep.py --self-test` passes `170 checks, 0 failed`.
   - Step 18 (`fix-review.md` on `origin/main` `5316ce35843d`): delta introduces no special case, ablation gap, or setup regression.

## Verification results

- `RESULT merge_tree=0` (tree `4eea3572b0619831647b860a2586baeb1f4e375a` vs `origin/main` `5316ce35843dce194572cc44c6ccf5796ab4b40a`; `ev/merge_tree.txt`)
- `RESULT policy_lint_budgets=0` (`standing-dispatch.md` `35/39` lines, `~488/509` tokens; `orchestrator.md` `262/295` lines, `~4216/4251` tokens; `corpus: ~70469 tokens, cap 71488 +band 500 = 71988`; `always-loaded: ~3595 tokens, cap 3349 +band 500 = 3849`; `role fixer ~6247 / 5852+500`; `role record ~7128 / 7405+500`; `role policy ~9858 / 9958+500`; `ev/policy_lint_budgets.txt`)
- `RESULT policy_lint=0` (`TOTAL: 0 error(s) across 58 policy file(s)`; `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`)
- `RESULT brief_lint=0` (`TOTAL: 0 error(s) across 42 file(s)`; fixture checks ok)
- `RESULT rules_sync=0` (`RULES-SYNC ok: every generated rule is the generated form of its source`)
- `RESULT ref_privacy=0` (`38 file(s) with a push site, 14 guarded, 4416 line(s) added since 5316ce35843d judged, 0 refused`)
- `RESULT tmp_paths=0` (`0 refused, 0 stale allow entries at HEAD, ledger lines added since 5316ce35843d`)
- `RESULT selftest_wiring=0` (`185 self-testing, 185 wired, 0 unwired; 5 control(s) that need a run line, 0 without one; 0 index gap(s)`)
- `RESULT layout_guard=0` (`0 refusal(s)` against `5316ce35843d` and `7b54c19573e5`)
- `RESULT workflows_yaml=0` (20/20 `.github/workflows/*.yml` valid via `yaml.safe_load`; `SLOW_RUNNER_STEP` match `True`)
- `RESULT sweep_selftest=0` (`170 checks, 0 failed`)
- `RESULT batch_build_selftest=0` (`158 checks, 0 failed`)
- `RESULT diff_check=0` (clean whitespace on merged role files)

## Notes

- Note: stacked-on-unmerged-prs: `91b422493a` merges `#4955 r6` (`62b51e3f1c`) and `#4961 r6` (`1ff327eb16`) ahead of `origin/main` (`5316ce35843d`); merge `#4955`/`#4961` first or re-cut on `origin/main` after they land. Carry: dismissed: non-blocking round-13 cutover note recorded in dev/audit/rounds/round12/merge-methods-study.md
- Note: round-four-recut: Round 4 review; per `fix-review.md`, a re-cut is owed from the fourth round. Carry: dismissed: non-blocking round-13 cutover note recorded in dev/audit/rounds/round12/merge-methods-study.md
- Note: standing-dispatch-relay-wording: `dev/governance/roles/standing-dispatch.md:20-21` retains Round 3's tightening `(beat job owns it once a cycle agrees)`, omitting `0e416f880c`/`62b51e3f1c`'s `log` and `; never inline.`. Carry: dismissed: non-blocking round-13 cutover note recorded in dev/audit/rounds/round12/merge-methods-study.md
- Note: corpus-budget-headroom: `policy_lint.mjs --budgets` reports `corpus: ~70469 tokens` vs cap `71488` (1019 below cap, exceeding the 500 working band); `ratchet-budgets.md` calls for re-recording the aggregate down when >500 below cap (driven by merged `#4955`/`#4961`/`#4963` tightenings, not `PR-MM`). Carry: dismissed: non-blocking round-13 cutover note recorded in dev/audit/rounds/round12/merge-methods-study.md
- Note: live-checks-unread: Live GitHub check runs were not re-read in this cloud review seat (no `gh` calls permitted); re-read live checks before merge (`bus.sh confirm` / `fix-review.md` C8). Carry: dismissed: non-blocking round-13 cutover note recorded in dev/audit/rounds/round12/merge-methods-study.md
- Note: host-probe-skipped-pr-attempt1: Unchanged from Round 3 (`tests/ci_ratchet.py:644` and `tools/audit/seat/probe_bridge.py:95` see `None` on attempt-1 PR/dispatch runs when `Probe the runner's speed (python 3.13)` is skipped; `ci-ratchet` runs on `push` to `main`). Carry: dismissed: non-blocking round-13 cutover note recorded in dev/audit/rounds/round12/merge-methods-study.md
- Note: slow-runner-host-probe-error: Unchanged from Round 3 (non-zero `host_probe.py` exit in `SLOW_RUNNER` triggers one retry bounded by `run_attempt == 1`). Carry: dismissed: non-blocking round-13 cutover note recorded in dev/audit/rounds/round12/merge-methods-study.md
- Note: ciproxy-empty-selftest-header: Unchanged from Round 3 (`tools/audit/seat/merge_train.py:1114` accepts `selftest_status == ""` matching `merge_train.py.md:305`). Carry: dismissed: non-blocking round-13 cutover note recorded in dev/audit/rounds/round12/merge-methods-study.md
- Note: orchestrator-docs-decisions: Unchanged from Round 3 (`dev/governance/roles/orchestrator.md:59` cites `docs/decisions/0010-merge-commits-on-main.md` instead of `dev/governance/decisions/0010-merge-commits-on-main.md`). Carry: dismissed: non-blocking round-13 cutover note recorded in dev/audit/rounds/round12/merge-methods-study.md
- Note: plan-page-budgets-conservative: Unchanged from Round 3 (`plan_page.py:260` filename-only routing fails safe toward serial). Carry: dismissed: filename-only heuristic fails safe toward serial
- Note: study-f4-snapshot: Unchanged from Round 3 (`dev/audit/rounds/round12/merge-methods-study.md` F4 snapshot predates roster sync). Carry: dismissed: snapshot captured prior to roster sync
