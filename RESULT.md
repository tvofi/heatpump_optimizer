head=377f8bb48493f0d7700929873ab788062cf2200f
target=377f8bb48493f0d7700929873ab788062cf2200f
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=57d0500a271a4ba6fde99179624fd2facfb35546
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 selftest_scope.py select -> MODE: SCOPED -- 46 step(s) run; ran those 46 gated steps plus the job's ungated ones (48 steps OK, none failed), in a scratch clone, untraced
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Only failing script: python3 tests/entities.py (944s). 4 of 3073 ENTITY CHECKS FAILED, one root cause:
tests/features.py has 106245 lines, above the 106244 that tests/features_frozen_budgets.json records (R11-OWNER-FEATURES-SPLIT freeze); 1 direct FAIL + 3 null controls reading the same live text.
Net the growth out, move the test to a seam script, or raise 'lines' through budget-raise-gate.

owed-reds (merge_train.py, print only): governance/policy-docs, governance/wave-script, hassfest/hassfest, pr-contract/pr-contract, tests/arch-instrument, tests/briefs, tests/browser, tests/closure-scope, tests/closures, tests/coverage, tests/coverage-ratchet, tests/fast (3.14), tests/mutation, tests/typing, validate/validate-hacs

--- tail of run.log ---
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only b14d6c1dea3bd80d12c8570f648e65fadc7b6403
       5s  python3 tests/closure.py selftest
    1118s  python3 tests/features.py
     192s  python3 tests/features_plan.py
      23s  python3 tests/features_surface.py
      24s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     944s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     156s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      23s  python3 tests/config_flow_steps.py
      50s  python3 tests/cycle_lane.py
      26s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     109s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     503s  python3 tests/env_drift.py --all b14d6c1dea3bd80d12c8570f648e65fadc7b6403
      65s  python3 tests/arch_score_head.py
      75s  python3 tests/validate.py
     105s  python3 tests/edge.py
     103s  python3 tests/backtest.py
     318s  python3 tests/boost_drift_replay.py
     176s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     123s  node tests/card.mjs
       6s  node tests/card_drift.mjs b14d6c1dea3bd80d12c8570f648e65fadc7b6403
     488s  python3 tests/stress.py
     147s  python3 tests/harness_headers.py
    3384s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
