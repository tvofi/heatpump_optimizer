head=eb3ab821b71cf4dd194a82c9d7a3e45ef57800ec
main=b35557330c0567cb26266b2c537c520adde32d4e
merged-tree=fa4cfb127d7941257a6b1e0302508abf1e254994
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tests/closure.py changes the gate itself, so every closure is suspect)
selftests rc=0 48 gated steps selected by selftest_scope.py select (+launch), all rc 0, run via governance.yml step bodies under tools/ci/selftest_step.sh
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Failing scripts (3): tests/env_drift.py --all (config_flow: 9 leaves moved vs merge-base 6ece58f6, 1 UNCLAIMED DRIFT; seeded house_flow_meter/return_temp/supply_temp entity leaves present on one side only), node tests/card_drift.mjs (~50 states DRIFT unclaimed, no_plan first; style/html text differs), tests/stress.py (1 of 123: summer/2z/space/wood-two-tank production calls 411322 vs 391720 = 1.050x over 1.05x allowance; thermal_model.py +9984, valve_store.py +9120, heat_price.py +389; may be load-sensitive: box was running 3 lanes plus self-tests). Note: the run went FULL because the diff touches tests/closure.py.
owed-reds (print only) rc=0:
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs

--- last 60 lines of run.log ---
  ok   a spinning child is killed at the CPU limit
  ok   an idle child past the wall cap reports 124
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
       5s  python3 tests/closure.py selftest
    1220s  python3 tests/features.py
     234s  python3 tests/features_plan.py
      35s  python3 tests/features_surface.py
      31s  python3 tests/features_inputs.py
       4s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1169s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     167s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      24s  python3 tests/config_flow_steps.py
      61s  python3 tests/cycle_lane.py
      27s  python3 tests/structure.py
      32s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     110s  python3 tests/finite_boundary.py
      10s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     474s  python3 tests/env_drift.py --all 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
    1943s  python3 tests/arch_score.py
      60s  python3 tests/arch_score_head.py
      32s  python3 tests/validate.py
      95s  python3 tests/edge.py
      96s  python3 tests/backtest.py
     312s  python3 tests/boost_drift_replay.py
     207s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     162s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       9s  node tests/card_drift.mjs 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
     498s  python3 tests/stress.py
     143s  python3 tests/harness_headers.py
    3823s  TOTAL (3 lane(s))

3 TEST SCRIPT(S) FAILED
