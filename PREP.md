# R13-AUDIT-PLAN-PERMANENT: what to build, in which order

Read at main 33fe6194ce6a, plan c789cdac7bd3, roster 9a6fa3a5d829, R13-CHECKS-SAY-RED cea670e7c1.
"Measured" was run at that main. "Read" is from the code only.

## What the group holds
Two owner items, no finding, no carry. The roster's brief names only the first.
- `owner:audit-plan-permanent`: round 13's planning workflow lands with its checker, its tests and the roster path of audit-verify.js.
- `intake:script-trial`: the fixed-script trial's reviewer blocks on a missing tree test before the script is used.

Sources. The architect's copy is in the tree of origin/plan/r13, `dev/audit/rounds/round13/PLAN/source/tool/`:
audit-plan.js, plan_check.py, make_packs.py, merged_bodies.py, test_audit_plan.mjs, CHANGES.md.
The trial is handoff-wip/r13-workflow-trial at 6a1c65f79576, `dev/audit/harnesses/r13_workflow_trial/`; its result is probe/pre-t-compare-r13-trial-pairs.

## Order: two pull requests, never one
CI grades a pull request with the BASE's `tools/policy/check-wave-script.mjs` (governance.yml, step "Restore the check source
from the base commit", then "Drive the wave script's branching"). Measured: main's grader on main's audit-plan.js, 383 passed, 0 failed;
the same grader on the architect's copy, 362 passed, 9 failed, the first "args.work is required". So:
1. First pull request: only the grader. Its block 'the P3 plan workflow' (line 2237 on) picks its half by a marker in the workflow's
   source, as `PANEL_DRIVER` does at line 1889: old shape, today's checks; new shape, the checks of test_audit_plan.mjs.
   CI runs the old grader there, so run the new one by hand on both workflows and quote both tallies in the body.
2. Second pull request, after the first is on main: the workflow, the three Python tools, audit-verify.js, the index lines,
   and the grader's old half deleted.
Both wait for R13-CHECKS-SAY-RED (the roster's edge): it changes brief_lint.mjs, selftest_wiring.py and selftest_step.sh, and its new rules apply to your files.

## Where the tests go
Not into tools/audit/seat/p3/test_audit_plan.mjs: it reads ./audit-plan.js beside itself and throws from there (measured), and no CI step
starts it. The one owner of workflow drives is check-wave-script.mjs, whose DRIVEN table already names the P3 block. Move the 32 checks there.

## Faults in the architect's copy to repair while landing it
a. `ground` tells every survey seat to run `find.py` in the working folder. No such file is among the five, on the plan branch, or written by any step
   (read: git ls-tree, git grep). Give make_packs.py a `find` verb that prints the judge's record by id, and name that in `ground`.
b. The read stage needs "the register's TABLE.tsv". No tool under tools/ or .claude/ writes one (git grep: only its two readers).
   make_packs.py should read the judge's record itself; then `args.table` goes.
c. `fleet` compares asked with answered only when the caller gave `rows`. A seat that reports asked 53, answered 50 passes without it, and with
   stage "all" the caller cannot know the rows, because the packs are made in the same run. Compare asked with answered always, and with `rows` when given.
d. With architect "session" the revision loop is skipped, and the first `revise` is recorded as the owner's decision (`owner_decision = verdict !== 'approve'`).
   Main's workflow gives two revisions first. In session mode a first or second `revise` must go back to the session.
e. `checks()` for a delta reads before/PLAN.json in the working folder. No step writes it. The publish step should take it from the published plan ref first.
f. plan_check.py's self-test carries its own copy of the contract's target sentence. Add one check that reads the real architect-planner.md for round 14,
   or a reworded contract is first noticed when P3 starts.

## audit-verify.js
Line 356 (and the comment at 31) writes the draft roster to .claude/workflows/wave-r<N>-groups.json and runs brief_lint.mjs with no path.
Write it to `${ROUND_DIR}/roster/wave-r${round}-groups.json` (the basename must stay: roster_lib and replan.py read the round off it) and pass that path
to brief_lint.mjs. Without the path a default run reads the old folder, and after R13-CHECKS-SAY-RED also the newest live roster, never the draft: its 0 would say nothing.
audit-plan.js's architect must then be given that file: architect-planner.md names it as an input and the copy's prompt leaves it out.

## The three Python tools, in tools/audit/seat/p3/
- No closure entry is needed: tools/audit/ and dev/audit/ are classified prefixes in tests/closure.py (read). audit-plan.js and audit-verify.js are listed
  there as read by tests/entities.py, so the scoped gate selects that script.
- R13-CHECKS-SAY-RED's selftest_wiring.py refuses a program under tools/audit/seat/ with no self-test (`UNCONTROLLED`) and a self-test no workflow line starts
  (`UNWIRED`). plan_check.py has one (40 checks, 0 failed, measured at the new path). make_packs.py and merged_bodies.py have none: give each a `--self-test`
  that prints "<n> checks, 0 failed" and drives its refusal (a doubled id; no merged group), and start all three in governance.yml.
- Each new tool gets an index line in INSTRUMENTS.md and its page under instruments/.

## The trial's script
small-fix.js, `readReview`: the verdict is made of the blocking findings alone. `own_mutant.killed` is required by the schema and read by nobody, and no field
asks for a test in the tree. So pair 5 (`lint-policy-symbols`) ended REVIEWED although nothing in the tree fails with the change taken out (the trial's own record).
Add a required `tree_test {command, check, red_without}` to the schema, ask for it in the reviewer's prompt and ask the fixer for the test, and let `readReview`
turn a merge without it into a block with the finding "no test in the tree fails with the change taken out". The script decides, not the reviewer's wording.

## Left out on purpose
brief_lint.mjs's default folder (D5-s10-03) is R13-CHECKS-SAY-RED's, built at cea670e7c1. The rule texts that name .claude/workflows/wave-*-groups.json
(brief-citations.md, delivery-status-tracking.md) are policy and outside this group's files.
