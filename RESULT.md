head=7229ac31abcd283c73656af42346780f75cedd80
target=7229ac31abcd283c73656af42346780f75cedd80
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=d2bbad5e568492569b78ad78d01b8d40c019fb77
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 selftest_scope.py select --base origin/main: MODE: SCOPED -- 82 step(s) run; all 82 gated steps run via governance.yml's own step scripts under selftest_step.sh (84 incl. launch/unread), none failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds (merge_train.py owed-reds, rc 0) ends: tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs

## The one failing script: tests/entities.py (818s), '5 of 3073 ENTITY CHECKS FAILED'
1. INHERITED FROM MAIN (not this PR): 'tests/features.py keeps the freeze' plus its three null controls (seam home, copy, copy aliases): tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records. origin/main itself has 106245 lines / manifest 106244 (git show origin/main:...), and the PR's own head is the same, so main is already red on this.
2. CAUSED BY THIS PR: 'every accepted gap and survivor row is owned and dated': live tree findings are gap verdicts with no owner and due None (not a YYYY-MM-DD date) for new survivor-triage rows in the PR's mutant JSON files: dhw_learning.py UnflaggedCharge._joins CMP_BOUND 98274c5c; UnflaggedCharge.step CMP_BOUND 69f247d5 and 79f82f21; the first listed is climate.py:C.f CMP_BOUND 0123abcd (a fixture row in the check's own controls, so the list is partial: see the full log line).

Other FAIL lines in the log (a3:/a4:/a5:/hb:... ) are self-test null-control output, not script failures; only entities.py was reported FAILED.

## last 60 lines of run.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only b14d6c1dea3bd80d12c8570f648e65fadc7b6403
       5s  python3 tests/closure.py selftest
     888s  python3 tests/features.py
     154s  python3 tests/features_plan.py
      20s  python3 tests/features_surface.py
      21s  python3 tests/features_inputs.py
       5s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     818s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     129s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      18s  python3 tests/config_flow_steps.py
      42s  python3 tests/cycle_lane.py
      22s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       8s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
      83s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     383s  python3 tests/env_drift.py --all b14d6c1dea3bd80d12c8570f648e65fadc7b6403
      50s  python3 tests/arch_score_head.py
      75s  python3 tests/validate.py
      87s  python3 tests/edge.py
      77s  python3 tests/backtest.py
     252s  python3 tests/boost_drift_replay.py
     137s  python3 tests/optimality.py
       0s  python3 tests/plan_view.py
      94s  node tests/card.mjs
       5s  node tests/card_drift.mjs b14d6c1dea3bd80d12c8570f648e65fadc7b6403
     393s  python3 tests/stress.py
     115s  python3 tests/harness_headers.py
    2781s  TOTAL (3 lane(s))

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
