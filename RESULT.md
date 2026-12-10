head=d310af0f534d515c17ce33529d84b1f56e1a628a
target=d310af0f534d515c17ce33529d84b1f56e1a628a
main=187d6b2cd1452ae5ebdc946817aab4b64d195fdd
merged-tree=4bb32ddfd220a8a9c2828b2931a4c5e11811167c
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tests/closure.py changes the gate itself); only failure: python3 tests/structure.py
selftests rc=1 selftest_scope.py select chose 82 steps (SCOPED), run as 84 incl. launch+unread via tools/ci/selftest_step.sh in a driver; only prepr failed (601 passed, 6 failed)
structure rc=2
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

## structure.py (rc 2): improvement not recorded
RESULT duplication_copies=3 count
RESULT functions_cc_over_15=25 count
RESULT functions_cc_over_25=6 count
RESULT import_cycle_modules=0 count
RESULT in_function_copies=10 count
RESULT max_cc=44 count
RESULT max_class_loc=7582 count
RESULT max_method_loc=373 count
RESULT methods_over_150=14 count
RESULT methods_over_200=6 count
RESULT module_excess_loc=21547 count
RESULT name_kept_members=38 count
RESULT seam_cut_total=415 count
RESULT unloaded_package_imports=0 count
RESULT thread_factor=1.0 ratio

########## ratchet vs structure_budgets.json (recorded_at a5dbe3d3a034) ##########
  ok   class_excess_loc 16978 <= 16978
  ok   const_modules_over_50 4 <= 4
  ok   coordinator_attrs 133 <= 133
  ok   coordinator_multiassigned_attrs 100 <= 100
  ok   coordinator_private_reach 0 <= 0
  ok   dead_methods 0 <= 0
  ok   dead_top_level_symbols 0 <= 0
  ok   duplication_copies 3 <= 3
  ok   functions_cc_over_15 25 <= 25
  ok   functions_cc_over_25 6 <= 6
  ok   import_cycle_modules 0 <= 0
  ok   in_function_copies 10 <= 10
  ok   max_cc 44 <= 44
  ok   max_class_loc 7582 <= 7582
  ok   max_method_loc 373 <= 373
  ok   methods_over_150 14 <= 14
  ok   methods_over_200 6 <= 6
  gain module_excess_loc 21547 (budget 21552, -5; not yet recorded -- see below)
  ok   name_kept_members 38 <= 38
  ok   seam_cut_total 415 <= 415
  ok   unloaded_package_imports 0 <= 0

