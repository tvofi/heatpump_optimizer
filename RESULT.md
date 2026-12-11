head=57b47d4277ddeb37a7773bfbcf390796727bb7fe
target=57b47d4277ddeb37a7773bfbcf390796727bb7fe
main=9fcab2c0e8157314b64b189c7b084859d300a86b
merged-tree=d0d7d7031d739b81504b13ceec4c71e9e9092d9b
run.sh rc=1 MODE: SCOPED -- 30 script(s) run, 11 scoped out.
selftests rc=1 84 steps selected by selftest_scope select --base origin/main (SCOPED, 82 gated + ungated), run untraced via a seat-side runner; FAILED ['verdict-bus'] once in the full run; rerun alone: rc 0, 261 checks 0 failed (load-sensitive, not reproduced)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Cause of run.sh failure: tests/entities.py, 4 of 3073 checks: tests/features.py has 106245 lines, above the 106244 frozen budget (tests/features_frozen_budgets.json) plus 3 dependent null controls (seam home, copy, copy aliases) failing. Merged tree == PR head tree (main already merged).

owed-reds (print only): rc=0, list in owed.log

=== run.log last 60 ===
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 9fcab2c0e8157314b64b189c7b084859d300a86b
       6s  python3 tests/closure.py selftest
    1176s  python3 tests/features.py
     249s  python3 tests/features_plan.py
      24s  python3 tests/features_surface.py
      24s  python3 tests/features_inputs.py
       8s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     939s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     169s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      26s  python3 tests/config_flow_steps.py
      53s  python3 tests/cycle_lane.py
      27s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     108s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     526s  python3 tests/env_drift.py --all 9fcab2c0e8157314b64b189c7b084859d300a86b
      67s  python3 tests/arch_score_head.py
     335s  python3 tests/boost_drift_replay.py
       1s  python3 tests/plan_view.py
     134s  node tests/card.mjs
       6s  node tests/card_drift.mjs 9fcab2c0e8157314b64b189c7b084859d300a86b
     151s  python3 tests/harness_headers.py
    3034s  TOTAL (3 lane(s))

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

=== entities failures ===
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "seam: tests/features_model.py holds span 'planted dhw span', whose home is tests/features_dhw.py"] ['lines: tests/features.py has 106245 lines, above the 106244
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4758 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from test
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4763 binds _t2_coord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from test

=== selftest.log last 60 ===
OK   8s machinery-ratchet
OK   0s codeql-leg-scope
OK   0s merge-fast-path
OK   0s p3-move-ledger-and
OK   0s temp-or-machine-path
OK   1s bare-array-expansion
OK   4s push-names-the-host
OK   7s orchestrator-tick
OK   6s review-strength-enumerator
OK   1s critical-path-and-flow
OK   31s body-patch
OK   40s regret-oracle
OK   411s self-tests-outside-seat
OK   12s cloud-dispatcher
OK   210s cloud-relay
OK   3s obligations-ledger
OK   0s post-merge-record-line
OK   3s post-merge-bookkeeping
OK   3s roster-queue-runner
OK   0s topic-grammar
OK   35s mutant-driver
OK   0s handover-prompt
OK   21s pr-merger
OK   0s moved-path-reader
OK   1s plan-page
OK   2s open-driver
OK   2s ref-pruner
OK   1s round-closeout
OK   1s record-row-generator
OK   4s review-packet
OK   2s review-carry
OK   23s roster-editor
OK   3s roster-library
OK   2s roster-sync-reconciler
OK   1s seat-venv-recipe
OK   7s gh-call-log-shim
OK   12s state-doc-writer
OK   4s outside-contract
OK   115s tick-loop
OK   4s selftest-absorb
OK   145s hooks-setup
OK   1s throwaway-git-helper
OK   71s merge-train
OK   1s carry-check-and-the
OK   0s pin-rule
OK   0s ci-prelude
OK   0s ci-shards
OK   26s gantt-and-verdict-audit
OK   0s survivor-list
OK   3s ci-probe-instrument
OK   134s ci-predictor
OK   0s prepr
OK   0s open-pr
OK   0s pr-args
OK   0s beatd
OK   0s update-pr
OK   14s selftest-scope
OK   117s selftest-scope-mutants
OK   0s unread
RAN 84 FAILED ['verdict-bus']
