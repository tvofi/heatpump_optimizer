Fix review: merge 40689c631895d5795e6582d373d98bfbef7f9adf

bus-nonce: 6e9d924dc00555152b436f43b9436914
pending-ci: gate

Round 3: a delta review over the reviewed head d74d57981bb8fad664085d8968a9fd5996fc5d8a (review packet `## Review scope: delta`).

## Scope

The delta d74d57981b..40689c6318 holds three merges and no commit of the PR's own: 2094e105a2 (origin/main 8938c1bc22 into the branch), 09b90dcab1 and 40689c6318 (origin/main 9c732e5dc2).
- `review_carry.py d74d57981b 40689c6318` prints `FRESH-REVIEW`, because 2094e105a2 is not the automatic merge of its parents (`ev/review_carry.txt`).
- The hand resolution is `tests/features_model.py` only (`git show --remerge-diff 2094e105a2`, `ev/remerge_2094e105a2.diff`). It keeps both of the blocks appended at the file's end: this PR's R11-D12-TWOZONE-NO-LOWER-LEARNER checks, then main's R11-OUTSIDE-HYBRID-SOURCE-P3 checks. It drops the conflict markers, restores the closing `)` and drops no line of either side. The structure and closures ledgers were resolved by the LEDGER-MERGE driver.
- The PR's own three-dot diff is unchanged. `git diff 884ac91c80...d74d57981b` against `git diff 9c732e5dc2...40689c6318` differs only in hunk offsets, the blank lines at the features_model join, and the structure budget base and result values, which moved with main (`ev/own_diff_old_vs_new.txt`). The production lines in coordinator.py and fabric_learning.py are byte-identical.
- No widening. The delta brings in main's production code (#4249 hybrid source: `_freeze_facts` gains `hybrid_source.freeze_fields`, new switches and store keys). Every new freeze field reads the hybrid-source config, which features_model notes nothing offers before part 3b. The PR's carry (`_closed_carrying_lower_zone`) neither reads nor writes `learning_freeze.Facts`. So no reviewed path is at a non-obvious risk, and features_model runs both blocks together at this head (below).

## Evidence

- Previous verdict's findings:
  - `pending-ci: gate`: superseded by this head's own CI wait (below).
  - The `figure` note (175 vs 176 checks): the unmutated count at this head is 185 after the main merges. It is still paperwork.
  - The `root-cause-unanswered: tests / closures` note: main's `closure.py no-copies` red was repaired on main by #4268 (4bcd628c71, which renames debug_collect's `kept`). That repair is in this head.
- Step 1, mutation proof at this head under every kernel (`bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py`):
  - Control: `ALL 185 FEATURE CHECKS (MODEL SEAM) PASSED`, `red on none` (`ev/mutant_control.txt`).
  - GUARD_OFF, the carry guard at coordinator.py:1113 set to `if False:`: `4 of 185 ... FAILED`, red on SkylakeX Haswell Sandybridge Nehalem. It matches the ledger pin `GUARD_OFF.7037b7df` (failed=4). The failures are the counter-span anchor, the matrix row, the 96 h house scale and the replay-outdoor check (`ev/mutant_GUARD_OFF.txt`).
  - MG, the `learner_room_unread(ctx._config) is None` conjunct dropped: `1 of 185 ... FAILED` on all four kernels, the matrix row `only two zones with no lower-floor sensor and an indoor entity carry ...` (`ev/mutant_MG.txt`).
  - CARRY_DEL, the `coord._last_house_sample = carried_lower_zone(...)` line replaced by `pass`: `3 of 185 ... FAILED` on all four kernels (`ev/mutant_CARRY_DEL.txt`).
- Round note: `vacuous_probe.py --head 40689c6318 --base 9c732e5dc2 --body <PR body>` prints `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)` (`ev/vacuous_probe.txt`).
- Step 5: the three-dot diff over `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden` is empty, so step 4 has no moved fixture to claim.
- Step 6 / D12: the delta adds no production line of the PR's. The matrix rows the previous round verified run green at this head in the control, and MG and GUARD_OFF still kill them.
- Step 7: the PR's REST head is 40689c631895d5795e6582d373d98bfbef7f9adf, the head measured.
- Step 13: `git merge-tree --write-tree origin/main 40689c6318` exits 0 against origin/main cf026a6036 (`ev/merge_tree.txt`), and LEDGER-MERGE resolves both ledgers.
- Step 14: `python3 tests/structure.py` at the head prints `STRUCTURE RATCHET PASSED` (`ev/structure_head.txt`). The PR's budget moves are decreases only, `class_excess_loc` -3 and `max_class_loc` -13 against the merge base.
- Step 11, CI:
  - The `gate` check-run 150947040430 concluded failure at 05:30Z with `FAIL run(s) [49071561408] at this head are still being judged; their gate decides` (`ev/gate_log_tail.txt`). That is the edit-kind deferral to the push run's gate, not a test red.
  - `merge_train.py classify 40689c6318 --pr 4252` read `WAIT 40689c631895d5795e6582d373d98bfbef7f9adf pending: gate red: none` on every poll from 05:47Z to 06:18Z (`ev/classify.txt`), so the verdict is returned with `pending-ci: gate`. At the last read every other required context had concluded success except `tests / coverage`, which was in progress.
  - The live check-runs are in `ev/check_runs.txt`.
- review_packet's `head-ready` refusal came from its GraphQL read, which this session cannot make. classify then read the head over REST.

## Notes

- Note: structure-merge: the head merged with current origin/main cf026a6036 has `tests/structure.py` exit 2: `class_excess_loc 16825 measured 16822 -3 BETTER`, improved and not recorded (`ev/structure_merged_main_full.txt`). origin/main alone passes. The cause: main (9c732e5dc2..cf026a6036) and this branch each moved `class_excess_loc` by the same 16828 -> 16825, so git's three-way merge takes the identical change once and the LEDGER-MERGE driver's base-plus-both-deltas rule never runs. That is the review_packet `structure` refusal. Nothing conflicts and it is no violation: the next main merge on the branch owes a `structure.py --record`. Carry: dismissed: the train re-proves the head on current main and the re-record rides that merge, per the brief's merges-cleanly rule