########## 1 metric(s) IMPROVED and not yet recorded ##########
  metric                                 budget     measured      delta
  module_excess_loc                       21552        21547         -5  BETTER (lower is better)

  You made the tree better here, so write it down. The ratchet only
  guards numbers that are recorded: for everything in the gap between
  a budget and a better tree the gate is not loose, it is ABSENT, and
  the improvement can be given back without anything failing (#350).
  This belongs in the PR that earned it -- that is the only PR that can
  say what moved and why.

  Run this, and commit the result with this change:

      python3 tests/structure.py --record

  Then say in the COMMIT message which rows moved and why -- the
  history of main keeps a commit message, never a PR body.

1 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED
Nothing here is a violation. Run the command above, commit the
table with this change, and say in the commit which rows moved.

## run.sh: only failing script is tests/structure.py (same cause); tail
  [23:29:00] ok     python3 tests/config_flow_steps.py (19s)
  [23:29:00] start  python3 tests/cycle_lane.py
  [23:29:41] ok     python3 tests/cycle_lane.py (41s)
  [23:29:41] start  python3 tests/structure.py
  [23:30:03] FAILED python3 tests/structure.py (22s)
  [23:30:03] start  python3 tests/typing_ruler.py
  [23:30:26] ok     python3 tests/typing_ruler.py (23s)

## prepr self-test (rc nonzero), 6 FAIL lines then last 60 lines
  FAIL an unpinned site with a body whose ## Red checks omits mutation is refused before the push (got , wanted 1)
  FAIL and the refusal is the red gate's own, naming mutation (got 0, wanted 1)
  FAIL and pushes a body the lint passes (null control: the same body without the session link) (got 1, wanted 0)
  FAIL and that body's commit names the handoff head it describes in a Code: trailer (V147) (got 1, wanted 0)
  FAIL and refuses a body whose carry its group does not hold, naming it and pushing nothing (CARRY 11) (got 1, wanted 0)
  FAIL and pushes, saying so, when the roster cannot be read (rc 3 is never a refusal) (got 1, wanted 0)
  ok   step 3f7 runs privacy_line and refuses on its rc
  ok   step 4 keys its wave-script run on WAVE_INPUTS
  ok   step 6g runs claims_reg_line and refuses on its rc
  ok   the clone's mirror lacks the pushed head (the gate's null control: 7b's read)
  ok   reds_head_sha finds a pushed head the mirror lacked
  ok   and returns the origin's sha for it
  ok   a head the origin does not carry is a skip
  ok   and the red-check arm (reds_arm, run by step 1a2) gates on it, not on 7b's UPSHA
  ok   the summary run keeps the refusal's rc
  ok   summary stdout carries no passing step's per-test chatter
  ok   and carries the REFUSE line with its reason (null control: the refusal stays visible)
  ok   and the refusal's failing lines
  ok   the last line is the result with rc, naming a unique log under TMPDIR
  ok   and that log holds the full output
  ok   PREPR_VERBOSE=1 prints the full output on stdout
  ok   a step stubbed to sleep 2 s prints an elapsed of at least 2 (C3)
  ok   and a no-op step after it prints 0 or 1, so the field times the step, not the run (C3's null control)
  ok   and the result line carries the run's elapsed read from the clock: SECONDS set to 1000 before summary_end prints 1000 or 1001, so a constant fails
  ok   the main flow's stdout PRE-PR line carries the run's elapsed from the clock (SECONDS=730 prints 730 or 731)
  ok   and a different clock (SECONDS=40) prints 40 or 41, so the field tracks the clock
  ok   the main flow starts the summary after step 1 and ends on its result line
  ok   merged_steps: tests/structure.py passes on HEAD merged with a clean main (the (d) arm's null control)
  ok   (d) a clean merge whose tests/structure.py fails is refused, though HEAD alone passes
  ok   a full run's merged_steps leaves ci predict to step 6d
  ok   (e) under PREPR_SKIP_CODE a ci predict red on the merged main is refused
  ok   and passes once main is green again (the (e) arm's null control)
  ok   a head that does not merge cleanly with main is refused, never measured on HEAD alone
  ok   receipt: a passing run with a body writes <HEAD sha> <tree sha> in the git dir
  ok   receipt: PREPR_SKIP_CLOSURES alone still writes one
  ok   receipt: a refused run writes none
  ok   receipt: a run with no body writes none
  ok   receipt: a PREPR_SKIP_CODE run (app_push --reuse) writes none
  ok   receipt: any other PREPR_SKIP_* writes none
  ok   receipt: a dirty tree writes none
  ok   receipt: HEAD moved past the run's start (a commit landing mid-run) is refused and writes none
  ok   receipt: a run whose start HEAD was not read writes none
  ok   receipt: --body-check writes none
  ok   body_push: the receipt at the code head becomes the Prepr: trailer
  ok   body_push: a receipt at a sha not in the code head gives none, and names it
  ok   body_push: a receipt whose tree is not the head's gives none, and names it
  ok   body_push: a receipt whose tree is the head's but whose sha (an ancestor) is not gives none
  ok   (a) a PREPR_SKIP_CODE run takes no heavy slot and drops the code-keyed steps
  ok   (a) and runs tests/structure.py and ci predict on HEAD merged with main, once each
  ok   (a) a run with a body removes an earlier receipt first, so one that writes none leaves none
  ok   (a, receipt) a receipt ref at HEAD's tree covers the code lane: no heavy slot, the code-keyed steps dropped
  ok   (a, receipt) null control: with the ref deleted nothing covers it
  ok   (a, receipt) an uncovered receipt hands step 3h's trigger the paths it did not measure
  ok   (a, hotfix) the main flow on a hotfix branch prints the scope line and the hotfix code-steps line, not a receipt reuse
  ok   (a, hotfix) null control: the caller's skips set, the same branch prints no scope line and the receipt line
  ok   (hotfix) a roster-classed hotfix branch prints the scope line and the hotfix code-steps line (never a receipt claim), and defaults both skips on in this shell only
  ok   (hotfix) null control: a non-hotfix branch prints nothing and sets neither skip
  ok   (hotfix) an explicit empty PREPR_SKIP_CODE (a full code run) wins; the closures default stays
  ok   (hotfix) an explicit empty PREPR_SKIP_CLOSURES wins; the code default stays
  ok   (hotfix) explicit values pass through unchanged and, both set, no scope line; a caller's own value is still a receipt reuse
  ok   (hotfix) the hotfix code-steps line is keyed to the roster's scoping, not to the value: a caller's literal PREPR_SKIP_CODE=hotfix is a receipt reuse
  ok   (hotfix) end to end: hotfix_class answers 1 for the roster's hotfix group only, through gate_priority.py --hotfix
  ok   (hotfix) null control: the same fixture's lease priority is 2 and 1, so the 1 / 0 above is the class, not the priority
  ok   (hotfix) the main flow decides the scope once, before REUSE is read from PREPR_SKIP_CODE

601 passed, 6 failed

## owed-reds
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation

NOTE: prepr self-test may be env-sensitive (git/gh/session-link lint in a sandbox); not rerun in isolation.
