head=0c10be5483d8a03fa90cb86e579ed1f6a758b08c
main=6ece58f66ebfe19fca2fc3d76ff3616821c59c79
merged-tree=b1b1d6460afa8bb43a2f6e1ed17dbc2a9e61320b (merge of origin/main into head was 'Already up to date')
run.sh rc=1 MODE: SCOPED -- 31 script(s) run, 9 scoped out.
selftests rc=0 58 steps selected by selftest_scope.py select (58 of the job's gated steps), run via governance.yml run: texts through tools/ci/selftest_step.sh; the 5 launch-dependent waiters (prepr open-pr pr-args beatd update-pr) re-run with the launch step after a first pass failed on my runner's missing bg/lib.sh (harness error, not the PR)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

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

## run.sh failure: node tests/card.mjs (only failing script; 'FAIL' lines elsewhere in run.log are null-control output of passing scripts)
```
defined elements: heatpump-optimizer-card, heatpump-optimizer-card-editor
customCards: [{"type":"heatpump-optimizer-card","name":"Heat Pump Optimizer Card","description":"Plots heat-pump price, power and temperature plans on one shared time axis with per-series toggles.","preview":true}]
  ok    the card carries a dictionary for every language the integration ships, and no other
  FAIL  every card language is key-for-key with en and keeps en's placeholders
        sv,de,fi,nb,da: fi: missing savings.wood_not_counted; fi: missing savings.wood_estimated; nb: missing savings.wood_not_counted; nb: missing savings.wood_estimated; da: missing savings.wood_not_counted; da: missing savings.wood_estimated
  FAIL  and a planted missing key, dropped or unlisted extra placeholder, or extra key in any language fails it (null controls)
        planted on health.ago in sv,de,fi,nb,da
...
2 CARD CHECK(S) FAILED
>>> FAILED: node tests/card.mjs
...
  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
```

## run.sh last 60 lines
```
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
       6s  python3 tests/closure.py selftest
    1096s  python3 tests/features.py
     150s  python3 tests/features_plan.py
      32s  python3 tests/features_surface.py
      25s  python3 tests/features_inputs.py
       3s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
     924s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     164s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      23s  python3 tests/config_flow_steps.py
      53s  python3 tests/cycle_lane.py
      28s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       0s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     112s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     473s  python3 tests/env_drift.py --all 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
      64s  python3 tests/arch_score_head.py
     331s  python3 tests/boost_drift_replay.py
       1s  python3 tests/plan_view.py
     119s  node tests/card.mjs
       5s  node tests/card_drift.mjs 6ece58f66ebfe19fca2fc3d76ff3616821c59c79
     624s  python3 tests/stress.py
     166s  python3 tests/harness_headers.py
    3486s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 49 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 49 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
```
