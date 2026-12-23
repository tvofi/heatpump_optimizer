head=e5c4b698388835c8d61dc94f3823ba46e92f1ef6
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=673b15866b6426919e45856230d20f9808fe7efc
run.sh rc=rc=0 MODE: SCOPED -- 2 script(s) run, 42 scoped out.
selftests rc=partial launch rc=0 policy-lint-mutants rc=0 fragment-check rc=0 probe-bridge rc=0 round-metrics rc=0 owner-only-launcher rc=0 owner-only-channel rc=0 field-coverage rc=0 push-script-decisions rc=0 app-push rc=0 app-approval rc=0 merge-main-bot rc=0 dependency-graph-census rc=0 verdict-bus rc=0 budget-raise-gate rc=0 codeql-leg-scope rc=0 temp-or-machine-path rc=0 bare-array-expansion rc=0 push-names-the-host rc=0 orchestrator-tick rc=0 review-strength-enumerator rc=0 critical-path-and-flow rc=0 body-patch rc=0 regret-oracle rc=0 self-tests-outside-seat rc=0  (replay2 may be incomplete at stop)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: SETUP-REFUSED
Note: withdrawn by orchestrator order (CMD 1/2 STOP, 'covered by the batch'); checks were stopped part-way, so the rc lines above are partial and not a verdict on the PR.

--- last 60 lines of runsh.log (gate run; 70 FAIL lines recorded, a3:* checks) ---
       4s  python3 tests/closure.py selftest
    1279s  python3 tests/entities.py
     244s  python3 tests/doc_claims.py
       6s  python3 tests/layout.py
     196s  python3 tests/harness_headers.py
    1730s  TOTAL (3 lane(s))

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
  tests/class_ratchet.py   did NOT run -- no changed file is in its measured closure (closure: 740 files)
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

6 TEST SCRIPT(S) PASSED; 40 SCOPED OUT AND NOT RUN
(see the NOT RUN block above -- this is not a full gate)
METER started=2026-12-23T08:51:58Z finished=2026-12-23T09:54:31Z wall_s=3753 logs_bytes=1309836 model=claude-haiku-5-5
TOKENS input_tokens=108 output_tokens=34373 cache_creation_input_tokens=114545 cache_read_input_tokens=2826992 turns=53
