Fix review: merge b976ba9c0fb382c413ac60ed221ac6db4fd7118c

bus-nonce: 2a6b54dd23414e15bea75820811cbeb6
pending-ci: gate

## Scope

This is round 9 on #3907. The previous round returned `merge` at `bdaa5d8c74` on `probe/rev-3907-8e215beb`. The packet's `## Review scope` line reads `full` only because `verdict/3907` carries the blocked verdict at `38a556747c` and not the probe verdict at `bdaa5d8c74`. This round reviews the delta `git diff bdaa5d8c74 b976ba9c0f` under fix-review.md step 12. `review_carry.py bdaa5d8c74 b976ba9c0f` prints `FRESH-REVIEW`, because `94ce63b984` is not the automatic merge of its parents (`ev/review_carry.txt`).

The delta has two commits:
- `94ce63b984` merges origin/main `19a1d2835f` into `bdaa5d8c74`. `git merge-tree --write-tree bdaa5d8c74 19a1d2835f`, run with the repository's drivers, conflicts in exactly two files (`ev/remerge_94ce.err`):
  - `tests/features_frozen_budgets.json`
  - `tests/features_plan.py`

  The ledger driver printed `resolved` for `tests/structure_budgets.json`, `tests/closures.json` and `tests/case_closures.json`. The committed tree differs from the driver merge only in those two conflicted files (`ev/remerge_vs_94ce.stat`).
- `b976ba9c0f` merges `94ce63b984` into `bdaa5d8c74`. Its tree `49d5a57ce1` equals `94ce63b984`'s.

