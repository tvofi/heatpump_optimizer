Fix review: blocked 0108abf7f765306bc26ac53988927c15fc253f0a required-red: tests / fast (3.14, 2/4) is red at this head on the U5 run_part harness's inherited HPO_FAST_SHARD, a main-borne defect that main fails too; the delta's code, moved tests and closure re-record review clean

bus-nonce: 3cae2834d3db72110deea6ec430c7c6d

## Block

Round 4. This is a delta review under step 12, from the round-3 `merge` verdict at `e40167a88b`.

`merge_train.py classify 0108abf7f7 --pr 3930` prints `RED 0108abf7f765306bc26ac53988927c15fc253f0a pending: none red: gate` (rc 1; `ev/classify.txt`). Card C8 and `bus.sh post` refuse a `merge` verdict at a red, so this head cannot take one.

- **What is red.** The required context `tests / fast (3.14)` is in the `owed-reds` set (`ev/owed_reds.txt`). Its shard `2/4` (job 141470341258) fails `tests/entities.py` with `1 of 2821 ENTITY CHECKS FAILED`. The one failing check is `RUN_PART=fast skips the arch pair by name and RUN_PART=arch runs only it; dropping the fast skip is refused (U5, null control)`, and it prints `FAIL arch: only the pair runs, and its accounting passes: rc=0 ran []` (`ev/ci_fast2_failing_check.txt`).
- **Cause.** `dev/audit/harnesses/r10_ci_layout_u5/run_part.py` runs `tests/run.sh` with a stub `PYTHON` that exits 0. It strips `RUN_PART`, `GATE_SCOPE` and `HPO_CI_METRICS` from the child's environment, but it keeps the job's `HPO_FAST_SHARD=2/4` (`ev/ci_fast2_env.txt`). The stubbed `shards.py route` then writes an empty table, `shard_of` maps every script to shard 1, and a child run as shard 2 runs nothing.
- **Reproduction.** Unset, the harness reads `RESULT PASS (0 failed)` both at this head and at origin/main `1d9255838f`. With `HPO_FAST_SHARD=2/4` and CI's plan, it reads `RESULT FAIL (2 failed)`, `arch ... ran []`, at both (`ev/u5_run_part_repro.txt`).
- **Not this PR's.** The PR's three-dot diff does not touch the harness, `tests/run.sh` or `tools/ci/shards.py`.
- **Fix in flight.** Draft PR #3974 fixes the harness. Its body records the same red on main's own push run (46297756318) and states (d): `tests/entities.py` moved into shard 2/4 at the #3964/#3968 merges.
- **What clears the block.** Once #3974 lands on main and this PR's train merge picks it up, a re-run of the same gate clears it. No change to this PR's code is owed for this block.

## Findings

- The required red `tests / fast (3.14, 2/4)` at this head is the U5 harness's leaked `HPO_FAST_SHARD`. Main's push run is red on the same check. The fix is open as #3974, and it lands by its own merge, not by this PR. Carry: dismissed: owned and fixed by the open hotfix PR #3974, which records the defect, its state (d) and its null control; nothing to carry to a later stage
- Note: stale-body: `## Head` does not describe the hand-resolution in `18ca77d82a`, which `review_carry.py` names as `not the automatic merge of its parents`. That resolution moved this PR's span `R11-SEAM-inputs-freshness: the entry's reader, its clock, and live-input expiry` out of `tests/features.py` into `tests/features_plan.py`. It also took main's inline `datetime.now(...)` stamps in place of the PR's `_np_t0`, `_wx_t0` and `_fd_wx_t0` hoists, and main's wording in `docs/architecture.md`. `## Raise justification` and `## Red checks` still claim a `tests/features_frozen_budgets.json` raise of `lines` 105810 -> 106062 and a `tests/features.py` diff of +260/-8. At this head the three-dot diff touches no `tests/features_frozen_budgets.json`, and `tests/features.py` reads 15/15 (numstat). The only raises left are `tests/structure_budgets.json` `module_excess_loc` 21590 -> 21610 and `seam_cut_total` 413 -> 415. Carry: dismissed: paperwork on this PR's own body, refreshed with the next head; no later stage reads it

