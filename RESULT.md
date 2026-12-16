head=02b7d465b2b353bb670ad36b5d984cd7170a4933
target=02b7d465b2b353bb670ad36b5d984cd7170a4933
main=9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
merged-tree=0114340cdbb04e60d0a864d478d050be2658b6d0
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 83 selected steps of 134 (selftest_scope select --base origin/main: MODE: SCOPED -- 83 step(s) run) incl. launch+unread; the five detached waiters (prepr open-pr pr-args beatd update-pr) rc=1 in the first replay only because my replay skipped the scope step (no selftest-scope.txt, so launch started nothing); re-run with it: all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Reason: run.sh rc=1; its single red is tests/stress.py (593s): 'FAIL its report costs less than one reference solve [report 27.3 ms vs reference solve 23.8 ms]' (1 of 123 stress checks). stress.py is a timing check meant to run alone; my replay of the five detached self-tests overlapped it (16:45-16:55), so the red is plausibly contention from this seat. Re-run of 'python3 tests/stress.py' alone afterwards (PYTHONPATH=tests/hastub, venv-ci python3): rc=0, ALL 123 STRESS CHECKS PASSED. The verdict stays FAIL because run.sh itself was not green; the rerun is evidence for the orchestrator, not a substitute for the gate.
owed-reds (print only): tests / coverage-ratchet; tests / fast (3.14); tests / mutation; tests / typing; validate / validate-hacs

--- last 60 lines of run.log ---
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
       6s  python3 tests/closure.py selftest
    1128s  python3 tests/features.py
     633s  python3 tests/features_plan.py
      53s  python3 tests/features_surface.py
      29s  python3 tests/features_inputs.py
      17s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1028s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     179s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      25s  python3 tests/config_flow_steps.py
      58s  python3 tests/cycle_lane.py
      23s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
      97s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     404s  python3 tests/env_drift.py --all 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
    1584s  python3 tests/arch_score.py
      59s  python3 tests/arch_score_head.py
      62s  python3 tests/validate.py
      80s  python3 tests/edge.py
      79s  python3 tests/backtest.py
     237s  python3 tests/boost_drift_replay.py
     311s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     148s  node tests/card.mjs
       7s  node tests/card_drift.mjs 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
     593s  python3 tests/stress.py
     130s  python3 tests/harness_headers.py
    4071s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
TOKENS input_tokens=232 output_tokens=45112 cache_creation_input_tokens=282803 cache_read_input_tokens=10074157 turns=121
METER started=2026-12-16T15:47:38Z finished=2026-12-16T17:20:31Z wall_s=5573 logs_bytes=2907706 model=claude-sonnet-5-5
