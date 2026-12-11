head=cae10994d559d79d11dffd9613bb206a30b2656d
target=cae10994d559d79d11dffd9613bb206a30b2656d
main=c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf
merged-tree=72c7b6c5058650003ea4dafa8b3a1f92482eb246
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=1 (selftest_scope select --base origin/main: SCOPED, 82 steps, all run via CI's selftest_step.sh wrapper without strace; 81 OK, regret-oracle FAILED with BrokenProcessPool under load alongside run.sh = env; rerun alone: rc=0 in 36s)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

## run.sh: tests/entities.py FAILED (4 of 3073 checks), all one cause (the rest of the run was ok):
  tests/features.py has 106246 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise lines through budget-raise-gate
  (surfaced by 4 checks: the freeze check and three null controls reading it)

## run.sh log tail (last 60)
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only b14d6c1dea3bd80d12c8570f648e65fadc7b6403
       6s  python3 tests/closure.py selftest
    1300s  python3 tests/features.py
     217s  python3 tests/features_plan.py
      27s  python3 tests/features_surface.py
      29s  python3 tests/features_inputs.py
       9s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1069s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     178s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      27s  python3 tests/config_flow_steps.py
      61s  python3 tests/cycle_lane.py
      33s  python3 tests/structure.py
      33s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      13s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     120s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     602s  python3 tests/env_drift.py --all b14d6c1dea3bd80d12c8570f648e65fadc7b6403
      83s  python3 tests/arch_score_head.py
      84s  python3 tests/validate.py
     120s  python3 tests/edge.py
     128s  python3 tests/backtest.py
     368s  python3 tests/boost_drift_replay.py
     201s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     134s  node tests/card.mjs
       6s  node tests/card_drift.mjs b14d6c1dea3bd80d12c8570f648e65fadc7b6403
     516s  python3 tests/stress.py
     152s  python3 tests/harness_headers.py
    3837s  TOTAL (3 lane(s))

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

## regret-oracle (first run) traceback tail
    yield _result_or_cancel(fs.pop())
          ~~~~~~~~~~~~~~~~~^^^^^^^^^^
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/_base.py", line 312, in _result_or_cancel
    return fut.result(timeout)
           ~~~~~~~~~~^^^^^^^^^
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/_base.py", line 454, in result
    return self.__get_result()
           ~~~~~~~~~~~~~~~~~^^
