head=fd055376df5d5cb4ea95c8de8e7c69d6ea07f7de
target=HEAD
main=533daacf8a3c4668b9528e307af9f89eebcd032b
merged-tree=cab254002018e671e0fd2c03ffb8df4199ce003f
run.sh rc=1 MODE: SCOPED -- 41 script(s) run, 2 scoped out.
selftests rc=0 83 step(s) selected by selftest_scope.py select; 84 step(s) run in the replay, plus pin-rule re-run alone (pass 2) rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Notes
- Gate failure: tests/doc_claims.py, comment ratchet: tests/features_model.py gains one sentence over 40 words (long units 0 -> 1; scope total 2255 -> 2256). The script's planted solve-failure traceback is expected output; the verdict is its rc=1 (doc_claims.rc).
- Self-test replay: first pass skipped steps whose if: used always() (evaluator gap); pin-rule re-run alone rc=0. figure-check and figure-census are not in the selected set, so they did not run.
- run.sh: two 'bash ./tests/run.sh' processes were live for the 17:20 run (22867, 23164); run.log shows one MODE line and one run of each script. Origin of the second process not verified. An earlier 16:52 run was killed by PID before the 17:20 relaunch.
- The run's own stress.py ran alone (ok, 592s) inside run.sh.

## run.sh last 60 lines (rc=1)
ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 533daacf8a3c4668b9528e307af9f89eebcd032b
       4s  python3 tests/closure.py selftest
     885s  python3 tests/features.py
     619s  python3 tests/features_plan.py
      50s  python3 tests/features_surface.py
      30s  python3 tests/features_inputs.py
      22s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1050s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     189s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      30s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      55s  python3 tests/cycle_lane.py
      27s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       7s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     103s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     140s  python3 tests/env_drift.py --all 533daacf8a3c4668b9528e307af9f89eebcd032b
      64s  python3 tests/arch_score_head.py
      30s  python3 tests/validate.py
      40s  python3 tests/edge.py
      68s  python3 tests/backtest.py
     210s  python3 tests/boost_drift_replay.py
     212s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     103s  node tests/card.mjs
       5s  node tests/card_drift.mjs 533daacf8a3c4668b9528e307af9f89eebcd032b
     592s  python3 tests/stress.py
     132s  python3 tests/harness_headers.py
    3864s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

## doc_claims.py last 60 lines (rc=1)
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
Heat-curve entity number.curve_offset is unavailable: not written
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
  ok   the null-control row: a plan is published on every install --installs prints
No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
No weather forecast available — using current conditions. Predictive optimization will be limited.
Optimization failed: planted solve failure
Traceback (most recent call last):
  File "/root/ciproxy-wt/custom_components/heatpump_optimizer/coordinator.py", line 6328, in async_run_optimization
    record = self._solve_record(solve_now, horizon)
  File "/root/ciproxy-wt/tests/doc_claims.py", line 5977, in <lambda>
    coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
                                          ~~~~~~~~~~~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/root/ciproxy-wt/tests/doc_claims.py", line 5977, in <genexpr>
    coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
RuntimeError: planted solve failure
  ok   the observable reads false when the solve raises (its null control)
  ok   every options-field gate is a row's or a declared not-user-facing one
  ok   a new gated field no row names is red (null control)
  ok   every row's gate is still referenced in its owning module
  ok   a gate its module no longer references is red (null control)
  ok   enumerate.py --self-test --production: the d12-installs arms, which the bare --self-test leaves out because they import the integration

1 of 476 checks FAILED

METER started=2026-12-20T16:50:10Z finished=2026-12-20T18:44:24Z wall_s=6854 logs_bytes=3151695 model=claude-haiku-5-5
