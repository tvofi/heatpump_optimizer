head=2e068d4f103b67825aac8e2896bdbf0c0e917f5e
target=2e068d4f103b67825aac8e2896bdbf0c0e917f5e
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=9f46427663f7718c5dc801df2d79cf9e234ecfde
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 all 82 scripts that tools/ci/selftest_scope.py select --base origin/main chose (MODE: SCOPED -- 82 step(s) run), plus launch and unread, run via a step runner over governance.yml's instrument-self-tests steps
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

main is already contained in the PR head (git merge: Already up to date), so merged tree == PR tree.
Only failing script: tests/entities.py (4 of 3073 ENTITY CHECKS FAILED), all one cause. The freeze check:
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
(the 3 'null control' FAIL lines share that cause: tests/features.py has 106245 lines, tests/features_frozen_budgets.json records 106244)

owed-reds (print only, tail 20):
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

last 60 lines of run.log:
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
       0s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only fdb191b008458b883db67c305ad4d21565e58e38
       6s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1064s  /opt/hpo/venv-ci/bin/python3 tests/features.py
     190s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      26s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      26s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
       9s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
    1033s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      14s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     145s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      21s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
      48s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      24s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      22s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/ha_contract.py
       6s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/open_meteo.py
       0s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      10s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     104s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
       8s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     444s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all fdb191b008458b883db67c305ad4d21565e58e38
    1644s  /opt/hpo/venv-ci/bin/python3 tests/arch_score.py
      55s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
      51s  /opt/hpo/venv-ci/bin/python3 tests/validate.py
      95s  /opt/hpo/venv-ci/bin/python3 tests/edge.py
      91s  /opt/hpo/venv-ci/bin/python3 tests/backtest.py
     279s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
     184s  /opt/hpo/venv-ci/bin/python3 tests/optimality.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
       0s  /opt/hpo/venv-ci/bin/python3 tests/frontend.py
     137s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       6s  node tests/card_drift.mjs fdb191b008458b883db67c305ad4d21565e58e38
     451s  /opt/hpo/venv-ci/bin/python3 tests/stress.py
     125s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    3344s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
