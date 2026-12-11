head=bf48697f3ffb1b493818940b208070947cd99afc
target=bf48697f3ffb1b493818940b208070947cd99afc
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=57d0500a271a4ba6fde99179624fd2facfb35546
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 for 41 of 46 selected steps; beatd/pr-args/prepr rc=0 on rerun with launch; open-pr, update-pr rc=2 (see note: seat-runner bash syntax error after the self-test itself printed "pr_args self-test: 307 checks, 0 failed")
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds rc=0 (printed only).

Cause of FAIL: tests/entities.py, "4 of 3073 ENTITY CHECKS FAILED" -- the single root:
  tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records
The same numbers hold at origin/main (fdb191b0: 106245 lines, budget 106244) and at the PR head, so this red is INHERITED FROM MAIN, not introduced by this PR (diff of PR does not touch tests/features.py or the frozen budget). Three null-control FAILs derive from the same line-count error.
No other FAIL in run.sh. Note: run.log also holds a3:/a4:... FAIL lines printed by entities.py's own negative-control fixtures; they are not counted.

Note on open-pr/update-pr rc=2: this seat's ad-hoc runner appended the launcher's lines to those waiter steps, producing "syntax error" in the generated script after the self-test passed; an instrument defect of this seat, not a PR result. All other self-test steps passed.

--- entities.py last lines ---
4 of 3073 ENTITY CHECKS FAILED
>>> FAILED: python3 tests/entities.py
