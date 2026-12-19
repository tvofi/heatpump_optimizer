Fix review: blocked c87b3f8bf5326dc2f5ecd090d7348ac0b26a0193 merge-lossy: the main merge 07742b6a reverts four of #4374's recordings in tests/closures_recorded/ that the PR's own ledger rule would take from main

bus-nonce: 1b6b917a4964edd52e44a60833263c77

Round 2: a delta review over the reviewed head f2e38b24. The delta is b9a4714c, 616827c5 and the main merge 07742b6a with its resolution. No delta is under `custom_components/`, so the review does not widen.

## Block

- Merge 07742b6a resolved the `tests/closures.json` conflict against main 346ae68d. It wrote main's `recorded` changes into `tests/closures_recorded/` as "the larger of the two sides" (commit message and body `## Head`). For four scripts, only main changed the recording. On the branch side each value equals the merge base 82fd691f's table, because the branch's migration was lossless (`ours==base: True`). The resolution still kept the branch's value:
  - `tests/entities.py`: main `{'rc': 1, 'seconds': 3936.8}`, head `{'rc': 0, ...}`.
  - `tests/features_dhw.py`: main 0.9, head 3.3.
  - `tests/features_plan.py`: main 769.7, head 1625.4, which is outside the 2x band.
  - `tests/golden.py`: main 0.7, head 1.8.
  All four come from main's commit 2903c90add (#4374), which recorded them with `derive_closures.sh`. ev/recordings_resolution.txt and ev/migration_lossless.txt hold the figures.
- The PR's own driver for this file family is `tools/merge/ledger_merge.py` `merge3`. It returns `theirs` when `ours == base`, so a one-sided re-timing takes main's value. "Take the larger" applies only where both sides re-timed. I re-ran `merge3` per recording on base 82fd691f, ours 616827c5 (the per-file tables) and theirs 346ae68d. It differs from the head on exactly these four. The `closures` and `inert_reads` keys of the same resolution do match `merge3` (`equal to driver merge: True`). The PR's earlier resolutions (175085df, 23b32c54) checked `closure.recorded_table() == origin/main's recorded` (`True 44 44`). This one drops that check, and at the head it prints 4 differing scripts.
- Effect: `git merge-tree --write-tree origin/main c87b3f8b` is clean, so merging this PR silently reverts #4374's measurements. That includes `entities.py`'s rc=1, main's record that its recording run exited 1, which the head rewrites to 0. The lane plan (`_lane_plan_cmd`, `gate_lock.py`, `ci_predict.py`) then balances on the stale seconds.
- Repair: write main's four values into `tests/closures_recorded/tests/{entities,features_dhw,features_plan,golden}.py.json`. Then re-run the earlier rounds' check, `closure.recorded_table()` against `git show origin/main:tests/closures.json`'s `recorded` (expect `differ: []`). Correct the body's `## Head` resolution paragraph to match.

## Findings

- none

## Evidence

- Head reviewed: c87b3f8bf5326dc2f5ecd090d7348ac0b26a0193 (ev/HEAD.txt). It equals REST `pulls/4336` `.head.sha`, and the body's `## Head` names it.
- Previous verdict's block, resolved: `replay.py` `candidate()` now calls `closure.recorded_table()`. `python3 -I dev/audit/harnesses/r10_rca_ci_critpath_3/replay.py` at the head runs all six steps and ends `RESULT: does NOT hold [True, True, False, True, True, True]`. That is the same RESULT the previous verdict recorded at the base 82fd691f (ev/replay_head.txt). The census re-files the site as "closed in this diff".
- Previous findings I and J, resolved. Both are killed by `_selftest_recorded_readers` (ev/mutants.txt, driver ev/mutants_driver.sh, each mutant restored afterwards):
  - unmutated: `ALL 137 closure shrink pins PASSED`, with the four new pins `ok`;
  - I (`if new == prev:`): `FAIL autofix pushes a re-timing that changes only a recording`, rc 1;
  - J (`recorded = {}` in `_lane_plan_cmd`): `FAIL lane-plan balances the recordings beside CLOSURES`, rc 1.
- Census re-derived with the body's rule: 31 files at b9a4714c, 34 at 82fd691f, 31 at the head (ev/census.txt). Not re-derived: the body's "byte-identical to the review's ev/replay_base.txt". That file is not in this clone, so only the RESULT line was compared.
- 616827c5 adds `tests/closure.py` to the `mutant-driver` step's files in `tools/ci/selftest_closures.json`, an instrument table. `governance / instrument-self-tests` is a success at this head (packet digest).
- Merge: `git merge-tree --write-tree origin/main c87b3f8b` exited 0 against main 346ae68d (ev/merge_tree.txt), so there is no conflict.
- Role files: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched. Nothing under `custom_components/` or `www/` changed, so `--kernels` and the D12 matrix do not apply.
- CI: `merge_train.py classify c87b3f8b... --pr 4336` printed `WAIT c87b3f8bf5326dc2f5ecd090d7348ac0b26a0193 pending: gate red: none` (ev/classify1.txt, ev/classify2.txt). The packet's digest showed `gate` failure and `tests / nightly-status` failure. `nightly-status` is not in the set `merge_train.py owed-reds` prints (ev/owed_reds.txt), so it is owed no answer. I did not wait for `gate`, because the block above does not turn on CI.
- Finder's harness: the packet names none. This is a machinery part, so no finder harness applies.
