head=adcfdae5ff812c47de2e759adfa6792fcf2416b3
target=adcfdae5ff812c47de2e759adfa6792fcf2416b3
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=72cd37c6fee265ecaff5501e50a8b2f603773b0f
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 selftest_scope.py record of the 82 steps 'select --base origin/main --head HEAD' chose (all pass, 0 failed, 0 broken traces)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds rc=0 (print only): arch-score / arch-score budget-raise-gate / budget-raise-gate codeql / Analyze (actions) codeql / Analyze (javascript-typescript) codeql / Analyze (python) gate governance / env-matrix governance / policy-docs governance / wave-script hassfest / hassfest pr-contract / pr-contract tests / arch-instrument tests / briefs tests / browser tests / closure-scope tests / closures tests / coverage tests / coverage-ratchet tests / fast (3.14) tests / mutation tests / typing validate / validate-hacs 

## run.sh: one script failed, tests/entities.py (5 of 3073 checks)
Real, not env: the tests/features.py freeze. Merged tree has 106245 lines in tests/features.py, the manifest tests/features_frozen_budgets.json records 106244 (1 over). Four dependent null controls (seam home, copy, copy aliases) fail on the same 'lines' refusal.
Not checked: whether the PR or main contributes the extra line.
```
  ok   null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through b
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or rai
  ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or rais
  ok   null control (copy, the import forms): over 32 pairs of a frozen-file and a seam spelling of one module attribute or another, a same-text def is a copy exactly when both resolve to one origin; a relative import matches at its own level only, a parameter shadowing the import is the def's own name, and a name a file also assigns is compared as written
  ok   null control (copy, the scopes): over 34 constructs binding the import's name in a nested scope and 10 nested parts read from the enclosing scope, a def reading the import at its own level is a copy aliased to the frozen file's origin, as written and with the alias name shadowed inside, and the script's own aliased to another; a top-level assignment's comprehension shadow is a copy, and an outer read of a help
  ok   null control (copy, a class body's order): over 17 class-body reads of a name the class binds, a read the module answers is a copy aliased and as written, one the class or an unknown order answers is a copy as written only, and every one aliased to another origin is the script's own; an unknown read of an import from another origin must resolve, and a read of the class's own def need not
```

## last 60 lines of run.log
```
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only b14d6c1dea3bd80d12c8570f648e65fadc7b6403
       5s  python3 tests/closure.py selftest
     983s  python3 tests/features.py
     183s  python3 tests/features_plan.py
      19s  python3 tests/features_surface.py
      27s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     948s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       2s  python3 tests/boost_duration.py
     160s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      22s  python3 tests/config_flow_steps.py
      50s  python3 tests/cycle_lane.py
      24s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     112s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     525s  python3 tests/env_drift.py --all b14d6c1dea3bd80d12c8570f648e65fadc7b6403
      59s  python3 tests/arch_score_head.py
      49s  python3 tests/validate.py
      87s  python3 tests/edge.py
      86s  python3 tests/backtest.py
     252s  python3 tests/boost_drift_replay.py
     161s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     103s  node tests/card.mjs
       5s  node tests/card_drift.mjs b14d6c1dea3bd80d12c8570f648e65fadc7b6403
     562s  python3 tests/stress.py
     145s  python3 tests/harness_headers.py
    3327s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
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
```
