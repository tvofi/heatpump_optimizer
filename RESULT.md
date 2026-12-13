head=fea9fa2828b28a4329b6ce4ed8db90d270046de4
target=HEAD
main=ac7f830f4aab2ca4a7e998a5e2ae616fd4ca82b3
merged-tree=6cd7b34d2ca488f5b374fa3b14919cc404d3066f
run.sh rc=1 MODE: SCOPED -- 36 script(s) run, 5 scoped out.
selftests rc=1 82 step(s) selected by selftest_scope.py select; 76 rc=0, 6 rc!=0 (all harness-environment, see tails): regret-oracle (127), prepr, open-pr, pr-args, beatd, update-pr (1)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Gate failures (real rc=1 from run.sh): tests/entities.py FAILED (1041s) with FAIL lines in a3/a4/a5/a8/a9/a10 (roster, HA contract, services); tests/stress.py FAILED (528s). Not established whether these reproduce on main; not re-run.
Owed reds (owed-reds, printed for the record): tests / typing; validate / validate-hacs.
Self-test first pass produced 55 non-zero exits because RUNNER_TEMP was unset; rerun with RUNNER_TEMP set cleared 49. The 6 left are harness gaps: regret-oracle uses an unevaluated GitHub expression; prepr/open-pr/pr-args/beatd/update-pr source $RUNNER_TEMP/bg/lib.sh which the runner does not create. Not counted as passes.

=== run.sh rc=1: last 60 lines of runsh.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only ac7f830f4aab2ca4a7e998a5e2ae616fd4ca82b3
       5s  python3 tests/closure.py selftest
    1063s  python3 tests/features.py
     322s  python3 tests/features_plan.py
      23s  python3 tests/features_surface.py
      25s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1041s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     153s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      24s  python3 tests/config_flow_steps.py
      46s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     115s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     381s  python3 tests/env_drift.py --all ac7f830f4aab2ca4a7e998a5e2ae616fd4ca82b3
      62s  python3 tests/arch_score_head.py
      30s  python3 tests/validate.py
      67s  python3 tests/edge.py
     109s  python3 tests/backtest.py
     268s  python3 tests/boost_drift_replay.py
     156s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     116s  node tests/card.mjs
       5s  node tests/card_drift.mjs ac7f830f4aab2ca4a7e998a5e2ae616fd4ca82b3
     528s  python3 tests/stress.py
     163s  python3 tests/harness_headers.py
    3620s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED

=== selftest regret-oracle rc: last 6 lines
/tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/steps/regret-oracle.sh: line 3: ${{ steps.regret-oracle-python.outputs.python-path }}: command not found

=== selftest prepr rc: last 6 lines
/tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/steps/prepr.sh: line 1: /tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/rt/bg/lib.sh: No such file or directory

=== selftest open-pr rc: last 6 lines
/tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/steps/open-pr.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/rt/bg/lib.sh: No such file or directory

=== selftest pr-args rc: last 6 lines
/tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/steps/pr-args.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/rt/bg/lib.sh: No such file or directory

=== selftest beatd rc: last 6 lines
/tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/steps/beatd.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/rt/bg/lib.sh: No such file or directory

=== selftest update-pr rc: last 6 lines
/tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/steps/update-pr.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/3c47c06a-b9ee-5bf4-869d-dd4a5ae63356/scratchpad/rt/bg/lib.sh: No such file or directory
TOKENS input_tokens=115 output_tokens=21479 cache_creation_input_tokens=90947 cache_read_input_tokens=5101832 turns=53
METER started=2026-12-12T23:46:11Z finished=2026-12-13T01:05:36Z wall_s=4765 logs_bytes=3560639 model=claude-haiku-5-5
