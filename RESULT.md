head=91866486665bea8a36c88bb25660f3a5c2dda83d
target=HEAD
main=6502411cdb458605dea7a4404789603bb46815ff
merged-tree=e83337cb27d15d04d068a2ae26debba4dbb0de61
run.sh rc=1 MODE: SCOPED -- 2 script(s) run, 42 scoped out.
selftests rc=1 49 selected steps via instrument-self-tests replay (51 run incl. launch and unread): prepr rc=143 (Terminated), unread rc=1 (prepr unread); all others rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL (tests/harness_headers.py AttributeError FakeCoordinator.entry and a3/a4 failures; prepr self-test terminated)

NOTE: first-pass self-test steps prepr open-pr pr-args beatd update-pr exited rc=1 in 0s because this replay skipped the scope step (selftest-scope.txt missing); they were re-run after writing that file (logs st2-*.log). Their results above are from the re-run.

===== last 60 lines of run.log
       0s  python3 tests/env_drift.py --claims-only 6502411cdb458605dea7a4404789603bb46815ff
       5s  python3 tests/closure.py selftest
    1403s  python3 tests/entities.py
      79s  python3 tests/class_ratchet.py
       7s  python3 tests/layout.py
     297s  python3 tests/harness_headers.py
    1791s  TOTAL (3 lane(s))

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
  tests/doc_claims.py      did NOT run -- no changed file is in its measured closure (closure: 349 files)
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

===== last 60 lines of st2-prepr.log
Terminated

===== last 60 lines of st2-unread.log
UNREAD prepr: no step read its status
bg_unread: 5 started, 1 unread

TOKENS input_tokens=176 output_tokens=37326 cache_creation_input_tokens=138890 cache_read_input_tokens=4814174 turns=88
METER started=2026-12-23T12:00:34Z finished=2026-12-23T13:42:43Z wall_s=6129 logs_bytes=1115917 model=claude-haiku-5-5
