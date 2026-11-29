Fix review: blocked bae5435043852d56f3827acadaa8afdb4604d182 ci-red: required gate is red at this head on tests / fast (3.14, 1/4), inherited from main b0a4ae22 (features.py freeze), not this diff

bus-nonce: 267d10e5ef7ab11b85396be833f44a1e

Round: first (no `--reviewed-head`). Reviewed from a detached worktree at bae5435043852d56f3827acadaa8afdb4604d182. The code review passes. The only block is C8: a head whose required check is red takes no `merge` verdict.

## Block

- `merge_train.py classify bae5435043852d56f3827acadaa8afdb4604d182 --pr 3941` exited 1 and printed `RED bae5435043852d56f3827acadaa8afdb4604d182 pending: none red: gate` (`ev/classify_poll.txt`).
- The gate job's log names one red: `FAIL tests / fast (3.14, 1/4): failure (this run)`.
- That shard checked out `refs/remotes/pull/3941/merge` = `Merge bae5435043 into b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba`. It printed `3 of 2802 ENTITY CHECKS FAILED`, all three in `tests/features.py keeps the freeze`: `tests/features.py has 105273 lines, above the 104695 tests/features_frozen_budgets.json records` (`ev/fast_1of4_features_freeze.txt`, `ev/fast_1of4_log_tail.txt`).
- This diff touches neither `tests/features.py` nor its manifest. At b0a4ae22 the file has 105273 lines against a manifest of 104695. At current origin/main (1059c04a8b, #3946 `fix/r11-hotfix-main-fast`) both read 105273 (`ev/merge_and_main.txt`).
- Remedy for the orchestrator: re-run the fast lane and the gate on a merge ref against current main. No change to this branch is owed. Once classify reads GREEN at this head, the review below stands as `merge`; nothing in it depends on the red.

## Red checks

- `gate` / `tests / fast (3.14, 1/4)`: both are in the owed-reds set (`ev/owed_reds.txt`). The cause is outside this diff: main at b0a4ae22 carried a `tests/features.py` line count above its freeze manifest. #3946 fixed it on main. The cheapest detector for this PR is none, because the PR does not touch the file.
- `tests / nightly-status`: red, but not in the owed-reds set, so it is not answered.

## Findings

- Residual: three mutants of the rewritten reader survive the committed controls (`control:headroom:reads_the_replay_job`, `control:headroom:cap_read_is_linear`). Only the body's out-of-tree equivalence corpus kills them (`ev/mutants_head.txt`):
  - `fullmatch` changed to `match` (corpus disagrees on 18265);
  - `strip(" \t")` changed to `strip()` (4525);
  - accepting an unterminated trailing cap line (43229).

  The same gaps survive the old regex's controls at merge base 98541868ad (`ev/mutants_base.txt`: dropping the trailing `\n`, or widening the blank arm to `\s`, leaves 41/41 controls passing). The PR does not make them worse. The reader's only input is `tests.yml`, which the head reads as 60, the same as the base regex. Carry: dismissed: pre-existing test gap at the merge base on a CI-only reader whose single real input reads identically at both ends, not introduced or widened by this diff

## Evidence

- Step 1, mutation proof at the head (`ev/mutants_head.txt`, driver `ev/controls_driver.py`, each mutant restored and checked with `cmp`):
  - the old backtracking regex reintroduced: `FAIL control:headroom:cap_read_is_linear read None in 1.190 s`;
  - a blank line ends the job: `FAIL control:headroom:reads_the_replay_job`, corpus disagrees on 22547;
  - only the first header read: `FAIL control:headroom:reads_the_replay_job`, corpus 21436;
  - my own mutant, the four-space indent rule dropped: `FAIL control:headroom:reads_the_replay_job`, corpus 20452.

  All three of the body's named mutants fail as claimed. The 22547 and 21436 counts reproduce exactly. The regex mutant's time differs by host (1.190 s here against the body's 6.117 s), and both are above the 0.25 s bound.
- Step 2: the packet names no finder's harness ("none named"). The finding is CodeQL alert 69 (`py/redos`). `CodeQL` and `codeql / Analyze (python)` read success at this head. That success is what settles the alert, and I could not run it locally.
- Steps 3 and 8, the equivalence corpus re-derived (`ev/head_corpus_controls.txt`): `corpus 254400 strings, base matched 55785; head disagrees on 0; null control disagrees on 14660`, rc 0. This equals every figure in the body. My copy of the driver is transcribed from the body (`ev/corpus_driver.py`, sha1 cccc4423…), not the fixer's file (body sha1 054b3585…). The difference is whitespace in transcription, and the logic is as quoted. `replay.controls()` at the head: 42 checks, 0 failed. `replay_timeout_minutes(REPLAY_WORKFLOW.read_text())` reads 60.
- Step 4: no golden or claim file is in the diff (`git diff merge-base...head --name-only` names only `dev/programme/delivery/3941.md` and `tests/replay.py`).
- Step 5: `VERSION`, the manifest version and `RELEASE_NOTES.md` are untouched. `custom_components/` is untouched.
- Step 6: this is a one-seam class (one regex site, the alert's). The body names no enumeration rule and states one seam, so no class rule is owed.
- Step 7: the body names head bae5435043852d56f3827acadaa8afdb4604d182, the head I measured.
- Step 13: `git merge-tree --write-tree origin/main bae5435043852d56f3827acadaa8afdb4604d182` gives rc 0 (tree 4a9ccfd177), with no conflict.
- Step 14: the diff moves no budget, closure, ledger or golden.
- Step 15: the line-wise reader is local to `tests/replay.py`, and its compiled pattern is a module constant beside `REPLAY_WORKFLOW`. No architecture concern.
- Step 16: not applicable, since there is no actuator write.
- Roles check: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
