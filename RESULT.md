head=8930832a1d5eca088c6b8ddc6dc7abf2ba619aa7
target=HEAD
main=0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
merged-tree=b966ddfee5de3491c7ea36a20b1e08050bb6492a
run.sh rc=1   MODE: SCOPED -- 2 script(s) run, 42 scoped out.
selftests rc=0 policy-lint-mutants fragment-check probe-bridge round-metrics owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval merge-main-bot dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-relay record-row-generator review-packet review-carry roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train pin-rule ci-prelude ci-shards survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS -- harness-time-bound: tests/harness_headers.py's dev/audit/rounds/round4/D7/sysid_estimator_frontier.py 240 s CPU bound (50% of its 480 s bound). Main failed it in 2 of 3 runs (247.8 s, 243.8 s; run 3 218.2 s); merged runs 235.1 s, 219.9 s, 220.5 s lie inside main's range plus 10%. It was the only failing check of harness_headers in main's failing runs (1 of 112). run.sh rc=1 is that one check's gate-run failure, counted as passed under the ruling.

--- nonzero rc: run.sh, last 60 lines of its log:
       1s  python3 tests/env_drift.py --claims-only 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
       5s  python3 tests/closure.py selftest
    1920s  python3 tests/entities.py
     394s  python3 tests/doc_claims.py
       9s  python3 tests/layout.py
     320s  python3 tests/harness_headers.py
    2651s  TOTAL (3 lane(s))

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
  tests/class_ratchet.py   did NOT run -- no changed file is in its measured closure (closure: 744 files)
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
  tests/harness_headers.py ran anyway -- run_always, so no scope skips it
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
TOKENS input_tokens=270 output_tokens=83155 cache_creation_input_tokens=287059 cache_read_input_tokens=10736015 turns=135
METER started=2026-12-23T14:05:57Z finished=2026-12-23T16:38:59Z wall_s=9182 logs_bytes=1249098 model=claude-haiku-5-5