The two hand resolutions:
- `tests/features_plan.py`: only the module docstring conflicted. The resolution keeps the PR's span list, now naming three spans, and keeps main's paragraph on the span 'R11 seam actuation writes' (#3897). No code line differs from the driver merge (`ev/features_plan_resolution.diff`).
- `tests/features_frozen_budgets.json`: `lines` is set to 106825. At the head, `wc -l tests/features.py` reads 106824. On main the figures are 106893 and 106894, and at `bdaa5d8c74` they are 105801 and 105802. All three use the same +1 convention, and the head's value is a down move from main's 106894 (`ev/freeze_lines.txt`). `features_freeze.py --check` at the head prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (`ev/features_freeze_check.txt`).

Main's side (`da4b59e381..19a1d2835f`, mainly #3897) touches two of this PR's eight production files: `coordinator.py` and `store.py`. Both merged without a conflict. I compared the functions each side changes, by AST span over the hunks (`ev/main_pr_overlap.txt`):
- `coordinator.py`: no shared function. The PR changes `_file_lead_predictions`, `_fold_measured_cop`, `_interval_space_power`, `_record_accuracy`, `_solve_record` and `_whatif_solve`. Main changes the actuation path (`_actuate_plan`, `_apply_action`, `_command_*` and others) and the imports.
- `store.py`: both sides touch only module-level dict entries. Main adds `night_before/*` keys to `DOMAINS["pump_duty"]`. The PR adds `draw/approach/*` keys to `_ACCURACY`. Neither reads the other's keys (`ev/store_main_delta.diff`, `ev/store_pr_delta.diff`).

So the production delta is the merge alone. It puts no reviewed code at a non-obvious risk, and the review does not widen past the delta.

## Prior findings

The verdict at `bdaa5d8c74` left one note, `stale-body` on `## Raise justification`. It is still stale paperwork: `budget_raise_gate.py` at this head prints `RESULT budget_raises=0` (`ev/budget_raise_gate.txt`).

## Mutation proof over the hand-resolved file

Each run is the whole `PYTHONPATH=tests/hastub python3 tests/features_plan.py`, in its own worktree at `b976ba9c0f`:
- null: `ALL 104 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (`ev/features_plan_null.log`). That is the PR's 98 checks plus the checks main's #3897 span added.
- m1: the prior round's mutant, which makes `optimizer._commit_runs` ship the first descent (`ev/mutant_m1.diff`). It prints `2 of 104 FEATURE CHECKS (PLAN SEAM) FAILED`, rc 1. The two failures are "a solve that prices a stop commits both descents and ships the lower" and "and the choice is live" (`ev/features_plan_m1.log`).
- RESULT mutants=1 killed=1 survived=0 null=passed

## Evidence

- `ev/HEAD.txt` names the reviewed head `b976ba9c0fb382c413ac60ed221ac6db4fd7118c`. The PR head, re-read before writing, is the same SHA, and the body's `## Head` names it.
- Merge with main: `git merge-tree --write-tree origin/main b976ba9c0f` exits 0 with an empty stderr. origin/main is `19a1d2835f`, which is the merge base (`ev/merge-tree.err`).
- Role contracts: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` have no three-dot diff from `19a1d2835f` (`ev/untouched.txt`).
- Budgets against main (`ev/budgets_vs_main.diff`). All three move down:
  - `class_excess_loc` 17101 -> 17096
  - `in_function_copies` 11 -> 10
  - features freeze `lines` 106894 -> 106825

  `tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (`ev/structure.txt`). `budget_raise_gate.py --base origin/main` prints `PASS: no budget raise; no owner review is owed`.
- Review packet (`ev/review-packet.md`): `CARRY-AUDIT: 0 finding item(s)`, no refusals, `FIGURES: 17 resolved, 7 not verified, 0 refused`.

## CI

- I ran `merge_train.py classify b976ba9c0f --pr 3907` from 01:43 to 02:11 UTC. Every run printed `WAIT b976ba9c0fb382c413ac60ed221ac6db4fd7118c pending: gate red: none`, exit 3 (`ev/classify_poll.txt`). The container restarted during the wait and one final run was taken afterwards. The review is complete, so this verdict returns with `pending-ci: gate`. Still running at 02:11 UTC: `tests / mutation-pins (1..12)` (`ev/check_runs.txt`).
- Every other required check is `success` except the three below.
- `tests / mutation` is red: `MUTATION TABLE REFUSED -- 1359 unpinned site(s) against 1263 at the ratchet base 19a1d2835f..., 96 of them added by this diff` (`ev/mutation_job.log`). This is the killed-unpinned-mutant red that `mutation-autofix` repairs (ci-autofix.md). The body's `## Red checks` names it, with the same 96 added sites. This delta writes no production line.
- `tests / closures` is red at `closure.py no-copies` with `COPY-CLAIMED: tests/ha_contract.py defines '_release', which is production's fault_log._release` (`ev/closures_job.log`). Its re-derive printed `closure: committed closures cover every file this run touched`, so it is not UNDER-SCOPED.
  - It is main's red. The same command fails the same way at origin/main `19a1d2835f`, rc 1 (`ev/no_copies_main.txt`).
  - This PR touches neither file: the three-dot diff over `tests/ha_contract.py` and `fault_log.py` is empty.
  - Main last touched them in #3967 (`f8e5c2f459`). See the note below.
- `tests / nightly-status` is red. It is outside the owed-reds set (`ev/owed_reds.txt`), so it is neither answered nor a block.

## Notes

- Note: stale-body: `## Head` describes `94ce63b984` as "an automatic merge by the orchestrator's script; any resolution inside the code head is described below", but no paragraph describes its two hand-resolved conflicts. This verdict's `## Scope` re-derives both resolutions. The body also lists two other heads, `ccf035a1a0` and `4c82fd87b1`, with the same sentence. Carry: dismissed: paperwork; the resolutions are re-derived above and touch no code line
- Note: round-count: this is round 9, and fix-review.md owes a re-cut from the fourth round. Every round since `6a354d0ed5` that returned `blocked` turned on a main merge or a test-file move, not on this PR's production code. Whether to re-cut is the orchestrator's call. Carry: dismissed: the rounds are driven by main merges re-heading the PR; the production diff has carried merge verdicts since 6a354d0ed5
- Note: root-cause-unanswered: tests / closures: the body's `## Red checks` does not name this red. It is not this diff's: `closure.py no-copies` fails identically at origin/main `19a1d2835f`, from #3967's `tests/ha_contract.py` `_release`. The cheaper detector is `python3 tests/closure.py no-copies`, a second's run, which #3967's own gate should have run. This PR cannot repair it, and the relay refuses `merge` while the check is red at this head. Carry: dismissed: main-side red owned by #3967's change to tests/ha_contract.py; the orchestrator repairs main
