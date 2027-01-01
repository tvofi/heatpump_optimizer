Fix review: merge 5b09657e0c8249651ef5dc9f65aa0fb7eecb410c

Round 5, the merge resolution only. 5b09657e has two parents: 51faa806ace7283fed1ef5d0ad53b10b0d581cd1 (verdict `merge`) and main 8eef4ff1b8be7808075df70a4a96b467a687d698. The old merge base is 2c64fe34c4503cd03de6a694d60c81cb6c48ed44. Nothing blocks.

## The points

1. **The merge, rebuilt.** With the `claimnotes` and `ledgermerge` drivers installed, merging 8eef4ff1 into 51faa806 gives tree 9b06e2ec5d99f8f42bb38536b427375a3c6889f6, which is the tree of 5b09657e.
2. **The branch's own lines.** I compared every added and removed line of 2c64fe34..51faa806 with those of 8eef4ff1..5b09657e, file by file and in order. They differ in `tests/structure_budgets.json` alone:
   - `class_excess_loc` was 13989 to 13985 and is now 13980 to 13976. Main lowered it by 9 and the branch lowers it by 4; the merged value carries both.
   - `recorded_at`: main and the branch now name the same commit, 2c64fe34, so the line has left the branch's diff.

   Main's own lines, compared the same way (2c64fe34..8eef4ff1 with 51faa806..5b09657e), also differ in those two entries only.
3. **Sections whole.** In `tests/features_model.py`, `tests/features_plan.py` and `tests/guard_pins.py`, every top-level function either side added or changed is in the head unaltered, and the count of each line is base plus both sides' changes. `features_plan.py` is main's change; the branch does not touch it. The two production files both sides changed hold by the same line count: `store_schema.py`, and `thermal_learning.py`, where no function or method was changed by both sides.
4. **Scripts at 5b09657e**, Python 3.14.7, the suite's stubs on the path:
   - `tests/structure.py`: passed, rc 0. It measures `class_excess_loc` 13976 against a budget of 13976, so the merged figure is the tree's own.
   - `tests/features_model.py`: all 1224 checks passed, rc 0.
   - `tests/guard_pins.py`: all 1221 checks passed, rc 0.

Not finished: `tests/features_plan.py`, which the order did not ask for; I started it too, and it was still running when this was published, so it is no evidence either way. Not run: the gate, the mutation table. Not read: the pull request's checks, its body, the red history of the range.

## Notes

None new. The notes of the verdict at 51faa806 stand as they are.
