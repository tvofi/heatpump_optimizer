head=4768343c9aff7cee83f3c1ae8984615557d011c9
main=6ece58f66ebfe19fca2fc3d76ff3616821c59c79
merged-tree=e9466b838317a221804f1c4d9e1bce192082a382
run.sh rc=1 MODE: SCOPED -- 37 script(s) run, 3 scoped out. (only failure: python3 tests/entities.py, 1 of 2940 entity checks)
selftests rc=0 81 selected steps (selftest_scope.py select --base 6ece58f6) plus the five detached self-tests and the bg_unread check, all rc=0; MODE: SCOPED -- 81 step(s) run
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds rc=0 (print-only):
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs

## run.sh failure: tests/entities.py (merged worktree; origin/main had no new commits so merge was a no-op)
FAIL the template arm turns the acceptance red on a template that fails its own contract (and the real template keeps it green) [a template missing '## Forward-carry' -> acceptance rc=1 (must be 1); the real template -> rc=1 (must be 0). ... #1195 (D11-05)]
Not classified as env or PR-caused: not re-run on main.

### last 60 lines of run.log
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
       5s  python3 tests/closure.py selftest
    1006s  python3 tests/features.py
     125s  python3 tests/features_plan.py
      25s  python3 tests/features_surface.py
      23s  python3 tests/features_inputs.py
       3s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
     869s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     147s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      18s  python3 tests/config_flow_steps.py
      43s  python3 tests/cycle_lane.py
      22s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       6s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       8s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
      98s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     447s  python3 tests/env_drift.py --all 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
      52s  python3 tests/arch_score_head.py
      30s  python3 tests/validate.py
      86s  python3 tests/edge.py
      93s  python3 tests/backtest.py
     285s  python3 tests/boost_drift_replay.py
     146s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     104s  node tests/card.mjs
       5s  node tests/card_drift.mjs 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
     413s  python3 tests/stress.py
     128s  python3 tests/harness_headers.py
    2995s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
