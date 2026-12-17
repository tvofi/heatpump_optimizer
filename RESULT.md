head=f64f38426d683de67fdd86ce191174ed34aec5de
target=f64f38426d683de67fdd86ce191174ed34aec5de
main=870a610b01925eacfc0f9cba97b60791ba08c83c
merged-tree=61b01b56136b0c9763b012e3e31dae35162bd195
run.sh rc=1 MODE: SCOPED -- 39 script(s) run, 3 scoped out.
selftests rc=0 83 selected steps (replayed per governance.yml; 78 passed first pass; the 5 detached slow tests prepr, open-pr, pr-args, beatd, update-pr failed first only because my replay skipped the scope step so launch started nothing, and passed rc 0 on the corrected re-run with scope+launch+waiters+unread)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

Failed scripts in run.sh: tests/features.py (1 of 6489 checks; FAIL 'every raised exception key exists in strings.json and every translation', 999s), tests/typing_ruler.py (recorded 0 errors, measured 2: assistant_flow.py 1, services.py 1; by_code arg-type +1, typeddict-unknown-key +1), tests/harness_headers.py (1 of 112: 'the executed harnesses leave their committed output byte-identical' -- dev/audit/rounds/round4/D6/claims.json and claims.md rewritten by the harness).
harness_headers alone-run (nothing else running, under gate lock, PYTHONPATH=tests/hastub): rc=1, the same single FAIL. stress.py did not fail.

## last 60 lines of run.log
1 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 870a610b01925eacfc0f9cba97b60791ba08c83c
       4s  python3 tests/closure.py selftest
     999s  python3 tests/features.py
     670s  python3 tests/features_plan.py
      36s  python3 tests/features_surface.py
      22s  python3 tests/features_inputs.py
      15s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
     945s  python3 tests/entities.py
      11s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     177s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      21s  python3 tests/config_flow_steps.py
       2s  python3 tests/assistant.py
      50s  python3 tests/cycle_lane.py
      23s  python3 tests/structure.py
      19s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       8s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      94s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     320s  python3 tests/env_drift.py --all 870a610b01925eacfc0f9cba97b60791ba08c83c
    1207s  python3 tests/arch_score.py
      49s  python3 tests/arch_score_head.py
      32s  python3 tests/validate.py
      63s  python3 tests/edge.py
      80s  python3 tests/backtest.py
     257s  python3 tests/boost_drift_replay.py
     254s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     120s  node tests/card.mjs
       6s  node tests/card_drift.mjs 870a610b01925eacfc0f9cba97b60791ba08c83c
     486s  python3 tests/stress.py
     125s  python3 tests/harness_headers.py
    3730s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

3 TEST SCRIPT(S) FAILED

## harness_headers alone-run, last 15 lines
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
  ok   an idle child past the CPU limit is not killed by it
  ok   a spinning child is killed at the CPU limit
  ok   an idle child past the wall cap reports 124
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

1 of 112 HARNESS HEADER CHECKS FAILED

## typing_ruler
  ok   homeassistant-stubs is pinned at 2026.9.3
  ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==1.18.1.1, threadpoolctl==3.8.0, voluptuous==0.16.0]
  ok   every third-party requirement is installed
  ok   mypy exited 0 or 1 (clean, or errors found)
  ok   production-only by construction: every error line is under custom_components/heatpump_optimizer/

########## errors by module (reported, not ratcheted) ##########
  assistant_flow.py                   1
  services.py                         1
  FAIL errors did not grow  [recorded 0, measured 2 (+2)]
  FAIL by_code[arg-type] did not grow  [recorded 0, measured 1 (+1)]
  FAIL by_code[typeddict-unknown-key] did not grow  [recorded 0, measured 1 (+1)]
  ok   type_ignores did not grow

3 of 11 typing-ruler checks FAILED
  FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]

1 of 12 typing-ruler source checks FAILED
>>> FAILED: python3 tests/typing_ruler.py
TOKENS input_tokens=193 output_tokens=26737 cache_creation_input_tokens=134768 cache_read_input_tokens=5230676 turns=99
METER started=2026-12-17T03:25:35Z finished=2026-12-17T04:55:15Z wall_s=5380 logs_bytes=2947159 model=claude-sonnet-5-5
