head=7147ae744e5e37c992c9db0d6b70fe5ecf8934c4
target=7147ae744e5e37c992c9db0d6b70fe5ecf8934c4
main=5d70fc9773fd0db5c7846595ab011c00f88266eb
merged-tree=b84a684778fe31022f7d29e3d001b310bcaa04e9
run.sh rc=1 MODE: (no MODE line printed in run.log; GATE_SCOPE=auto; 1 TEST SCRIPT(S) FAILED: tests/harness_headers.py, 12 of 112 header checks failed)
selftests rc=0 MODE: SCOPED -- 45 step(s) run (launch first). First replay missed the scope step's selftest-scope.txt so prepr/open-pr/pr-args/beatd/update-pr failed at 0s on missing bg files (replay fault); replayed launch+those five with the file in place: all rc 0. All other 40 steps rc 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
stress: passed in run.sh alone-on-the-box phase (no FAIL). A separate manual re-run of harness_headers.py by me lacked PYTHONPATH tests/hastub and died on 'No module named homeassistant' (my fault, ignore); the run.sh result stands, not re-run under run.sh's interpreter.
VERDICT: FAIL
NOTE: harness_headers failures in run.sh: a3 checks (roster 1 registered vs 84, orjson, finite, device_class, constructor_defaults), a4,a5,a6,a8,a9,a10,a11-13,a16 and round4 D6/claims.py (AttributeError: re.search for 'one of\s+the (\d+) assignable' in docs/configuration.md returned None; this PR's diff changes docs/configuration.md 'the 21 assignable configuration keys' to 'assignable configuration keys' with no count: likely PR-caused). The a3 cluster (HA entry setup registering 1 entity) not triaged; may be environment.
--- last 60 lines of run.log ---
12 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 3efca419f5cf325ea99f6190ce0aa23aa48b92f3
       5s  python3 tests/closure.py selftest
    1011s  python3 tests/features.py
     692s  python3 tests/features_plan.py
      46s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
      16s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1003s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     213s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      26s  python3 tests/config_flow_steps.py
       2s  python3 tests/assistant.py
      60s  python3 tests/cycle_lane.py
      26s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     107s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     350s  python3 tests/env_drift.py --all 3efca419f5cf325ea99f6190ce0aa23aa48b92f3
      59s  python3 tests/arch_score_head.py
     316s  python3 tests/boost_drift_replay.py
       2s  python3 tests/plan_view.py
     113s  node tests/card.mjs
       5s  node tests/card_drift.mjs 3efca419f5cf325ea99f6190ce0aa23aa48b92f3
     588s  python3 tests/stress.py
     142s  python3 tests/harness_headers.py
    4035s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
TOKENS input_tokens=191 output_tokens=42359 cache_creation_input_tokens=274759 cache_read_input_tokens=7047866 turns=99
METER started=2026-12-17T00:24:09Z finished=2026-12-17T01:43:21Z wall_s=4752 logs_bytes=2564481 model=claude-sonnet-5-5
