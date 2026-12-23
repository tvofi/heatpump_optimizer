head=803cb25f351cded7fd8ba9e296137f1c89e1a778
target=20caafb04d3163c9d53a366e31736fb579e62306
main=3938f8d7d18771a3200b4f18f1765b1f9e280caf
merged-tree=803cb25f351cded7fd8ba9e296137f1c89e1a778
run.sh rc=1 MODE: SCOPED -- 4 script(s) run, 40 scoped out.
selftests rc=1 replay-steps-ok=43 failed=[prepr open-pr pr-args beatd update-pr ] scripts-run=[launch policy-lint-mutants fragment-check probe-bridge round-metrics owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval merge-main-bot dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants ]
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL (run.sh rc=1: tests/class_ratchet.py FAILED; five self-test waiter steps rc=1 in the replay harness, unresolved)

---- run.log (last 60 lines) ----
########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 3938f8d7d18771a3200b4f18f1765b1f9e280caf
       4s  python3 tests/closure.py selftest
    1223s  python3 tests/entities.py
     203s  python3 tests/doc_claims.py
      59s  python3 tests/class_ratchet.py
       6s  python3 tests/layout.py
     162s  python3 tests/harness_headers.py
    1658s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 176 files)
  tests/assistant.py       did NOT run -- no changed file is in its measured closure (closure: 157 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/card.mjs           did NOT run -- no changed file is in its measured closure (closure: 184 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/config_flow_steps.py did NOT run -- no changed file is in its measured closure (closure: 185 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 147 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 178 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 248 files)
  tests/features.py        did NOT run -- no changed file is in its measured closure (closure: 198 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 134 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 173 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 169 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 180 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 250 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 139 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/manual_plan.py     did NOT run -- no changed file is in its measured closure (closure: 161 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/plan_view.py       did NOT run -- no changed file is in its measured closure (closure: 141 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 62 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 141 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

---- steps/prepr.log (last 60 lines) ----
cat: /tmp/tmp.5bnbs3yJaJ/bg/prepr.pid: No such file or directory
cat: /tmp/tmp.5bnbs3yJaJ/bg/prepr.log: No such file or directory

---- steps/open-pr.log (last 60 lines) ----
cat: /tmp/tmp.5bnbs3yJaJ/bg/open-pr.pid: No such file or directory
cat: /tmp/tmp.5bnbs3yJaJ/bg/open-pr.log: No such file or directory

---- steps/pr-args.log (last 60 lines) ----
cat: /tmp/tmp.5bnbs3yJaJ/bg/pr-args.pid: No such file or directory
cat: /tmp/tmp.5bnbs3yJaJ/bg/pr-args.log: No such file or directory

---- steps/beatd.log (last 60 lines) ----
cat: /tmp/tmp.5bnbs3yJaJ/bg/beatd.pid: No such file or directory
cat: /tmp/tmp.5bnbs3yJaJ/bg/beatd.log: No such file or directory

---- steps/update-pr.log (last 60 lines) ----
cat: /tmp/tmp.5bnbs3yJaJ/bg/update-pr.pid: No such file or directory
cat: /tmp/tmp.5bnbs3yJaJ/bg/update-pr.log: No such file or directory

TOKENS input_tokens=252 output_tokens=79913 cache_creation_input_tokens=344825 cache_read_input_tokens=9995577 turns=125
METER started=2026-12-23T12:35:58Z finished=2026-12-23T13:41:47Z wall_s=3949 logs_bytes=1083878 model=withheld-per-policy
