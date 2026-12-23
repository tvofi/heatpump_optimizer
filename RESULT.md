head=b49ec7e46e57ee66934f531773fc1bb387e54b25
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=98a90bd721747c63c55e2649fb9adac4c05b9866
run.sh rc=1 MODE: SCOPED -- 10 script(s) run, 34 scoped out.
selftests rc=0 51 scripts selected by selftest_scope.py select; replay of the instrument-self-tests job ran 137 step lines, none nonzero
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
NOTE: tests/entities.py crashed: AttributeError: module 'heatpump_optimizer.const' has no attribute 'PLATFORMS'. const.PLATFORMS is absent from const.py on origin/main, on HEAD and in the merged tree, so the branch did not introduce it; treat as a main-level or environment failure to verify.
--- run.sh log (last 60 lines) ---
########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 7aaeca63f4714c93fc586e68efb0b3bde8ec762a
       4s  python3 tests/closure.py selftest
    1137s  python3 tests/features.py
      56s  python3 tests/entities.py
     249s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
       8s  python3 tests/manual_plan.py
      73s  python3 tests/class_ratchet.py
       7s  python3 tests/layout.py
       2s  python3 tests/plan_view.py
     165s  node tests/card.mjs
     187s  python3 tests/harness_headers.py
    1724s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/arch_score_head.py did NOT run -- no changed file is in its measured closure (closure: 176 files)
  tests/assistant.py       did NOT run -- no changed file is in its measured closure (closure: 157 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/block_duty.py      did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 137 files)
  tests/boost_duration.py  did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/card_drift.mjs     did NOT run -- no changed file is in its measured closure (closure: 153 files)
  tests/config_flow_steps.py did NOT run -- no changed file is in its measured closure (closure: 185 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 136 files)
  tests/debug_collect.py   did NOT run -- no changed file is in its measured closure (closure: 147 files)
  tests/deployment_shape.py did NOT run -- no changed file is in its measured closure (closure: 178 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/env_drift.py       did NOT run -- no changed file is in its measured closure (closure: 248 files)
  tests/features_actuation.py did NOT run -- no changed file is in its measured closure (closure: 163 files)
  tests/features_cycle.py  did NOT run -- no changed file is in its measured closure (closure: 134 files)
  tests/features_dhw.py    did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/features_inputs.py did NOT run -- no changed file is in its measured closure (closure: 152 files)
  tests/features_model.py  did NOT run -- no changed file is in its measured closure (closure: 172 files)
  tests/features_plan.py   did NOT run -- no changed file is in its measured closure (closure: 169 files)
  tests/features_surface.py did NOT run -- no changed file is in its measured closure (closure: 180 files)
  tests/finite_boundary.py did NOT run -- no changed file is in its measured closure (closure: 165 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/golden.py          did NOT run -- no changed file is in its measured closure (closure: 250 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 139 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 135 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 62 files)
  tests/structure.py       did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/typing_ruler.py    did NOT run -- no changed file is in its measured closure (closure: 132 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
TOKENS input_tokens=110 output_tokens=35157 cache_creation_input_tokens=121634 cache_read_input_tokens=3464185 turns=55
METER started=2026-12-23T01:37:19Z finished=2026-12-23T02:29:32Z wall_s=3133 logs_bytes=2296885 model=claude-haiku-5-5
