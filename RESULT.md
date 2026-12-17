head=cdf0e4c493e1ebd9a0dab1d77883cac97c64e041
target=cdf0e4c493e1ebd9a0dab1d77883cac97c64e041
main=173db73555bcffc771bffa235a073468fe63deec
merged-tree=9fdc54d905d73afa80afa4f51f736fdb2cca2733
run.sh rc=1 MODE: SCOPED -- 28 script(s) run, 14 scoped out.
selftests rc=0 83 steps selected by tools/ci/selftest_scope.py (SCOPED -- 83 step(s) run) plus launch/unread, replayed from governance.yml; regret-oracle first failed rc=127 in my replay only (its PY env was an unresolved setup-python expression); re-run with PY unset: rc=0, 64 arms
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
merge_train owed-reds rc=0 (print only)
VERDICT: FAIL

Failing script: tests/doc_claims.py (1 of 473 checks):
  FAIL every declared width and height equals the PNG header  [docs/index.html: img/card/advisor-light.png declares 1056x716, file is 1056x730]
stress.py was scoped out of this gate, so no alone-run applied. Other FAIL lines in run.log are expected negative-control output of passing scripts.

--- last 60 lines of run.log ---

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 870a610b01925eacfc0f9cba97b60791ba08c83c
       5s  python3 tests/closure.py selftest
    1367s  python3 tests/features.py
    1013s  python3 tests/features_plan.py
      61s  python3 tests/features_surface.py
      37s  python3 tests/features_inputs.py
      23s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1209s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     250s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
      32s  python3 tests/config_flow_steps.py
       2s  python3 tests/assistant.py
      30s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/debug_collect.py
     125s  python3 tests/finite_boundary.py
      10s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     509s  python3 tests/env_drift.py --all 870a610b01925eacfc0f9cba97b60791ba08c83c
      70s  python3 tests/arch_score_head.py
     410s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
     152s  node tests/card.mjs
       6s  node tests/card_drift.mjs 870a610b01925eacfc0f9cba97b60791ba08c83c
     203s  python3 tests/harness_headers.py
    4429s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 129 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 128 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 127 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 58 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 133 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

TOKENS input_tokens=199 output_tokens=33816 cache_creation_input_tokens=168729 cache_read_input_tokens=7706296 turns=102
METER started=2026-12-17T07:47:03Z finished=2026-12-17T09:05:27Z wall_s=4704 logs_bytes=5613204 model=claude-sonnet-5-5
