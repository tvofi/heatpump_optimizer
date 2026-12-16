head=416ae3a447d1ac93f1b071d118a1f7c209c2a58a
target=HEAD
main=cf6702ac8918b9c536bd349428af251e595b3568
merged-tree=22b6f10d974679452edda06e02a44e7523002a2d
run.sh rc=1   MODE: SCOPED -- 36 script(s) run, 5 scoped out.
selftests rc=0 scripts run: 83 of 134 gated steps selected by selftest_scope (scope step), plus launch; 85 STEP lines, all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
Cause: tests/stress.py FAILED after 919 s (run.log line 152). Not bent; reported as the gate found it.
owed-reds rc=0 (printed for the record, not a gate step)

--- last 60 lines of run.log (run.sh rc=1) ---
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only cf6702ac8918b9c536bd349428af251e595b3568
       6s  python3 tests/closure.py selftest
    1350s  python3 tests/features.py
     895s  python3 tests/features_plan.py
      58s  python3 tests/features_surface.py
      29s  python3 tests/features_inputs.py
      18s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1178s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     264s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      32s  python3 tests/config_flow_steps.py
      85s  python3 tests/cycle_lane.py
      38s  python3 tests/structure.py
      31s  python3 tests/typing_ruler.py
      10s  python3 tests/manual_plan.py
       2s  python3 tests/solar_alignment.py
      15s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     150s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     526s  python3 tests/env_drift.py --all cf6702ac8918b9c536bd349428af251e595b3568
      86s  python3 tests/arch_score_head.py
      55s  python3 tests/validate.py
     122s  python3 tests/edge.py
     145s  python3 tests/backtest.py
     332s  python3 tests/boost_drift_replay.py
     328s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     126s  node tests/card.mjs
       6s  node tests/card_drift.mjs cf6702ac8918b9c536bd349428af251e595b3568
     919s  python3 tests/stress.py
     229s  python3 tests/harness_headers.py
    5347s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

TOKENS input_tokens=240 output_tokens=42846 cache_creation_input_tokens=146190 cache_read_input_tokens=4880438 turns=120
METER started=2026-12-16T13:53:03Z finished=2026-12-16T15:26:46Z wall_s=5623 logs_bytes=2856804 model=claude-haiku-5-5
