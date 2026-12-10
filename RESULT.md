head=88ede45050929a3fb73052fbc01b2bd112baed45
target=88ede45050929a3fb73052fbc01b2bd112baed45
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=4d0662f401ad1696726cdf384a9be59fa6140d6d
run.sh rc=1 MODE: SCOPED -- 26 script(s) run, 15 scoped out.
selftests rc=0 82 gated steps selected by selftest_scope.py select (all rc 0) plus launch and unread waiter steps, 84 steps run via a seat-written replica of governance.yml instrument-self-tests (no strace/drift steps)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Note: merge of origin/main was 'Already up to date' (branch already contains main).
Failing script: tests/entities.py (4 of 2947 ENTITY CHECKS FAILED). Cause: tests/features.py has 106409 lines, above the 106372 recorded in tests/features_frozen_budgets.json (PR adds 38 lines to tests/features.py); three seam null controls fail on that same lines clause.
owed-reds (print only) lists 15+ required checks; see merge_train.py owed-reds.

## run.sh failing lines (entities.py freeze)
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106409 lines, above the 106372 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106409 lines, above the 106372 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "seam: tests/features_model.py holds span 'planted dhw span', whose home is tests/features_dhw.py"] ['lines: tests/features.py has 106409 lines, above the 106372
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106409 lines, above the 106372 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4469 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from test
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106409 lines, above the 106372 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4474 binds _t2_coord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from test
4 of 2947 ENTITY CHECKS FAILED
>>> FAILED: python3 tests/entities.py

## last 60 lines of run.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 3fe682eb283976047bcb9c9900f2a87886bb389a
       6s  python3 tests/closure.py selftest
    1026s  python3 tests/features.py
     186s  python3 tests/features_plan.py
      29s  python3 tests/features_surface.py
      23s  python3 tests/features_inputs.py
       4s  python3 tests/features_model.py
     881s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
     133s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      19s  python3 tests/config_flow_steps.py
      42s  python3 tests/cycle_lane.py
      22s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       1s  python3 tests/debug_collect.py
      97s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     413s  python3 tests/env_drift.py --all 3fe682eb283976047bcb9c9900f2a87886bb389a
      54s  python3 tests/arch_score_head.py
     274s  python3 tests/boost_drift_replay.py
       1s  python3 tests/plan_view.py
     114s  node tests/card.mjs
       5s  node tests/card_drift.mjs 3fe682eb283976047bcb9c9900f2a87886bb389a
     122s  python3 tests/harness_headers.py
    2645s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 143 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 121 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 126 files)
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
