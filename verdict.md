Fix review: merge b0130248dd36a25dffe8029bed9ef701b1e9daa0

bus-nonce: cd5c6f45058c6744712b5319824dd0aa
pending-ci: gate

Round: fourth review of this PR. The packet reads scope `full`, because no verdict names the dispatch's reviewed head 1bd45a369c (a bot merge of main). The last verdict is `merge` at 2571f50fa1 (probe/rev-4249-b23811ed). `review_carry.py 2571f50fa1 b0130248dd` prints FRESH-REVIEW, and the only reason it gives is `tests/structure_budgets.json`. I re-checked the production diff in full against that verdict's head, and re-ran its mutants at this head.

## Evidence

- Head measured: b0130248dd36a25dffe8029bed9ef701b1e9daa0 (ev/HEAD.txt), the PR's live head by the REST pulls API at read. Merge base ac7f830f4a. The body's `## Head` names this head.
- Delta over 2571f50fa1: its first-parent commits are bot merges of main (d2450ca4e0, 1bd45a369c, c02ebe5bd9, cd06cf37cd, b0130248dd), plus the authored 25e4bf4279. That commit holds two main merges (c19f13833b, 25e4bf4279) and one record, bcfd575c06 (`max_class_loc` 7558 -> 7548). The PR's three-dot changed-file set is identical at 2571f50fa1 and at this head (46 files). The `+/-` line sets are identical file by file, except `tests/structure_budgets.json`. So no production delta exists and no widening is owed.
- `tests/structure_budgets.json`, three-dot at this head: `class_excess_loc` 16836 -> 16828, `max_class_loc` 7552 -> 7542, `module_excess_loc` 21569 -> 21561, all downward, the same -8/-10/-8 shape as at 2571f50fa1, re-based on main's newer figures. Measured `python3 tests/structure.py` at the merge base: 16836, 7552, 21569. At the head: 16828, 7542, 21561, `STRUCTURE RATCHET PASSED`, each budget equal to its measurement. So the movement is the PR's own coordinator diff, which earlier rounds checked (round 1 restored the condensed comments and read +16). No raise.
- Mutants at this head, each restored after, `git status --short` empty. Baseline `PYTHONPATH=tests/hastub python3 tests/features_model.py`: rc=0, `ALL 180 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/base_features_model.log).
  - switch.py:306 `HybridSourceSwitch.is_on` `.enabled` -> `.manual`: killed, rc=1, 1 of 180 failed (ev/m_is_on_manual.log).
  - switch.py:326 `HybridManualSwitch.is_on` `.manual` -> `.enabled`: killed, rc=1, 1 of 180 failed (ev/m_manual_is_on_enabled.log).
  - coordinator.py:3511 `_freeze_facts` `cooling=bool(signals.mode.cooling)` -> `cooling=False`: killed, rc=1, 1 of 180 failed (ev/m_cooling_false.log).
  - boost.py:860 `set_hybrid_source` GUARD_OFF (ledger row 377359f8): killed by tests/features_model.py, rc=1, 1 of 180 failed (ev/m_set_guard_off.log).
  - boost.py:881 `restore_session` GUARD_OFF (ledger row b35fdc15): killed by tests/finite_boundary.py, rc=1, with the store round-trip and opt-out checks failing on `hybrid_source` (ev/m_restore_guard_off.log).
- Under every kernel: `PYTHONPATH=tests/hastub cloud-setup.sh --kernels python3 tests/features_model.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_model.log). A first run without PYTHONPATH failed on `ModuleNotFoundError: homeassistant`. That was my environment, not the head.
- vacuous_probe at the head: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- `git merge-tree --write-tree origin/main b0130248dd` against origin/main 884ac91c80: rc=0. The ledgermerge driver printed `LEDGER-MERGE: resolved` for tests/closures.json and the two D6 claim registers. No conflict (ev/merge-tree.txt).
- VERSION, the manifest version, RELEASE_NOTES.md and both claim files are absent from the three-dot diff. Role files: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- D12: production is unchanged since the round-3 merge verdict, which judged the matrix (flags, store, availability, cooling at unit and coordinator level, indoor key, DHW owner, unusable key, languages; P3B/P3C rows carried to the group's split). Its rows still pass at this head (tests/features_model.py 180 passed, tests/finite_boundary.py green at baseline).
- Red checks: the body answers `tests / closures` at 751b441b8f and `governance / instrument-self-tests` at 1bd45a369c. The second is outside the `merge_train.py owed-reds` set. Neither is a head red.
- Earlier verdicts' Residual (equivalent mutants, carried to R11-OUTSIDE-HYBRID-SOURCE-P3) and their notes still hold. This delta touches none of them.
- Finder's harness: the packet says `none named`. Production is unchanged since the last merge verdict, so I did not re-run it.
- CI: `merge_train.py classify b0130248dd --pr 4249` printed rc=3 `WAIT b0130248dd36a25dffe8029bed9ef701b1e9daa0 pending: gate red: none` at every poll from 00:32Z to 01:07:02Z (ev/classify.txt), hence the pending-ci line. In the check-runs at the last read (ev/check_runs.txt), the one failure is `gate` job 150865408935, a `CI edit` run. Its log ends `FAIL run(s) [49044635124] at this head are still being judged; their gate decides` (ev/gate_job_tail.txt). So it defers to the push run, which is still in progress (tests / closures, coverage, replay, arch-instrument; tests / mutation success). Classify reads `gate red: none`. No red is concluded at this head, so no owed red needs an answer here. The relay refuses this verdict over a red.
