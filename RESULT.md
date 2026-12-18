head=a2d5603c2a1131100058c4c58fc5b5727870918c
target=a2d5603c2a1131100058c4c58fc5b5727870918c
main=edecd2c82e02044f1836a99e06e00ba6779c11cf
merged-tree=659ee449d86189ee1492b610646f64274096a5dc
run.sh rc=1 MODE: SCOPED -- 39 script(s) run, 3 scoped out.
selftests rc=0 84 selected steps run (launch first, then every step selftest_scope.py select chose [MODE: SCOPED -- 83 step(s) run], then unread); all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

Failing scripts in run.sh: tests/stress.py, tests/harness_headers.py (run.sh's own alone-on-the-box phase; 2 TEST SCRIPT(S) FAILED).
Alone re-run stress.py (nothing else running, gate lease held, PYTHONPATH=tests/hastub as run.sh sets): rc=1
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [99.3 s of solver CPU vs 1.4 s of reference CPU = 68.99x, over the 68.54x budget]
1 of 123 STRESS CHECKS FAILED
Alone re-run harness_headers.py (after git checkout of the gate-rewritten dev/audit/rounds/round4/D6/ in the merged worktree): rc=1
  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
1 of 112 HARNESS HEADER CHECKS FAILED
(first alone attempt of both, without hastub on PYTHONPATH, was my replay's fault: no homeassistant module; discarded)

== last 60 lines of run.log ==
1 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only edecd2c82e02044f1836a99e06e00ba6779c11cf
       5s  python3 tests/closure.py selftest
    1096s  python3 tests/features.py
     735s  python3 tests/features_plan.py
      44s  python3 tests/features_surface.py
      25s  python3 tests/features_inputs.py
      24s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1024s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     205s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      29s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      64s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      22s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     108s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     349s  python3 tests/env_drift.py --all edecd2c82e02044f1836a99e06e00ba6779c11cf
      70s  python3 tests/arch_score_head.py
      38s  python3 tests/validate.py
      53s  python3 tests/edge.py
      83s  python3 tests/backtest.py
     300s  python3 tests/boost_drift_replay.py
     271s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     128s  node tests/card.mjs
       5s  node tests/card_drift.mjs edecd2c82e02044f1836a99e06e00ba6779c11cf
     651s  python3 tests/stress.py
     155s  python3 tests/harness_headers.py
    4270s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED
== last 20 lines of stress alone log ==
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

1 of 123 STRESS CHECKS FAILED
== last 20 lines of harness_headers alone log ==
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py header names at least one EXPECTED RESULT
  dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=8.9s of the 60s bound
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py costs at most 50% of its CPU bound
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header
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
TOKENS input_tokens=102 output_tokens=16900 cache_creation_input_tokens=92426 cache_read_input_tokens=3931527 turns=52
METER started=2026-12-18T03:03:55Z finished=2026-12-18T04:36:39Z wall_s=5564 logs_bytes=3017085 model=claude-sonnet-5-5
