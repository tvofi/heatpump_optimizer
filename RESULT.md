head=7180b5fbe8c3cd99741cf714399443e3c96bd2dd
target=7180b5fbe8c3cd99741cf714399443e3c96bd2dd
main=9fcab2c0e8157314b64b189c7b084859d300a86b
merged-tree=da29849b37ce4d75ffa010b9a2fa617c781505d1
run.sh rc=1 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=1 (83 steps of selftest_scope select: 82 chosen, run via tools/ci/selftest_step.sh with launch+unread; only nonzero: regret-oracle)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

(merge of origin/main was 'Already up to date'; no conflict)

## run.sh FAIL: python3 tests/entities.py (4 of 3073 ENTITY CHECKS FAILED), one root cause:
tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records (PR grows features.py by 1 line; net it out, move the test to a seam script, or raise via budget-raise-gate).
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to 
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.js
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/featur
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/feature

## run.sh: last 60 lines
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 9fcab2c0e8157314b64b189c7b084859d300a86b
       6s  python3 tests/closure.py selftest
    1482s  python3 tests/features.py
     285s  python3 tests/features_plan.py
      31s  python3 tests/features_surface.py
      36s  python3 tests/features_inputs.py
       9s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1096s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     173s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      27s  python3 tests/config_flow_steps.py
      66s  python3 tests/cycle_lane.py
      36s  python3 tests/structure.py
      32s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     127s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     677s  python3 tests/env_drift.py --all 9fcab2c0e8157314b64b189c7b084859d300a86b
      86s  python3 tests/arch_score_head.py
     424s  python3 tests/boost_drift_replay.py
       2s  python3 tests/plan_view.py
     159s  node tests/card.mjs
       8s  node tests/card_drift.mjs 9fcab2c0e8157314b64b189c7b084859d300a86b
     203s  python3 tests/harness_headers.py
    3669s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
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

## selftest regret-oracle rc=1 (BrokenProcessPool in a ProcessPoolExecutor worker, jobs=4 on a 4-core/16GB box; looks environmental, not re-run or compared with main): last 60 lines
Traceback (most recent call last):
  File "/tmp/w4159/tools/audit/regret_oracle.py", line 707, in <module>
    sys.exit(main())
             ~~~~^^
  File "/tmp/w4159/tools/audit/regret_oracle.py", line 685, in main
    arms, fails = self_test()
                  ~~~~~~~~~^^
  File "/tmp/w4159/tools/audit/regret_oracle.py", line 546, in self_test
    planted = read_grid(repo, "all", list(SELF_CELLS), plant_error=0.8, jobs=4)
  File "/tmp/w4159/tools/audit/regret_oracle.py", line 300, in read_grid
    res = (list(ex.map(read_cell, *zip(*[(repo, c, plant_error, days) for c in run]))) if ex
           ~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/process.py", line 712, in _chain_from_iterable_of_lists
    for element in iterable:
                   ^^^^^^^^
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/_base.py", line 645, in result_iterator
    yield _result_or_cancel(fs.pop())
          ~~~~~~~~~~~~~~~~~^^^^^^^^^^
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/_base.py", line 312, in _result_or_cancel
    return fut.result(timeout)
           ~~~~~~~~~~^^^^^^^^^
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/_base.py", line 454, in result
    return self.__get_result()
           ~~~~~~~~~~~~~~~~~^^
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/concurrent/futures/_base.py", line 396, in __get_result
    raise self._exception
concurrent.futures.process.BrokenProcessPool: A process in the process pool was terminated abruptly while the future was running or pending.

## merge_train.py owed-reds (print only)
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
