head=a69dad5dbb24d62ac25b0b80ba7173879b552182
target=a69dad5dbb24d62ac25b0b80ba7173879b552182
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=6153022e572c2cfd879885e51b8f7bd56686dae4
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 82 gated steps selected by selftest_scope.py select --base origin/main, run untraced one by one in workflow order (plus launch); all rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Only failing script: tests/entities.py (4 of 3073 entity checks), all four the same cause:
tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records.
Inherited, not caused by this PR: at origin/main (fdb191b0) features.py is already 106245 lines against the same 106244 budget, and the PR's three-dot diff touches neither file. Fails identically on main.
(hb:positive_control FAIL lines in the log are sampler retries inside entities.py, py-spy timeouts under load; not among the 4 counted failures.)
owed-reds (print only, rc 0): arch-score, budget-raise-gate, codeql x3, gate, governance env-matrix/policy-docs/wave-script, hassfest, pr-contract, tests arch-instrument/briefs/browser/closure-scope/closures/coverage/coverage-ratchet/fast/mutation/typing, validate-hacs

---- last 60 lines of run.sh log (rc 1) ----
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only faedc1c7cf8d660f5900faee71f22c4015e18f80
       6s  python3 tests/closure.py selftest
    1196s  python3 tests/features.py
     259s  python3 tests/features_plan.py
      21s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     981s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     168s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      24s  python3 tests/config_flow_steps.py
      56s  python3 tests/cycle_lane.py
      30s  python3 tests/structure.py
      29s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     114s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     580s  python3 tests/env_drift.py --all faedc1c7cf8d660f5900faee71f22c4015e18f80
      71s  python3 tests/arch_score_head.py
      55s  python3 tests/validate.py
     120s  python3 tests/edge.py
     132s  python3 tests/backtest.py
     345s  python3 tests/boost_drift_replay.py
     175s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     119s  node tests/card.mjs
       6s  node tests/card_drift.mjs faedc1c7cf8d660f5900faee71f22c4015e18f80
     496s  python3 tests/stress.py
     159s  python3 tests/harness_headers.py
    3629s  TOTAL (3 lane(s))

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
