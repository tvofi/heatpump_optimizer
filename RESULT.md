head=211b961299e10cf8beed1e722d907a4c325daa8d
target=HEAD
main=0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
merged-tree=d6ec631c3345eadd67b3f82f3b0e07760d3852b7
run.sh rc=1 MODE: SCOPED -- 39 script(s) run, 5 scoped out.
selftests rc=0 85 scripts run (replay-summary: RAN 85 FAILED 0; the scope step selected 83 by select, replay ran 85 incl. launch/scope)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=1
VERDICT: FAIL

NOTES
- run.sh FAILED: tests/doc_claims.py (1 of 478: issues.py:73 note_plan_breaches(entry: Any), #4476 untyped entry parameter; note_plan_breaches is added by this PR, absent on main, so the failure is the PR's).
- run.sh FAILED: tests/stress.py in the scoped run (1 of 133: solver CPU 72.44x vs 68.54x budget, a timing check). Alone re-run under gate_lock (stress_alone.log): ALL 133 STRESS CHECKS PASSED, rc=0.
- tests/harness_headers.py passed (255s); the harness-time-bound clause was not invoked.
- closure-no-copies rc=1: tests/validate.py defines ISSUES=[] (line 16), identical on main and not changed by this PR; a pre-existing finding, not PR-caused.
- Replay of 85 governance self-test steps: 0 failed (PREPR_SKIP_* unset for self-test steps per brief 3b; prepr/open-pr/update-pr were not run directly).

=== run.sh log (last 60 lines) ===

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
       5s  python3 tests/closure.py selftest
    1668s  python3 tests/features.py
    1001s  python3 tests/features_plan.py
      75s  python3 tests/features_surface.py
      45s  python3 tests/features_inputs.py
      38s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1464s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     308s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      48s  python3 tests/config_flow_steps.py
       5s  python3 tests/assistant.py
     183s  python3 tests/cycle_lane.py
      39s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
      10s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      14s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     151s  python3 tests/finite_boundary.py
      84s  python3 tests/class_ratchet.py
      11s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     609s  python3 tests/env_drift.py --all 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
     100s  python3 tests/arch_score_head.py
      57s  python3 tests/validate.py
     132s  python3 tests/edge.py
     157s  python3 tests/backtest.py
     428s  python3 tests/boost_drift_replay.py
     351s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
     227s  node tests/card.mjs
       7s  node tests/card_drift.mjs 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
    1148s  python3 tests/stress.py
     255s  python3 tests/harness_headers.py
    6610s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED

=== closure_nocopies log (last 60 lines) ===
COPY-CLAIMED: tests/validate.py defines 'ISSUES', which is production's plan_breach.ISSUES

1 test-file symbol(s) share a name with production.
A test must import the production symbol, not re-implement
it: an assertion against a copy fails when the copy changes,
not when production does. See tests/README.md -- 'import the
real thing'.

TOKENS input_tokens=362 output_tokens=80667 cache_creation_input_tokens=291179 cache_read_input_tokens=16121783 turns=181
METER started=2026-12-23T14:22:03Z finished=2026-12-23T17:07:30Z wall_s=9927 logs_bytes=3046922 model=claude-haiku-5-5
