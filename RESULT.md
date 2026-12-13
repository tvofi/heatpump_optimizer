head=fcfb461f92a9303745b6072102d662faf83e1919
target=HEAD
main=9761df93bf4bff5b0a038d251c831424216e480d
merged-tree=14c02faeebb731139a400348729f6dd819abd967
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out. FAILED: tests/structure.py
selftests rc=1 82 scripts run (selftest_scope.py select): prepr.sh --self-test rc=2 (4 FAIL: body_push checks), other 81 rc=0. Scripts: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=2 (improved-not-recorded: class_excess_loc measured 16786, budget 16789)
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

--- run.sh log, last 60 lines (rc=1) ---
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 9761df93bf4bff5b0a038d251c831424216e480d
       5s  python3 tests/closure.py selftest
    1132s  python3 tests/features.py
     338s  python3 tests/features_plan.py
      49s  python3 tests/features_surface.py
      27s  python3 tests/features_inputs.py
      10s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1039s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     204s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      35s  python3 tests/config_flow_steps.py
      66s  python3 tests/cycle_lane.py
      28s  python3 tests/structure.py
      31s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     129s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     406s  python3 tests/env_drift.py --all 9761df93bf4bff5b0a038d251c831424216e480d
      69s  python3 tests/arch_score_head.py
      30s  python3 tests/validate.py
      75s  python3 tests/edge.py
     110s  python3 tests/backtest.py
     294s  python3 tests/boost_drift_replay.py
     171s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     124s  node tests/card.mjs
       6s  node tests/card_drift.mjs 9761df93bf4bff5b0a038d251c831424216e480d
     611s  python3 tests/stress.py
     160s  python3 tests/harness_headers.py
    3920s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

--- selftests: prepr.sh --self-test log, last 60 lines (rc=2) ---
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

--- structure.py log, last 60 lines (rc=2) ---
RESULT duplication_copies=3 count
RESULT functions_cc_over_15=25 count
RESULT functions_cc_over_25=6 count
RESULT import_cycle_modules=0 count
RESULT in_function_copies=10 count
RESULT max_cc=44 count
RESULT max_class_loc=7529 count
RESULT max_method_loc=361 count
RESULT methods_over_150=14 count
RESULT methods_over_200=6 count
RESULT module_excess_loc=21537 count
RESULT name_kept_members=38 count
RESULT seam_cut_total=415 count
RESULT unloaded_package_imports=0 count
RESULT thread_factor=1.0 ratio

########## ratchet vs structure_budgets.json (recorded_at bc53152a0b9a) ##########
  gain class_excess_loc 16786 (budget 16789, -3; not yet recorded -- see below)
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
  ok   max_class_loc 7529 <= 7529
  ok   max_method_loc 361 <= 361
  ok   methods_over_150 14 <= 14
  ok   methods_over_200 6 <= 6
  ok   module_excess_loc 21537 <= 21537
  ok   name_kept_members 38 <= 38
  ok   seam_cut_total 415 <= 415
  ok   unloaded_package_imports 0 <= 0

########## 1 metric(s) IMPROVED and not yet recorded ##########
  metric                                 budget     measured      delta
  class_excess_loc                        16789        16786         -3  BETTER (lower is better)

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

--- harness notes ---
Self-tests run by a driver that executes each selected governance.yml step's run: text through tools/ci/selftest_step.sh with RUNNER_TEMP set and selftest-scope.txt written; ${{ }} env values substituted (PR base/head/number) or dropped; setup-python outputs unset (PATH python3). Not the Actions runner.
prepr.sh --self-test reproduced the same 4 FAIL checks in a direct run from the merged worktree (the direct run then hit my 900 s timeout). Cause not established: body_push fixtures report 'ambiguous argument refs/heads/handoff-body/zz-lint'.
Not run: the seat's own gate lease was not taken (tests/gate_lock.py); the gate ran under run.sh's auto lease. owed-reds printed only (rc 0).

TOKENS input_tokens=380 output_tokens=55840 cache_creation_input_tokens=125737 cache_read_input_tokens=23579681 turns=190
METER started=2026-12-13T06:55:39Z finished=2026-12-13T11:12:53Z wall_s=15434 logs_bytes=2789755 model=claude-haiku-5-5