## Evidence

- Round 4 (step 12 delta). The previous verdict is `merge e40167a88b` (round 3). `review_carry.py e40167a88b 0108abf7f7` prints `FRESH-REVIEW`, because `18ca77d82a` is a hand-resolved merge (`ev/review_carry.txt`).
- Delta since `e40167a88b`:
  - `18ca77d82a` merges main `7095f4ac45` by hand. Its `--remerge-diff` is in `ev/remerge_18ca77d82a.diff`.
  - `10d9546cc2` re-records `tests/features_plan.py`'s closure (`ev/closure_rerecord_10d9546cc2.diff`).
  - `58350d2da9` and `0108abf7f7` are merges; the latter merges main `14c2dbc9fb`.
  - The delta changes no `custom_components/` code line. The production three-dot diff is the round-3 diff.
- The moved span is byte-identical to the round-3 span, blank lines aside. The one addition is a 12-line fixture header that rebuilds the imports the seam script no longer shares with `tests/features.py` (`ev/block_move.diff`).
- At the head, `PYTHONPATH=tests/hastub python3 tests/features_plan.py` reads `ALL 40 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0 (`ev/fp_head.txt`).
- Mutation proof (step 1), with my driver `ev/mut_driver.py` (the reviewer's instrument; exact-text replace, run, restore; `git diff --quiet -- custom_components` rc 0 after each run). Against `tests/features_plan.py` (`ev/mut_fp.txt`), all killed:
  - M5, `stale_keys` quiet filter off.
  - M5c, `details()` quiet skip off.
  - M6, `InputHealth.live` returns `None`: kills 2 checks.
  - M6b, `hold_current_hour` over the whole series.
  - M8, HA clock fallback restored in `_utcnow`.
  - M2, `read_state_power_kw` age gate off.
- Against `tests/features.py` lines 1-600 plus its `R.close` line, the body's driver (`ev/mut_f600.txt`):
  - Unmutated: `ALL 40 FEATURE CHECKS PASSED`.
  - R1, `scale=` deleted: `FAIL the age limit can be relaxed`.
  - R2, `enabled=` deleted: `FAIL the watchdog can be switched off entirely`.
  - The round-1 survivor stays killed.
- Closure (step 14): at the head, `tests/closures.json` `closures["tests/features_plan.py"]` holds 123 files, `coordinator.py`, `inputs.py` and `plan_step.py` among them. So the re-record is earned by the moved span, which reads them. `tests/closure.py select --diff 14c2dbc9fb` reads `MODE: SCOPED -- 31 script(s) run, 5 scoped out.` and runs `tests/features_plan.py`. CI's `tests / closures` and `tests / closure-scope` are success.
- Metrics at the head:
  - `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED`.
  - `features_freeze.py --check` reads `FEATURES FREEZE: HOLDS (0 refusal(s))`.
  - The three-dot `tests/structure_budgets.json` diff is `module_excess_loc` 21590 -> 21610 (+20), `seam_cut_total` 413 -> 415 (+2), `class_excess_loc` 17187 -> 17177 and `max_class_loc` 7754 -> 7743. These are the same deltas round 3 saw.
  - `budget-raise-gate` is red. The last approving review under mandate 6893738184 is at `bc071aa672`, so one is owed at this head after the verdict.
- Version and claims (steps 4, 5): the three-dot diff contains no `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `claimed_drift.txt` or `card_claimed_drift.txt`.
- Merge with main: `git merge-tree --write-tree origin/main 0108abf7f7` exits 0 at origin/main `1d9255838f` (`ev/merge_tree.txt`).
- Role contracts: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty (`ev/roles_diff_lines.txt`: 0).
- CI: `review_packet.py` refused `required-red: required context gate concluded failure`. `classify` read RED at render time and again at 21:42:43 UTC (`ev/classify.txt`).
  - Other red at render time: `budget-raise-gate` (approval owed, above).
  - Other red at render time: `tests / nightly-status`, which is not in the owed-reds set.
  - Every other required context is success.
- Round count: this is the fourth round. The block is a main-borne CI red, not a defect in the fix, so a re-cut buys nothing until #3974 lands.
