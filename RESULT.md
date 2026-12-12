head=9e752a42fd8e5f8cb4219ed151d91ea761d1e42c
target=9e752a42fd8e5f8cb4219ed151d91ea761d1e42c
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=c828dc69d79b6c34c64e2e2d0fdb55ad328049fe
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 selftest_scope select --base origin/main gave MODE: FULL (gate file tools/ci/selftest_closures.json changed); all 133 gated steps/self-tests run (5 detached + 128 inline), 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

NOTE (seat's own contamination, not a finding on the PR): the single failure is tests/stress.py, check 'the sweep as a whole costs what it has always cost, relative to this machine': 52.72x against a 52.44x budget (1 of 123 stress checks). It ran in run.sh's 'alone on the box' lane while this seat was running the instrument self-tests concurrently on a 4-core box (load ~6), so the lane was not alone. Re-run of tests/stress.py alone afterwards (same merged tree, PYTHONPATH=tests/hastub, under the gate slot lease): rc=0, ALL 123 STRESS CHECKS PASSED. All other run.sh scripts passed (the only FAILED line is stress.py). A clean full run.sh was not repeated (~85 min). owed-reds printed rc=0, for the record.

run.sh failing lines:
98:  [14:09:15] FAILED python3 tests/stress.py (758s)
21184:1 of 123 STRESS CHECKS FAILED
21185:>>> FAILED: python3 tests/stress.py
21361:1 TEST SCRIPT(S) FAILED

last 60 lines of run.sh log:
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
    1576s  python3 tests/features.py
     448s  python3 tests/features_plan.py
      42s  python3 tests/features_surface.py
      40s  python3 tests/features_inputs.py
      11s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1221s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     208s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      29s  python3 tests/config_flow_steps.py
      64s  python3 tests/cycle_lane.py
      33s  python3 tests/structure.py
      32s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       9s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       2s  python3 tests/solar_alignment.py
      13s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     144s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     461s  python3 tests/env_drift.py --all dc0facbae733e874449a7733d8f349964c8c68a0
    2126s  python3 tests/arch_score.py
      71s  python3 tests/arch_score_head.py
      38s  python3 tests/validate.py
      58s  python3 tests/edge.py
     101s  python3 tests/backtest.py
     335s  python3 tests/boost_drift_replay.py
     313s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     166s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       9s  node tests/card_drift.mjs dc0facbae733e874449a7733d8f349964c8c68a0
     758s  python3 tests/stress.py
     203s  python3 tests/harness_headers.py
    4877s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

stress.py FAIL line (first run):
21149:  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [110.9 s of solver CPU vs 2.1 s of reference CPU = 52.72x, over the 52.44x budget]

owed-reds output:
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
