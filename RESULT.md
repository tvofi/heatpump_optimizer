head=7c37cd940fdf73f36cdc81d87b0141e2d1073dc2
target=HEAD
main=93a8170c3dcef67257f9d7cf7b89527f67badcf8
merged-tree=f026ede6a6cfe7cce42539baffd524bec4623217
run.sh rc=1 MODE: SCOPED -- 2 script(s) run, 41 scoped out.
selftests rc=0 policy-lint-mutants owner-only-channel field-coverage push-script-decisions app-push dependency-graph-census verdict-bus codeql-leg-scope merge-fast-path temp-or-machine-path push-names-the-host orchestrator-tick selftest-wiring critical-path-and-flow self-tests-outside-seat record-row-generator review-packet roster-library outside-contract tick-loop beat-job-rows throwaway-git-helper merge-train ci-shards gate-sweep ci-probe-instrument ci-predictor prepr beatd selftest-scope
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
--- run.sh log tail (last 60 lines of run.log) ---

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 93a8170c3dcef67257f9d7cf7b89527f67badcf8
       5s  python3 tests/closure.py selftest
    1547s  python3 tests/entities.py
       6s  python3 tests/layout.py
     170s  python3 tests/harness_headers.py
    1729s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 176 files)
  tests/assistant.py       did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/card.mjs           did NOT run -- no changed file is in its measured closure (closure: 169 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/config_flow_steps.py did NOT run -- no changed file is in its measured closure (closure: 185 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 147 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 178 files)
  tests/doc_claims.py      did NOT run -- no changed file is in its measured closure (closure: 344 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 248 files)
  tests/features.py        did NOT run -- no changed file is in its measured closure (closure: 198 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 134 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 172 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 169 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 179 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 250 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 139 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/manual_plan.py     did NOT run -- no changed file is in its measured closure (closure: 159 files)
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
NOTE: the replay ran the 30 selected steps plus scope and launch, each from its run: block in governance.yml. The final step "Refuse a detached self-test whose status no step read" was not replayed; launched-but-unselected waiters (open-pr, pr-args, update-pr) therefore have no reader in this replay.
NOTE: the failing script is tests/closure.py selftest ("1 of 137 closure shrink pins FAILED", run.log lines 238-239).
METER started=2026-12-20T19:21:29Z finished=2026-12-20T20:10:21Z wall_s=2932 logs_bytes=850915 model=claude-haiku-5-5
