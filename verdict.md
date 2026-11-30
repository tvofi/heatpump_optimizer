Fix review: merge 27767eda6697c6d7be0da6d1f73a65537a85953b

bus-nonce: 38bd0b1a647e953d1afe6187e5c4d83b
pending-ci: gate

## Scope

This is a delta round (fix-review.md step 12). The last merge verdict was at `0108abf7f765306bc26ac53988927c15fc253f0a`. `review_carry.py 0108abf7f7 27767eda66` prints `FRESH-REVIEW` because `581f0ccf73` is not the automatic merge of its parents (ev/review_carry.txt). The review covers that merge's resolution and the PR's own three-dot diff as it now stands.

## Evidence

- Resolution: `git diff $(git merge-tree --write-tree 2a54ba1acb fd489d1698) 581f0ccf` touches only `tests/features_plan.py`, 3+/3-. It removes the conflict markers and keeps both sides whole: the PR's `R11-SEAM-inputs-freshness` span, then main's `#3795` section, then `R.close`. No line from either side is lost (ev/resolution_581f0ccf_vs_auto.diff).
- Own diff: I compared the three-dot diff at 0108abf7f7 (base 14c2dbc9fb) with the one at this head (base 908956ba3c). Only hunk offsets, the span's position in `tests/features_plan.py` (+1 blank line) and the rebased `tests/structure_budgets.json` rows differ. The budget deltas are the same as at the reviewed head: `class_excess_loc` -10, `max_class_loc` -11, `module_excess_loc` +20, `seam_cut_total` +2 (ev/own_diff_0108abf7_vs_head.txt). No production line changed between the two diffs.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py` at the head reads `ALL 46 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0. Main's file at 908956ba3c reads `ALL 34 ... PASSED`. The 12-check difference is the PR's span, matching the body's `ALL 12 FEATURES BLOCK PASSED`, and main's `#3795` checks still run after it (ev/features_plan_head.txt).
- Mutation proof at the head (ev/mutants_plan.txt, ev/mutant_R1_features.txt). Each mutant is applied alone, run, and restored, and `git diff --quiet -- custom_components` exits 0 after each:
  - RESULT M4 `_current_weather` -> `(0.0, 0.0)`: killed. FAIL `a held forecast books the row covering now ... (D14-s2-02)`.
  - RESULT M6 live outdoor value not handed to `hold_current_hour`: killed. FAIL `a live outdoor sensor plans the current hour ... (D17-s2-02)`.
  - RESULT M5 quiet mark off: killed. FAIL `the six pushed pump flags quiet 255 min ... (D14-s2-01)`.
  - RESULT M7 bool admitted at both ECL110 arms: killed. FAIL `the ECL110 parser refuses a JSON bool ... (D1-s3-02)` [[1.0, 0.0, 1.0, 7.0, 3.0]].
  - RESULT M3 the fetch's `if problem:` off: killed. FAIL `a forecast that stopped advancing marks the data stale ... (D1-s2-03)`.
  - RESULT R1 `scale=config.staleness_max_age_scale,` deleted from `entry_reader` (the survivor of verdict bc071aa672): killed by `tests/features.py`, FAIL `the age limit can be relaxed`.
- `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED`, with `module_excess_loc=21439`, `seam_cut_total=415`, `class_excess_loc=17081` and `max_class_loc=7647`, each equal to its recorded row (ev/structure_head.txt).
- `git merge-tree --write-tree origin/main 27767eda66` exits 0. origin/main is `908956ba3c`, which is the head's merge base, so the head is current with main (ev/merge_tree.txt).
- Step 5: the three-dot diff touches none of `VERSION`, `manifest.json`, `RELEASE_NOTES.md` or either claim file. Step 4 therefore has no claim to compare.
- Figures I did not re-take in this round: the finder-harness figures, the archscore `dS +1.2247` and the class sweeps. The production code they measure is byte-identical to the code the 0108abf7f7 merge verdict reviewed, so they carry from that verdict and are not re-derived here.
- CI: `merge_train.py classify 27767eda66 --pr 3930` printed `WAIT ... pending: gate red: none` on every poll from 09:03 to 09:34 UTC (ev/classify.log). The required jobs were still queued. This verdict is returned pending CI, as the brief directs.
- `merge_train.py owed-reds` names 22 contexts. None of them is red at this head; the jobs had not run when I polled.
- Round: a delta round after the merge verdict at 0108abf7f7; this is the sixth reviewer verdict on this PR. The delta is a main merge whose only resolution is the union above.

## Findings

none
