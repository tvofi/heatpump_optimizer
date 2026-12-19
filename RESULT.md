head=3c1add715a44a1854e796eaede7e52bfad1ca76e
target=3c1add715a44a1854e796eaede7e52bfad1ca76e
main=82fd691f54742ebb498b9e79363e1ec14a6a2eda
merged-tree=56a06a7c73717b3dfaed050ae9d2ec9783da1624
run.sh rc=1 MODE: SCOPED -- 6 script(s) run, 37 scoped out. (only failure: tests/harness_headers.py, a deterministic content FAIL, reproduced alone; tests/stress.py was scoped out)
selftests rc=0 45 selected steps (launch first, unread last) via selftest_scope.py select --base origin/main; first replay: prepr waiter rc=2 (one FAIL: 'a commit whose runs completed inside the settle window is read again, never kept (got 0::3, wanted 0::2)', a load flake: gate ran concurrently); re-run alone: prepr --self-test 608 passed, 0 failed rc=0. selftest-scope-mutants rc=0 but its log carries repeated _fold_worker PicklingError lines (py3.14 'module __main__ has no attribute _fold_worker') before 'every mutant refused'.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## harness_headers.py (rc=1; reproduced alone, same FAIL)
FAIL dev/audit/rounds/round4/D6/claims.py RESULT config_ranges_compared matches header  [header='111' printed='110']
1 of 112 HARNESS HEADER CHECKS FAILED
The PR changes dev/audit/rounds/round4/D6/claims.json/claims.md and docs/configuration.md; the claims.py header expects 111 config ranges compared, the run prints 110.

## run.sh last 60 lines

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 82fd691f54742ebb498b9e79363e1ec14a6a2eda
       4s  python3 tests/closure.py selftest
    1220s  python3 tests/entities.py
     189s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       5s  python3 tests/layout.py
       3s  python3 tests/plan_view.py
       6s  node tests/card_drift.mjs 82fd691f54742ebb498b9e79363e1ec14a6a2eda
     132s  python3 tests/harness_headers.py
    1551s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 175 files)
  tests/assistant.py       did NOT run -- no changed file is in its measured closure (closure: 151 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 162 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/card.mjs           did NOT run -- no changed file is in its measured closure (closure: 168 files)
  tests/config_flow_steps.py did NOT run -- no changed file is in its measured closure (closure: 184 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 146 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 177 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 247 files)
  tests/features.py        did NOT run -- no changed file is in its measured closure (closure: 197 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 162 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 133 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 130 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 151 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 171 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 168 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 178 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 164 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 249 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 138 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/manual_plan.py     did NOT run -- no changed file is in its measured closure (closure: 158 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 134 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 61 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 140 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

## owed-reds (print only)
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

TOKENS input_tokens=91 output_tokens=11103 cache_creation_input_tokens=75789 cache_read_input_tokens=4375655 turns=48
METER started=2026-12-19T12:02:18Z finished=2026-12-19T12:53:52Z wall_s=3094 logs_bytes=1307417 model=claude-sonnet-5-5
