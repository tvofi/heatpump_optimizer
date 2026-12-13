head=c330432a54109459ff6a9d16ee04c03f4b2eda9b
target=HEAD
main=f5c94d305a971694f941fb62f3e16fc38a76fc2e
merged-tree=2c39caae820db0e66c26ff9afa6d1ef84a110210
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 83 step(s) run (driver, selftest_step.sh per run: text of governance.yml instrument-self-tests steps for the 82 selected ids plus launch); prepr, open-pr, pr-args, beatd, update-pr failed at 0s in the first pass (bg pid files missing in my runner), rerun directly via selftest_step.sh --as: all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
note: run.sh FAILED on env_drift.py --all (committed fixture config_flow is STALE in the merged tree: 2 leaves differ, buffer_room_temp_entity present on one side only); standalone env_drift --all rc=1 reproduces it. Attribution to this PR vs main's merge not established.

== run.sh rc=1: last 60 lines of a-run.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only f5c94d305a971694f941fb62f3e16fc38a76fc2e
       4s  python3 tests/closure.py selftest
    1048s  python3 tests/features.py
     268s  python3 tests/features_plan.py
      53s  python3 tests/features_surface.py
      30s  python3 tests/features_inputs.py
      11s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1018s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     164s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      26s  python3 tests/config_flow_steps.py
      48s  python3 tests/cycle_lane.py
      25s  python3 tests/structure.py
      26s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       0s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     110s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     155s  python3 tests/env_drift.py --all f5c94d305a971694f941fb62f3e16fc38a76fc2e
      61s  python3 tests/arch_score_head.py
      27s  python3 tests/validate.py
      42s  python3 tests/edge.py
      80s  python3 tests/backtest.py
     248s  python3 tests/boost_drift_replay.py
     151s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     114s  node tests/card.mjs
       5s  node tests/card_drift.mjs f5c94d305a971694f941fb62f3e16fc38a76fc2e
     504s  python3 tests/stress.py
     149s  python3 tests/harness_headers.py
    3537s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

TOKENS input_tokens=124 output_tokens=34123 cache_creation_input_tokens=110193 cache_read_input_tokens=6346740 turns=55
METER started=2026-12-13T06:06:37Z finished=2026-12-13T07:52:26Z wall_s=6349 logs_bytes=3113489 model=claude-haiku-5-5
