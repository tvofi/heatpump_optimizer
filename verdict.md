Fix review: merge 095d7315de0edda81cbd107b8a64b0034768a0e3

bus-nonce: fdf7f120c8d48da67bc8b1ee057b41ee
pending-ci: gate

## Summary

Round 2, a delta review over the round-1 `merge` verdict at 65ee3a7b1e1141bbbb3c13760e65f951f4f293f0 (comment 7264555978). `review_carry.py 65ee3a7b1e 095d7315de` prints `FRESH-REVIEW`, because 0e05e15598 is a hand-resolved merge of main and not the automatic one. So this round reviews the delta, `git diff 65ee3a7b1e 095d7315de`. It has three parts:
- the main-merge resolution 0e05e15598, whose remerge diff touches only the `tests/features_frozen_budgets.json` `lines` conflict, resolved to 105471;
- 7e3d0d3798, which moves `_t2_quarterly` to `tests/plants.py`;
- 095d7315de, a merge whose remerge diff is empty.

No delta path is under `custom_components/`, so nothing widens the scope. The round-1 findings were all routed (dismissed) and stay as they were. `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the role contract is current. `git merge-tree --write-tree origin/main 095d7315de` exits 0 (tree f012460970). The merge base is origin/main's tip fd489d1698. VERSION, the manifest, RELEASE_NOTES.md and both claim files are untouched in the three-dot diff (ev/untouched.txt).

## Evidence

- The delta's move is byte-identical. `_t2_quarterly` in `tests/plants.py` matches the text of the def in origin/main's `tests/features.py` and in origin/main's `tests/features_plan.py` (ev/t2q_byte_identical.txt). Both scripts now import it: `tests/features.py:53367` and `tests/features_plan.py:662`.
- Mutant MA, the guard against the delta. Restoring the `_t2_quarterly` copy in `tests/features_plan.py` makes `features_freeze.py --check` exit 1 with `copy: tests/features_plan.py:662 binds _t2_quarterly` (ev/mutant_MA.txt). At the head it prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/freeze_head.txt). This reproduces the body's claim that the merged tree refused #3947's copy.
- Mutant MB, the moved body. Setting `_t2_quarterly`'s `"total"` to `0.0` in `tests/plants.py` makes 3 of the 34 plan-seam checks fail (the #3795 seen-set checks) (ev/mutant_MB.txt). Restored, the head prints `ALL 34 FEATURE CHECKS (PLAN SEAM) PASSED` (ev/features_plan_head.txt).
- Full `tests/features.py` at the head: `ALL 6404 FEATURE CHECKS PASSED`, exit 0, with no `FAIL` line (ev/features_head_full.log).
- Step 14, the `lines` figures:
  - `wc -l tests/features.py` gives 105462 at the head, matching the manifest's 105462.
  - At 0e05e15598 it gives 105471, matching that commit's resolved 105471.
  - On origin/main it gives 105813, matching main's manifest's 105813.
  - The drop is earned by the moved lines. Structure ratchet: `STRUCTURE RATCHET PASSED` (ev/structure_head.txt).
- CI: `merge_train.py classify` printed WAIT for about 33 minutes of polling at 90 s intervals, the last line being `WAIT 095d7315de0edda81cbd107b8a64b0034768a0e3 pending: gate red: none`, so the verdict carries `pending-ci: gate`. No context was red at any poll (ev/classify.log). The owed-reds set is in ev/owed_reds.txt.
- Not re-derived this round: the closure-size figure and archscore `dS +0.0000`. CI's closures, closure-scope and arch-score contexts are cited for them. The round-1 figures carry from that verdict, because the delta does not touch the guard, the controls or the closure records.
- Self-audit: `carry_audit.py check` over this verdict prints `CARRY-AUDIT: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)` and exits 0 (ev/carry_audit.txt). For the body, the review packet's carry_audit at the head reads 7 items, all 7 routed and none with a bad destination. This round opens no new finding.
