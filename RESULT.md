head=34d04081de0b7742f500926df6c9cb9ed73ddbd6
target=34d04081de0b7742f500926df6c9cb9ed73ddbd6
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=a5a45cf704ac52a9ae0d2ae4b5254cd8c8e4e6fe
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 selftest_scope.py select --base main: SCOPED, 82 step(s) selected; ran launch + 82 gated steps + the unread-status step (84 steps), 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Merge: origin/main already contained in the PR head (merge was 'Already up to date'), so merged tree == PR tree.
Only failing script: tests/stress.py (1 of 123 stress checks). It is a machine-relative CPU-budget check, over by 0.5%:
  FAIL the sweep as a whole costs what it has always cost, relative to this machine [89.9 s of solver CPU vs 1.7 s of reference CPU = 52.70x, over the 52.44x budget]
Same section: worst scenario 195.8x vs per-scenario budget 268x; solver work 0 re-planned/0 new/0 dropped vs baseline; median whole-solve CPU 0.987x. This looks like timing noise on a slow shared box, not a regression, but it is not re-run or bent here.
Gate note: GATE_SCOPE=auto selected MODE: FULL, so the 4431 s run covered every script; all others passed.
Selftests were run by a local emulation of governance.yml's instrument-self-tests job (launch step, each selected step via tools/ci/selftest_step.sh, no tracing).

owed-reds (print only, rc=0):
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

--- last 60 lines of tests/run.sh log ---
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
       1s  python3 tests/env_drift.py --claims-only 3fe682eb283976047bcb9c9900f2a87886bb389a
       6s  python3 tests/closure.py selftest
    1446s  python3 tests/features.py
     296s  python3 tests/features_plan.py
      46s  python3 tests/features_surface.py
      42s  python3 tests/features_inputs.py
       5s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1338s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     194s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      26s  python3 tests/config_flow_steps.py
      59s  python3 tests/cycle_lane.py
      31s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     118s  python3 tests/finite_boundary.py
      10s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     590s  python3 tests/env_drift.py --all 3fe682eb283976047bcb9c9900f2a87886bb389a
    2400s  python3 tests/arch_score.py
      67s  python3 tests/arch_score_head.py
      72s  python3 tests/validate.py
     120s  python3 tests/edge.py
     131s  python3 tests/backtest.py
     377s  python3 tests/boost_drift_replay.py
     252s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     169s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       9s  node tests/card_drift.mjs 3fe682eb283976047bcb9c9900f2a87886bb389a
     568s  python3 tests/stress.py
     168s  python3 tests/harness_headers.py
    4431s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
