VERDICT: INCOMPLETE
head=2d9479b74e15db7a5bca0523d4694e53dc01b3b5
target=2d9479b74e15db7a5bca0523d4694e53dc01b3b5
main=29be5a78490e575a46c17cc2798f3d868a6f12c8
tree=1f4ccc3a923f58d0ec276c755fd4b583d6d0cf5e
planned commands (rc or NOT RUN):
  env_drift install-merge-driver: rc=0
  git merge origin/main: rc=0
  structure.py: rc=0
  class_ratchet.py: rc=0
  features_model.py: rc=0
  features_cycle.py: rc=0
  features_inputs.py: rc=0
  features_plan.py: rc=0
  features.py: rc=1
  entities.py: rc=0
  guard_pins.py: rc=0
  run.sh GATE_SCOPE=auto GOLDEN_MODE=drift: rc=1
  derive_closures rc: rc=0
  closure-check rc: rc=0
  mutation_table.py: NOT RUN
  stress.py: NOT RUN
  wave: check-wave-script.mjs: NOT RUN
  wave: agreement_py: NOT RUN
  wave: agreement.mjs --py-json: NOT RUN
  wave: agreement.mjs --self-test: NOT RUN
  wave: fold_ledger --self-test: NOT RUN
  wave: fold_ledger check: NOT RUN
  policy-docs: policy_lint --hooks: NOT RUN
  policy_lint.mjs: NOT RUN
  selftest: selftest_wiring: NOT RUN
  selftest: selftest_scope --self-test: NOT RUN
  selftest: alert_list_mutants --self-test: NOT RUN
  selftest: friction_issues --self-test: NOT RUN
  closure.py no-copies: NOT RUN
commands run:
env_drift install-merge-driver rc=0
git merge origin/main rc=0
structure.py rc=0
class_ratchet.py rc=0
features_model.py rc=0
features_cycle.py rc=0
features_inputs.py rc=0
features_plan.py rc=0
features.py rc=1
entities.py rc=0
guard_pins.py rc=0
run.sh GATE_SCOPE=auto GOLDEN_MODE=drift rc=1
derive_closures rc rc=0
closure-check rc rc=0
FAIL run.sh GATE_SCOPE=auto GOLDEN_MODE=drift rc=1: command failed; last 40 lines of its log follow:
     174s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     135s  python3 tests/finite_boundary.py
      76s  python3 tests/class_ratchet.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     206s  python3 tests/env_drift.py --all origin/main
     109s  python3 tests/arch_score_head.py
      50s  python3 tests/validate.py
      62s  python3 tests/edge.py
      98s  python3 tests/backtest.py
     288s  python3 tests/boost_drift_replay.py
     279s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     176s  node tests/card.mjs
       5s  node tests/card_drift.mjs origin/main
     818s  python3 tests/stress.py
     211s  python3 tests/harness_headers.py
    5458s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
