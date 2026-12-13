head=4d1ad0698da1f8360a9c51fe5efa8b3249da0825
target=HEAD
main=5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
merged-tree=cc3b9ed708af710e3bf78bb6702185e97286c7be
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=2 prepr (85 selected by selftest_scope select; 87 steps run incl. launch and unread; prepr rc=2, open-pr, pr-args, beatd, update-pr rc=0 after a re-run; all others rc=0)
structure rc=1
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Notes:
- run.sh: the only failed test script is tests/structure.py (FAILED at 11:17:23). Gate FAIL lines are that one script; the other FAIL-looking lines in the log are passing assertions' output.
- structure: class_excess_loc 16782 > budget 16779 (+3). The PR lowers the budget to 16779 while the tree measures 16782. Not fixed here.
- selftests prepr: 603 passed, 4 FAIL: "and pushes a body the lint passes" (V147 handoff-body), "CARRY 11" body refusal, and "pushes, saying so, when the roster cannot be read"; the log shows git "fatal: ambiguous argument 'refs/heads/handoff-body/zz-lint'" in the fixture. Not confirmed as environment or code.
- selftests first pass: 5 steps (prepr, open-pr, pr-args, beatd, update-pr) failed because my driver did not write $RUNNER_TEMP/selftest-scope.txt, so launch started nothing. Re-run with the file written; the rc above is the re-run.
- Not run: step 53 regret-oracle-python (setup-python uses:, no run text); step 3 strace and steps 139-141 (trace-only, off on a pull request).
- owed-reds: print only, rc=0.
- Setup check: OK (venv-ci python3, OPENBLAS_CORETYPE pinned to Haswell).

## run.sh tail (rc=1)
  ok   an idle child past the wall cap reports 124
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
       5s  python3 tests/closure.py selftest
    1171s  python3 tests/features.py
     362s  python3 tests/features_plan.py
      60s  python3 tests/features_surface.py
      31s  python3 tests/features_inputs.py
      10s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     972s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     170s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      23s  python3 tests/config_flow_steps.py
      59s  python3 tests/cycle_lane.py
      22s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       8s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     104s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     337s  python3 tests/env_drift.py --all 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
    1311s  python3 tests/arch_score.py
      55s  python3 tests/arch_score_head.py
      42s  python3 tests/validate.py
      59s  python3 tests/edge.py
      83s  python3 tests/backtest.py
     274s  python3 tests/boost_drift_replay.py
     292s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     139s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       6s  node tests/card_drift.mjs 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
     678s  python3 tests/stress.py
     153s  python3 tests/harness_headers.py
    3896s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
RC=1

## structure tail (rc=1)
RESULT const_modules_over_50=4 count
RESULT coordinator_attrs=133 count
RESULT coordinator_multiassigned_attrs=100 count
RESULT coordinator_private_reach=0 count
RESULT dead_methods=0 count
RESULT dead_top_level_symbols=0 count
RESULT duplication_copies=3 count
RESULT functions_cc_over_15=25 count
RESULT functions_cc_over_25=6 count
RESULT import_cycle_modules=0 count
RESULT in_function_copies=10 count
RESULT max_cc=44 count
RESULT max_class_loc=7522 count
RESULT max_method_loc=361 count
RESULT methods_over_150=14 count
RESULT methods_over_200=6 count
RESULT module_excess_loc=21522 count
RESULT name_kept_members=38 count
RESULT seam_cut_total=415 count
RESULT unloaded_package_imports=0 count
RESULT thread_factor=1.0 ratio

########## ratchet vs structure_budgets.json (recorded_at 2c6ade6f9205) ##########
FAIL class_excess_loc 16782 > 16779 (+3)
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
  ok   max_class_loc 7522 <= 7522
  ok   max_method_loc 361 <= 361
  ok   methods_over_150 14 <= 14
  ok   methods_over_200 6 <= 6
  ok   module_excess_loc 21522 <= 21522
  ok   name_kept_members 38 <= 38
  ok   seam_cut_total 415 <= 415
  ok   unloaded_package_imports 0 <= 0

1 STRUCTURE BUDGET(S) BREACHED
Three responses, all of them deliberate: pay for the lines
elsewhere; re-record because the tree genuinely improved; or, for
a genuine new production FEATURE, RAISE the budget because the
capability is worth the structure it costs. Paying is the first
question; a raise is for when the honest answer is that you
cannot. A raise needs the repository OWNER'S EXPLICIT CONFIRMATION
before the branch is pushed -- stop and ask, do not push and
explain.
A budget may only be re-recorded deliberately, on a clean tree,
with the reason in the COMMIT -- never to make a failure go away.
--record refuses any row that moves the wrong way unless you pass
--allow-regression="<reason>", and that reason belongs in the commit
message: main's history keeps it and never a pull-request body.
RC=1

## selftest prepr tail (rc=2)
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

603 passed, 4 failed

TOKENS input_tokens=154 output_tokens=32093 cache_creation_input_tokens=108280 cache_read_input_tokens=8537017 turns=77
METER started=2026-12-13T10:26:55Z finished=2026-12-13T11:47:00Z wall_s=4805 logs_bytes=2879802 model=claude-haiku-5-5
