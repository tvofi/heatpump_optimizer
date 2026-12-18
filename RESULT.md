head=3c37b3d742970d05c1f11810108aad90e8efc71b
target=3c37b3d742970d05c1f11810108aad90e8efc71b
main=99d5cea938fce3eb7836ee9f6c272274def7d642
merged-tree=417add29db5374e254db89cfdba954df803ac8e0
run.sh rc=1 MODE: SCOPED -- 31 script(s) run, 11 scoped out
selftests rc=0 the 83 steps selftest_scope.py selected, launch first (run in two segments: a container restart killed the first replay after 62 steps, all rc 0; the remainder incl. waiters and unread then ran, rc 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

FAIL: tests/doc_claims.py, 1 of 473 checks FAILED (merging origin/main was a no-op; the branch sits on main's tip):
FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE tests/entities.py: long units 405 -> 406; new: "R11-OWNER-COMFORT-HOLIDAY-BAND: a holiday pair is a setback below the everyday minimum, so ..."]
The comment is introduced by this PR (absent on origin/main; 2 occurrences at HEAD in tests/entities.py). Other FAIL-looking lines in run.log are the expected output of passing negative-control self-tests. merge_train owed-reds listed: tests/coverage-ratchet, fast (3.14), mutation, typing, validate-hacs.

--- run.sh log, last 60 lines ---

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 99d5cea938fce3eb7836ee9f6c272274def7d642
       6s  python3 tests/closure.py selftest
    1141s  python3 tests/features.py
     794s  python3 tests/features_plan.py
      48s  python3 tests/features_surface.py
      27s  python3 tests/features_inputs.py
      17s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1108s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     213s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      30s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      66s  python3 tests/cycle_lane.py
      30s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     110s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     495s  python3 tests/env_drift.py --all 99d5cea938fce3eb7836ee9f6c272274def7d642
      65s  python3 tests/arch_score_head.py
     333s  python3 tests/boost_drift_replay.py
       1s  python3 tests/plan_view.py
     134s  node tests/card.mjs
       6s  node tests/card_drift.mjs 99d5cea938fce3eb7836ee9f6c272274def7d642
     158s  python3 tests/harness_headers.py
    3826s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 58 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
TOKENS input_tokens=157 output_tokens=33666 cache_creation_input_tokens=174304 cache_read_input_tokens=3609108 turns=79
METER started=2026-12-17T23:20:14Z finished=2026-12-18T01:10:28Z wall_s=6614 logs_bytes=2856836 model=claude-sonnet-5-5
