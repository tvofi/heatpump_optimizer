Fix review: merge eb678d7f5beab20fe2bc92c38a519d3ffbb28e7f

bus-nonce: 7bd6f053a59e741e29a3b20d20d26e3d
pending-ci: gate

## Summary

Round 3 (delta review, tvofi 2026-11-09). The scope is `git diff 46cbc12b eb678d7f` (ev/delta.diff): one commit, eb678d7f5b, touching only `tools/audit/seat/merge_train.py`'s `_state_self_test` (+30/-1). The previous verdict (head 7dfb514ec0) blocked `tests-gap` on four Train.readiness mutants that the self-test did not kill. All four are now killed.

## Evidence

- RESULT mutants: I applied each of the four mutants named by the previous review in a detached worktree at eb678d7f and ran `python3 -I tools/audit/seat/merge_train.py --self-test` on each (ev/mutants-merge_train.txt, ev/mut-*.log). Each one now prints `862 checks, 1 failed`, and the failing check is the new one written for it:
  - `selftests-intro-dropped` (:2479 `required_reds[SELFTESTS] = hr.INTRODUCED` -> `pass`) is killed by the check that a SELFTESTS step the head made red is a required red, classed introduced.
  - `intro-pending-dropped` (:2494 `((SELFTESTS,) if intro is None else ())` -> `()`) is killed by the check that a running SELFTESTS job reads WAIT rc 3.
  - `approval-word-dropped` (:751 `if ans.cause == "approval"` -> `if False`) is killed by the check that #3045's shape at `--stage` reads APPROVAL-OWED rc 4.
  - `main-incomplete` (:2473 the completed-runs filter -> `if True`) is killed by the check that main's in-flight re-run does not hide a red, so the red reads inherited.
- RESULT baseline: the unmutated head prints `merge_train self-test: 862 checks, 0 failed` (ev/mt-selftest.log). The worktree was restored after the runs.
- RESULT null controls: the SELFTESTS checks carry their own null case (the job green reads GREEN rc 0, `stage: verdict ready`). The `main_late` fixture puts a failure at started=1 and an in_progress run at started=2. Only the completed-runs filter turns that into `fast=inherited`, so the check reads the filter itself, not the fixture.
- RESULT delta code: the test-fake additions are a `steps` hook on `/actions/jobs/` in `stage_cli`, and a `gh pr view headRefOid,mergeStateStatus` responder in `owed_cli`, which comes before the generic body responder. No production line changed, so nothing widens the scope.
- RESULT prior findings: (1) the four surviving mutants are resolved, as shown above. (2) The paperwork note on the stale PR title is resolved: the title now reads `R11-INSTR-head-readiness: head-readiness module (part A)`.
- RESULT merge: `git merge-tree --write-tree origin/main eb678d7f` exits rc 0. Its output says `LEDGER-MERGE: resolved tests/closures.json` (the driver resolved that file) and reports no conflict. origin/main is 69c36b4448 (ev/merge-tree.txt).
- RESULT head: the live PR head is eb678d7f5beab20fe2bc92c38a519d3ffbb28e7f, re-read before writing this verdict (ev/HEAD.txt).
- RESULT roles: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract read is current.
- RESULT CI: `merge_train.py classify eb678d7f... --pr 4027` read WAIT rc 3 (`pending: gate red: none`) on every reading from 14:05 to 14:35 UTC (ev/classify.log). The review is complete, so I am returning the verdict with `pending-ci: gate`. The relay's re-check settles a later red. The digest's `tests / nightly-status` failure is not in the owed-reds set (ev/owed-reds.txt), so it owes no answer.
