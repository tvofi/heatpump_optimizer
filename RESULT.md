head=5bf3742a41d2a86b32dc54e7779d2cd740626e80
target=HEAD
main=d178aa90ce4ad9a666273a0e4bc2c5c486c63201
merged-tree=70fe60241e0312153a3069967d7c598c61eabd84
run.sh rc=0 MODE: SCOPED -- 41 script(s) run, 2 scoped out.
selftests rc=0 (83 selected steps; launch run first, then prepr, open-pr, pr-args, beatd, update-pr re-run after a replay fault: launch was skipped and selftest-scope.txt was missing; all rc 0 on rerun)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
NOTE: run.sh exited 0 but its log carries 80 lines with the word FAIL, real failures such as a3:roster (missing entity ids), a3:orjson, a3:finite, a10:no_credit (secret-token in payload), a10:no_precise_location (lat 6 dp), a8:register_once, a9:reload_loaded, a12:migrates, a13:currency, hb:changed_save; the run's own summary reads '43 TEST SCRIPT(S) PASSED; 1 SCOPED OUT AND NOT RUN', and the gate was MODE SCOPED, not full. Judgement needed: the exit code alone does not make this green.
NOTE: the full run.sh log is in the seat's scratchpad st/gate_runsh.log, not in this ref.

--- gate run.sh: last 60 lines of its log (rc was 0; shown because the verdict is FAIL)
########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only d178aa90ce4ad9a666273a0e4bc2c5c486c63201
       5s  python3 tests/closure.py selftest
    1116s  python3 tests/features.py
     710s  python3 tests/features_plan.py
      62s  python3 tests/features_surface.py
      40s  python3 tests/features_inputs.py
      26s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       2s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1149s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     197s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      35s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      60s  python3 tests/cycle_lane.py
      31s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     117s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     412s  python3 tests/env_drift.py --all d178aa90ce4ad9a666273a0e4bc2c5c486c63201
      84s  python3 tests/arch_score_head.py
      55s  python3 tests/validate.py
      86s  python3 tests/edge.py
     109s  python3 tests/backtest.py
     279s  python3 tests/boost_drift_replay.py
     242s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     139s  node tests/card.mjs
       5s  node tests/card_drift.mjs d178aa90ce4ad9a666273a0e4bc2c5c486c63201
     592s  python3 tests/stress.py
     139s  python3 tests/harness_headers.py
    4366s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

43 TEST SCRIPT(S) PASSED; 1 SCOPED OUT AND NOT RUN
(see the NOT RUN block above -- this is not a full gate)
RC=0

TOKENS input_tokens=190 output_tokens=43894 cache_creation_input_tokens=185484 cache_read_input_tokens=4478001 turns=94
METER started=2026-12-20T10:24:48Z finished=2026-12-20T12:05:35Z wall_s=6047 logs_bytes=5228559 model=claude-haiku-5-5
