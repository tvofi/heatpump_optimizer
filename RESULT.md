head=cb851ced0d2f7d0f60bb8ee92899c9d432b55e42
main=b35557330c0567cb26266b2c537c520adde32d4e
merged-tree=95b6425010962ce574d2da07d726c7eb45d9acd3
run.sh rc=1 MODE: SCOPED -- 30 script(s) run, 11 scoped out.
selftests rc=0 MODE: SCOPED -- 82 step(s) run (all selected steps run through tools/ci/selftest_step.sh in workflow order, plus launch and unread; 0 failed)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

## run.sh: the only failed script is tests/entities.py (4 of 2942 ENTITY CHECKS FAILED), all one cause
Merged tree: tests/features.py has 106388 lines, above the 106383 that tests/features_frozen_budgets.json records (the features.py freeze, R11-OWNER-FEATURES-SPLIT). Four checks fail on it: the freeze check and three null controls reading the live file.

### last 60 lines of run.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only ed1cfa11e56457db68747d8f21b1bc75b32dfef3
       6s  python3 tests/closure.py selftest
    1165s  python3 tests/features.py
     212s  python3 tests/features_plan.py
      31s  python3 tests/features_surface.py
      27s  python3 tests/features_inputs.py
       3s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1001s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     167s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      28s  python3 tests/config_flow_steps.py
      63s  python3 tests/cycle_lane.py
      32s  python3 tests/structure.py
      32s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     116s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     542s  python3 tests/env_drift.py --all ed1cfa11e56457db68747d8f21b1bc75b32dfef3
      64s  python3 tests/arch_score_head.py
     354s  python3 tests/boost_drift_replay.py
       1s  python3 tests/plan_view.py
     132s  node tests/card.mjs
       6s  node tests/card_drift.mjs ed1cfa11e56457db68747d8f21b1bc75b32dfef3
     158s  python3 tests/harness_headers.py
    3098s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 57 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

### FAIL lines of the freeze section (full text)
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106388 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106388 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "seam: tests/features_model.py holds span 'planted dhw span', whose home is tests/features_dhw.py"] ['lines: tests/features.py has 106388 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'header: tests/features_dhw.py imports or names tests/features.py; a seam script shares no process and no kill path with the frozen file'] ['lines: tests/feat
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106388 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4469 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['lines: tests/features.py has 106388 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106388 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4474 binds _t2_coord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from tests/plants.py, moving it there if tests/features.py still holds it'] ['lines: tests/features.py has 106388 lines, above the 106383 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate']]
