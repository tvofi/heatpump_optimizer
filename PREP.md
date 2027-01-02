# R13-AUDIT-PLAN-PERMANENT: what to build, in which order

Read at main 33fe6194ce6a, plan c789cdac7bd3, roster 9a6fa3a5d829, R13-CHECKS-SAY-RED cea670e7c1, R13-POLICY-standin e6bae18a88a2.
"Measured" was run; "read" is from the code only. What was run stands at the end.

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
Wait for: R13-CHECKS-SAY-RED (the roster's edge), which changes brief_lint.mjs, selftest_wiring.py and selftest_step.sh, and whose new rules
apply to your files; and R13-POLICY-standin (no edge in the roster), which rewords the sentence plan_check.py reads, see g.

## Where the tests go
Not into tools/audit/seat/p3/test_audit_plan.mjs: it reads ./audit-plan.js beside itself and throws from there (measured), and no CI step
starts it. The one owner of workflow drives is check-wave-script.mjs, whose DRIVEN table already names the P3 block. Move the checks there.

## Faults in the architect's copy to repair while landing it
a. `ground` tells every survey seat to run `find.py` in the working folder. No such file is among the five, on the plan branch, or written by any step
   (git ls-tree, git grep). Give make_packs.py a `find` verb that prints the judge's record by id, refuses an unknown id by name, and is what `ground` says.
b. The read stage needs "the register's TABLE.tsv". No tool under tools/ or .claude/ writes one (git grep: only its two readers).
   make_packs.py should read the judge's record itself; then `args.table` goes.
c. `fleet` compares asked with answered only when the caller gave `rows`. A seat that reports asked 53, answered 50 passes without it, and with
   stage "all" the caller cannot know the rows, because the packs are made in the same run. Compare the two always, and with `rows` when given.
d. With architect "session" the revision loop is skipped and the first `revise` is recorded as the owner's decision. plan-review.md: "After two
   `revise` rounds the plan goes to the owner". In session mode a first or second `revise` goes back to the session, which says how many came before.
e. `checks()` for an update reads before/PLAN.json in the working folder. No step writes it. The publish step takes it from the published ref first.
f. plan_check.py's self-test carries its own copy of the contract's target sentence, so it stays green when the contract changes.
   Add a check that reads the real architect-planner.md for round 14.
g. R13-POLICY-standin states 22.2 "in round 13" and from round 14 a rule without a number: the scored metrics not zero at the fork, `duplication_copies`
   left out. `contract_target` then answers None for round 14 and refuses every plan. From round 14 compute it: log2(1/0.7) times the summed weights of the
   scored metrics above zero in fork.json, without `duplication_copies`. The weights' one owner is tools/audit/archscore/; look there for a function
   before writing one. The same text excepts round 13 from the 40 % rule; the plan's `spread_note` already covers that.

## audit-verify.js
Line 356 (and the comment at 31) writes the draft roster to .claude/workflows/wave-r<N>-groups.json and runs brief_lint.mjs with no path.
Write it to `${ROUND_DIR}/roster/wave-r${round}-groups.json` (the basename must stay: roster_lib and replan.py read the round off it, and the grader's
line 2142 asks for it) and pass that path to brief_lint.mjs. Without the path a default run reads the old folder, and after R13-CHECKS-SAY-RED also the
newest live roster, never the draft: its 0 would say nothing. Then name that file among the architect's inputs in audit-plan.js: architect-planner.md
lists it as an input and the copy's prompt leaves it out.
Line 62 gives `phases` as plain strings; the copy's change 18 says the Workflow tool wants `{title}` objects, as the web-*.js files have. Same diff. audit-find.js:45 has the
same form and is outside this group's files.

## The three Python tools, in tools/audit/seat/p3/
- No closure entry is needed: tools/audit/ is a classified prefix in tests/closure.py (read). audit-plan.js and audit-verify.js are listed
  there as read by tests/entities.py, so the scoped gate selects that script.
- R13-CHECKS-SAY-RED's selftest_wiring.py refuses a program under tools/audit/seat/ with no self-test (`UNCONTROLLED`) and a self-test no workflow line starts
  (`UNWIRED`). plan_check.py has one (40 checks, 0 failed, measured at the new path). make_packs.py and merged_bodies.py have none: give each a `--self-test`
  that prints "<n> checks, 0 failed" and drives its refusal (a doubled id; no merged group). Start all three in governance.yml's step
  `p3-move-ledger-and`, where plan_audit.py's runs: the same subject, and no new step id to enter in selftest_closures.json.
- Each new tool gets an index line in INSTRUMENTS.md and its page under instruments/.

## The trial's script
small-fix.js, `readReview`: the verdict is made of the blocking findings alone. `own_mutant.killed` is required by the schema and read by nobody, and no field
asks for a test in the tree. So pair 5 (`lint-policy-symbols`) ended REVIEWED although nothing in the tree fails with the change taken out (the trial's own record).
Add a required `tree_test {command, check, red_without}` to the schema, ask for it in the reviewer's prompt, ask the fixer for the test, and let `readReview`
turn a merge without it into a block. The script decides, not the reviewer's wording. trial.py's `show` must ask both halves for the test, or a pair is unequal.

## For the lead to decide
- By its own rule the script did not win (time 0.27, tokens 0.52, one later fault against none). After the change pair 5 is run again, both halves, before it is used.
  Until then the folder stays under dev/audit/harnesses/ and nothing goes to .claude/workflows/, where every script needs a drive in the grader.
- Should R13-POLICY-standin become an edge of this group?

## Left out on purpose
brief_lint.mjs's default folder (D5-s10-03) is R13-CHECKS-SAY-RED's, built at cea670e7c1. The rule texts that name .claude/workflows/wave-*-groups.json
(brief-citations.md, delivery-status-tracking.md) are policy and outside this group's files.

## Runs
- The grader's new half on the architect's copy: 33 passed, 4 failed. Red:
  - a seat with no stated row count that answered fewer rows than it was asked -> s2 did not answer every row
  - a first revise goes back to the session that is the architect, not to the owner
  - no seat is told to run a program of the working folder: none is delivered there
  - an update takes the plan before it from the published ref
- The same checks on the repaired copy: 37 passed, 0 failed.
- The whole new grader on the repaired workflow and the changed audit-verify.js: 399 passed, 0 failed.
- The whole new grader on main's two workflows: 383 passed, 0 failed.
- The number plan_check.py reads out of the contract, by round:
  - main {12: 22.7, 13: 22.2, 14: 22.2}
  - handoff-wip/r13-policy-standin {12: None, 13: 22.2, 14: None}
- The trial's test with two new checks: today's script ok   a fixer that returns nothing twice: NO-RESULT
trial_test_failures=2, the changed script ok   a fixer that returns nothing twice: NO-RESULT
trial_test_failures=0.
- R13-CHECKS-SAY-RED's wiring check with the three tools in place:
  - UNWIRED tools/audit/seat/p3/plan_check.py: no workflow run line names its self-test
  - UNCONTROLLED tools/audit/seat/p3/make_packs.py: no self-test, and no tool with one drives it; give it one or delete it
  - UNCONTROLLED tools/audit/seat/p3/merged_bodies.py: no self-test, and no tool with one drives it; give it one or delete it

## Patches beside this file, each applied with git apply
- 1-grader-both-shapes.patch, against main: the first pull request.
- 2-audit-plan-repairs.patch, against the architect's copy: faults a (the prompt; the find verb is yours to write), c, d and e.
- 2-audit-verify-roster-path.patch, against main: the path and the lint. The architect's input and `phases` are not in it.
- 3-trial-tree-test.patch, against handoff-wip/r13-workflow-trial: the trial's script, its task text and its test.
