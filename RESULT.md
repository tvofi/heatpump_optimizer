head=ea38194d4fd18fb3a171143bbc639c141f1f2339
main=6ece58f66ebfe19fca2fc3d76ff3616821c59c79
merged-tree=a723a1fb230131e884600342fd340cc5480865d0
run.sh rc=1 MODE: SCOPED -- 34 script(s) run, 6 scoped out.
selftests rc=0 81 steps selected by selftest_scope.py select (SCOPED -- 81 step(s) run); all rc 0 (the 5 detached ones, prepr/beatd/open-pr/pr-args/update-pr, rerun after a seat-runner error, rc 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

Cause: tests/entities.py FAILED (4 of 2940 entity checks): tests/features.py has 106386 lines, above the 106383 recorded in tests/features_frozen_budgets.json (3 over) -- 'tests/features.py keeps the freeze' plus three null controls that read the same count. Note: merge of origin/main was a no-op (main already in the PR); merge-base == main.

--- run.sh log, last 60 lines ---
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
       5s  python3 tests/closure.py selftest
    1265s  python3 tests/features.py
     150s  python3 tests/features_plan.py
      29s  python3 tests/features_surface.py
      25s  python3 tests/features_inputs.py
       3s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
     914s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     162s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      24s  python3 tests/config_flow_steps.py
      52s  python3 tests/cycle_lane.py
      25s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     107s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     523s  python3 tests/env_drift.py --all 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
      70s  python3 tests/arch_score_head.py
      31s  python3 tests/validate.py
      85s  python3 tests/edge.py
     113s  python3 tests/backtest.py
     361s  python3 tests/boost_drift_replay.py
     187s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
     132s  node tests/card.mjs
       7s  node tests/card_drift.mjs 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
     581s  python3 tests/stress.py
     143s  python3 tests/harness_headers.py
    3560s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 165 files)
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

--- entities.py failing lines (log lines 13758-13781) ---
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106386 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106386 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "seam: tests/features_model.py holds span 'planted dhw span',
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106386 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4128 binds 
  ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106386 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4133 binds _
4 of 2940 ENTITY CHECKS FAILED
>>> FAILED: python3 tests/entities.py
