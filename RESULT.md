head=7c1032e2a2b6fdb0414b8ac71187b18366af133c
target=7c1032e2a2b6fdb0414b8ac71187b18366af133c
main=15612092bf12006db7b44b28a458e807f25312f0
merged-tree=a7527ffccbc4da725a712a663587fee80b728a35
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/actions/nightly-ha/action.yml changes the gate itself)
selftests rc=0 selftest_scope.py select -> 43 steps selected, 45 steps run (launch + 43 + unread), 0 failed; run in order via tools/ci/selftest_step.sh from governance.yml's instrument-self-tests steps, no strace
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Only failing item: tests/stress.py in run.sh's 'alone on the box' lane (747s): the sweep-cost check
  'the sweep as a whole costs what it has always cost, relative to this machine': 54.03x vs budget 52.44x (117.8 s solver CPU vs 2.2 s ref).
  1 of 123 STRESS CHECKS FAILED. The PR diff touches no solver code (nightly-ha action.yml, entities.py, typing_ruler.py, requirements-typing.txt, delivery 4250.md).
  Rerun of tests/stress.py alone on the same merged tree (PYTHONPATH=tests/hastub): ALL 123 STRESS CHECKS PASSED, sweep 49.45x (92.1 s CPU vs 1.9 s ref).
  Origin/main alone: 49.53x. Reads as a timing/env failure (CPU-bound check on a shared 4-core box), not a PR regression, but the gate rc stays 1 and is reported as it came.
  Everything else in run.sh passed (harness_headers ok). owed-reds rc=0 (printed only).

--- owed-reds ---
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
       0s  python3 tests/env_drift.py --claims-only dc0facbae733e874449a7733d8f349964c8c68a0
       6s  python3 tests/closure.py selftest
    1612s  python3 tests/features.py
     375s  python3 tests/features_plan.py
      44s  python3 tests/features_surface.py
      37s  python3 tests/features_inputs.py
      11s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       2s  python3 tests/features_cycle.py
    1312s  python3 tests/entities.py
      21s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     198s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      38s  python3 tests/config_flow_steps.py
      90s  python3 tests/cycle_lane.py
      41s  python3 tests/structure.py
      37s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
      10s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      16s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     149s  python3 tests/finite_boundary.py
      11s  python3 tests/layout.py
       5s  python3 tests/deployment_shape.py
     685s  python3 tests/env_drift.py --all dc0facbae733e874449a7733d8f349964c8c68a0
    2482s  python3 tests/arch_score.py
      70s  python3 tests/arch_score_head.py
      69s  python3 tests/validate.py
     128s  python3 tests/edge.py
     153s  python3 tests/backtest.py
     429s  python3 tests/boost_drift_replay.py
     276s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     181s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
      12s  node tests/card_drift.mjs dc0facbae733e874449a7733d8f349964c8c68a0
     747s  python3 tests/stress.py
     176s  python3 tests/harness_headers.py
    4950s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
