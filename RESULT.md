head=1bd45a369c0605607b99ea04cd0043867cef0c82
target=HEAD
main=67722f94e4f809e1cd3de5413ab5781a52310de7
merged-tree=c3514f7be4c03d1332797dc0d912c1b49b18c018
run.sh rc=1 MODE: SCOPED -- 32 script(s) run, 9 scoped out.
selftests rc=2 (MODE: SCOPED -- 82 step(s) run; 82 scripts: 80 rc 0 on first run; prepr rc 2 on both runs; self-tests-outside-seat rc 1 on the parallel first run, rc 0 on a solo rerun; beatd rc 0 after its launcher ran)
structure rc=2
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL
NOTES: run.sh's only FAILED script is tests/structure.py (rc 2: an IMPROVED budget, max_class_loc 7558 -> 7548, not yet recorded; the tool says nothing is a violation, but rc is nonzero so this is not PASS).
NOTES: prepr self-test (tools/pr/prepr.sh --self-test) on merged tree: 603 passed, 4 failed, reproduced on a solo rerun. The same command on origin/main (67722f94): 607 passed, 0 failed. Failing assertions: "pushes a body the lint passes (null control...)", "that body's commit names the handoff head ... (V147)", "refuses a body whose carry its group does not hold (CARRY 11)", "pushes, saying so, when the roster cannot be read (rc 3...)". Each shows fatal: ambiguous argument 'refs/heads/handoff-body/zz-lint'. The PR diff does not touch body_push/prepr tooling; root cause not isolated.
NOTES: owed-reds (print only) exited 2 and listed the owed reds; not part of the verdict.
NOTES: the self-tests-outside-seat rc 1 came from policy_lint --self-test citing dev/governance/dimensions/D16.md (symbol pump_arbiter, 'not found in the tracked tree'). Solo rerun of the same step: rc 0; policy_lint --self-test alone in the merged tree: rc 0. Treated as a flake under parallel load, reported as seen.
NOTES: the self-test steps ran in 4 parallel lanes (not CI's job layout); the beatd and open-pr/pr-args/update-pr/prepr waiters were driven with the workflow's 'launch' step.

----- LOG TAILS (last 60 lines per nonzero rc) -----

== run.sh (rc=1) ==

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 67722f94e4f809e1cd3de5413ab5781a52310de7
       6s  python3 tests/closure.py selftest
    1245s  python3 tests/features.py
     276s  python3 tests/features_plan.py
      40s  python3 tests/features_surface.py
      32s  python3 tests/features_inputs.py
      10s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       2s  python3 tests/features_cycle.py
    1037s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     146s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      20s  python3 tests/config_flow_steps.py
      48s  python3 tests/cycle_lane.py
      27s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      97s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     407s  python3 tests/env_drift.py --all 67722f94e4f809e1cd3de5413ab5781a52310de7
    1916s  python3 tests/arch_score.py
      53s  python3 tests/arch_score_head.py
     349s  python3 tests/boost_drift_replay.py
       1s  python3 tests/plan_view.py
     177s  node tests/card.mjs
      10s  node tests/card_drift.mjs 67722f94e4f809e1cd3de5413ab5781a52310de7
     123s  python3 tests/harness_headers.py
    3181s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 57 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
rc=1

== structure.py (rc=2) ==
RESULT functions_cc_over_15=25 count
RESULT functions_cc_over_25=6 count
RESULT import_cycle_modules=0 count
RESULT in_function_copies=10 count
RESULT max_cc=44 count
RESULT max_class_loc=7548 count
RESULT max_method_loc=361 count
RESULT methods_over_150=14 count
RESULT methods_over_200=6 count
RESULT module_excess_loc=21569 count
RESULT name_kept_members=38 count
RESULT seam_cut_total=415 count
RESULT unloaded_package_imports=0 count
RESULT thread_factor=1.0 ratio

########## ratchet vs structure_budgets.json (recorded_at edae518476f1) ##########
  ok   class_excess_loc 16837 <= 16837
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
  gain max_class_loc 7548 (budget 7558, -10; not yet recorded -- see below)
  ok   max_method_loc 361 <= 361
  ok   methods_over_150 14 <= 14
  ok   methods_over_200 6 <= 6
  ok   module_excess_loc 21569 <= 21569
  ok   name_kept_members 38 <= 38
  ok   seam_cut_total 415 <= 415
  ok   unloaded_package_imports 0 <= 0

########## 1 metric(s) IMPROVED and not yet recorded ##########
  metric                                 budget     measured      delta
  max_class_loc                            7558         7548        -10  BETTER (lower is better)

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
rc=2

== prepr self-test, solo rerun (rc=2) ==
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

== self-tests-outside-seat, parallel first run (rc=1) ==
group_costs self-test: ok (null control, zero-sample stability, spike isolation, clamp, min samples, roster resolution, state paths)
ok   rest_node: a REST pull, its commits and comments flatten as the GraphQL node
ok   rest_node (null): no commit read falls back to creation, as the GraphQL node does
ok   fetch_rest: merged PRs only, across a full page, stopping at the first created before since
ok   fetch_rest: a short page ends the read
ok   fetch_rest: a PR created at the cut-off instant is read
ok   _gh: a read returns its stdout
ok   _gh (null): a failed read raises, never returns
ok   read_prs: a fresh read writes the cache, a second replays it without a read
ok   input_note names the read and a replayed cache
ok   run --via rest: the rest read builds the PR list
ok   run --via rest: sizes_provenance ends naming fetch_rest
ok   run --via graphql (null): sizes_provenance ends naming fetch
ok   run --prs-cache: sizes_provenance ends naming the replay, no read made
ok   branch maps R9-A to #11
ok   a roster `merged in #N` pointer maps R9-B to #12
ok   resume.commit as a merge commit maps R9-C to #13, its branch adds #14
ok   a shared roster branch naming a group in its title maps nothing
ok   start is the dispatch stamp when it is earliest (R9-B 20.0 h)
ok   a repeated (verdict, head) counts once: R9-B rounds 2, blocked 1
ok   a group with no merged PR is not a row
ok   R9-C's hours are its two parts' 6 h + 4 h, not the 12 h span with the gap
ok   cited_carries: ranges and lists, not the remainder, not forward-carry
ok   cited_carries: a `Carry: R9-X` marker cites nothing
ok   cited_carries: a forward-carry disposition saying Done counts, one not in this diff does not
ok   cited_carries: `not done here` cites nothing
ok   pctl is linear: p75 of 1..4 is 3.25
ok   model: the round cost is the Theil-Sen slope, median of 8..15 = 11.5 h
ok   model: first_round_hours is the p75 of the round-adjusted hours (14.0)
ok   model: sizes_hours composes it with the mean rounds: 14 + 0.8 x 11.5 = 23.2
ok   model: a cell of n>=5 is published per class, one under MIN_CELL is not
ok   round_slope is the median pairwise slope, not the mean (5.5, not 9.25)
ok   round_slope does not depend on row order: ascending, reversed and shuffled rows agree (5.5)
ok   model: a larger size planning shorter is lifted to the smaller's hours, and says so
ok   model: carry_baseline is the median carries per size
ok   model: carry_hours is the slope of round-adjusted hours on carries
ok   model: an unmeasured size is absent, never imputed
ok   part_rows: R9-C's part 2, 4.0 h, 4 carries
ok   carry_model: hours per part and a part's carry capacity (p90)
ok   carry_model: the capacity is the p90 of carries per part, not the median (16.0)
ok   carry_model null: no part cites a carry -> no model
ok   held_rows: carry 1 answered, five open
ok   held_report a: a carry whose P-number landed in a future group's carry
ok   held_report b: a carry a merged body forward-carried by number to a future group
ok   held_report c: text only another HELD group carries is owned here, and a forward by number whose words do not match the carry is not a forward (null control)
ok   held_report c: text three groups carry is boilerplate, not a landing
ok   held_report c: a carry naming P200 and P201 has not landed where only P200 did
ok   a forward marker naming a lower-case-segment group reads the whole id
ok   an upper-case forward marker reads as before (null control)
size_durations self-test: 0 failed
  skip     required-contexts     ruleset 23698884 field `bypass_actors` is absent from the live read (this token cannot see it); it is UNCHECKED this run, not confirmed

dev/governance/dimensions/D16.md
  ERROR   [citations] dev/governance/dimensions/D16.md: symbol `pump_arbiter`: not found in the tracked tree, and no tag SHA is cited in this file

KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)

TOTAL: 1 error(s) across 58 policy file(s)

FIXTURE ok: 96 error(s) hold 281 pins across 12 check classes on fixtures/policy-rot/ and fixtures/policy-loop/
METER started=2026-12-12T20:18:41Z finished=2026-12-12T21:24:42Z wall_s=3961 logs_bytes=3046204 model=withheld-per-repo-rule
