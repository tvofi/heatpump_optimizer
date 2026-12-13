Question: the hotfix's premise does not hold at origin/main 884ac91c80 — neither defect reproduces on main, and both reproduce only on PR #4261's head 0e1a0f0e09. Should this seat (a) stand down, with the two repairs below carried to #4261's fixer, or (b) build a precondition check in ci_predict's agreement self-test, so a checkout whose own tree fails the agreement lane prints one line naming that, instead of five scenario FAILs?

Seat: fixer-r11-hotfix-ci-predict-agreement-selftest. Measured 2026-12-13 UTC. No production or workflow file changed; this ref holds only this file.

## Measurements (each in its own detached worktree, OPENBLAS pinned per cloud-setup.sh --check OK)

| tree | `python3 tools/pr/ci_predict.py --self-test` | `python3 -I tools/policy/agreement_py.py --restore` |
|---|---|---|
| origin/main 884ac91c80 | `ci_predict self-test: 0 failed` | `25 closure file(s), 25 covered ..., 0 missing` |
| 13150561 (the orchestrator's main) | `0 failed` | `25 ..., 0 missing` |
| d5151a8c3a (the brief's base) | `0 failed` | `25 ..., 0 missing` |
| PR #4261 head 0e1a0f0e09 | `5 failed` (the five named scenarios, rc 1) | `28 closure file(s), 25 covered ..., 3 missing` (UNRESTORED churn_guard.py, churn_guard_selftest.py, review_carry.py) |
| main + #4261's tools/audit/seat/merge_train.py alone, committed | `5 failed`, the same five | `28 ..., 3 missing` |
| that tree + the three pathspecs added to wave-script's restore list | still `5 failed` | `28 ..., 28 covered, 0 missing` |

`agreement_py.py --run` on main: `RESULT divergent=0 unregistered=0 dead=0 refused=0`.
After the restore fix, the self-test's per-case output names the next refusal:
`AGREEMENT UNREGISTERED "Merge pull request #(\\d+) from [^/\\s]+/(\\S+)" in tools/audit/seat/merge_train.py, tools/audit/seat/round_metrics.py`.

## Root cause

Neither the fixture nor the lane has drifted. The agreement scenarios in `ci_predict.py`'s plant self-test (the `cases` list after `register = {ag: ...}`) commit the checkout's own HEAD tree as their base (`base = commit-tree(write-tree, -p merge-base)`), then run the base's copy of the agreement lane over it. A checkout whose own tree fails the real lane therefore makes every case the wave-script key reaches read rc 1: the one red case misses its expected `unregistered=1` text, and the four keyed null controls (tip-registered, side-merge, lane comment, lane exit 1) read red. The two unkeyed nulls (`shared`, staged) stay ok. That is exactly the five reported. The only commit introducing it is #4261's merge_train.py change (`import churn_guard`, `import review_carry`, and a merge-subject grammar shared with round_metrics.py). The control row "main + that one file" puts it there alone. The orchestrator's "identical without #4261" reading does not reproduce: 13150561 reads 0 failed here.

## What #4261 owes (if (a)), in order

1. Add `'tools/audit/seat/churn_guard.py'`, `'tools/audit/seat/churn_guard_selftest.py'` and `'tools/audit/seat/review_carry.py'` to the wave-script job's "Restore the check source from the base commit" pathspec list in `.github/workflows/governance.yml`, beside `'tools/audit/seat/merge_train.py'`. Measured above: this clears the restore check to 0 missing.
2. Register the shared merge-subject grammar in `agreement.mjs`'s `SHARED_GRAMMARS`, or share one definition between merge_train.py and round_metrics.py, which avoids the registration. Note: the lane CI runs is the base's copy, so a registration only the head carries reads red until it is on main (R10-RCA-2671-WAVE-SCRIPT cause 3). Sharing the definition has no such step.

Defect 2's "only if it reproduces on main" condition is false, so this seat added nothing.

Carry: #4261
