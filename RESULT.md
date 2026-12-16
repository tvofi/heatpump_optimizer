head=8b0074235a1d85787da39a8371efdfc1d0cf4bac
target=HEAD
main=9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
merged-tree=a245df12fa76dd335972e892fa3ef282e40ae602
run.sh rc=1 MODE: SCOPED -- 39 script(s) run, 2 scoped out.
selftests rc=0 (replay 1: 5 waiters rc=1 from a replay fault, scope file missing; replay 2 with the scope file: 7 ran, 0 failed; scripts: launch prepr open-pr pr-args beatd update-pr unread, plus the 78 other selected steps of replay 1 all rc=0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## run.sh failures (tests/entities.py 3 of 3109 checks: R11 N-confounded-learner barrier; tests/stress.py 1 of 123: CPU 69.19x vs 68.54x budget, run while the self-test replay also ran on the box)
## last 60 lines of run.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
       6s  python3 tests/closure.py selftest
    1496s  python3 tests/features.py
     724s  python3 tests/features_plan.py
      68s  python3 tests/features_surface.py
      38s  python3 tests/features_inputs.py
      22s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1329s  python3 tests/entities.py
      20s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     237s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      40s  python3 tests/config_flow_steps.py
      82s  python3 tests/cycle_lane.py
      33s  python3 tests/structure.py
      29s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
      10s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     133s  python3 tests/finite_boundary.py
      11s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     542s  python3 tests/env_drift.py --all 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
      88s  python3 tests/arch_score_head.py
      81s  python3 tests/validate.py
     121s  python3 tests/edge.py
     133s  python3 tests/backtest.py
     341s  python3 tests/boost_drift_replay.py
     377s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     166s  node tests/card.mjs
       7s  node tests/card_drift.mjs 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
     903s  python3 tests/stress.py
     185s  python3 tests/harness_headers.py
    5396s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED
## last 60 lines of st/st-prepr.log (replay 1 failure, replay fault)
cat: /tmp/tmp.goinD0fb26/bg/prepr.pid: No such file or directory
cat: /tmp/tmp.goinD0fb26/bg/prepr.log: No such file or directory
TOKENS input_tokens=66 output_tokens=18581 cache_creation_input_tokens=132518 cache_read_input_tokens=2888624 turns=33
METER started=2026-12-16T14:09:50Z finished=2026-12-16T16:06:10Z wall_s=6980 logs_bytes=2896576 model=withheld
