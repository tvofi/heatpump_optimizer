head=64a1995a3e108a0ae20d2532898ac2d795907721
target=64a1995a3e108a0ae20d2532898ac2d795907721
main=870a610b01925eacfc0f9cba97b60791ba08c83c
merged-tree=8660da59bd252a5c46d91806d7bca345c23788bb
run.sh rc=1 MODE: SCOPED (the log carries no MODE line; it printed 'NOT RUN: scoped out of this gate' for 13 scripts)
selftests rc=0 selected by selftest_scope (83 steps, 'MODE: SCOPED -- 83 step(s) run'); replayed 86 steps incl. launcher and 5 waiters, all rc 0 except 'drift' rc=1, a trace-only step (if: env.SELFTEST_TRACE != '', set only on push) that CI skips on a PR; my replay ran it by mistake, so it is excluded
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

FAIL: tests/entities.py reported '1 of 3165 ENTITY CHECKS FAILED' (run.log line 14932). I could not identify the one failing check: the log has no unmatched FAIL line for it. The entities block also printed FAIL lines from its own mutation controls (a3, a4, a6, a8, hb:positive_control...), which are expected.
CAVEAT: the entities run took 1092s (03:42:36-04:00:48) because my instrument self-test replay (86 steps) ran concurrently with run.sh, so timing-sensitive checks (hb:positive_control) may be load-induced. An attempted alone re-run failed at import (No module named 'homeassistant'; I used the wrong interpreter), so it says nothing. Not re-confirmed; a re-run of entities.py alone is needed to settle it.
stress.py did not run (scoped out), so no stress alone-run.

---- last 60 lines of run.log ----

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 870a610b01925eacfc0f9cba97b60791ba08c83c
       5s  python3 tests/closure.py selftest
    1000s  python3 tests/features.py
     692s  python3 tests/features_plan.py
      37s  python3 tests/features_surface.py
      24s  python3 tests/features_inputs.py
      16s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1092s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     213s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
      26s  python3 tests/config_flow_steps.py
       2s  python3 tests/assistant.py
      28s  python3 tests/structure.py
      24s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       2s  python3 tests/debug_collect.py
     120s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     372s  python3 tests/env_drift.py --all 870a610b01925eacfc0f9cba97b60791ba08c83c
      58s  python3 tests/arch_score_head.py
     230s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     134s  node tests/card.mjs
       6s  node tests/card_drift.mjs 870a610b01925eacfc0f9cba97b60791ba08c83c
     152s  python3 tests/harness_headers.py
    3471s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/boost_drift_replay.py did NOT run -- no changed file is in its measured closure (closure: 129 files)
  tests/cycle_lane.py      did NOT run -- no changed file is in its measured closure (closure: 128 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/guard_pins.py      did NOT run -- no changed file is in its measured closure (closure: 131 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/solar_alignment.py did NOT run -- no changed file is in its measured closure (closure: 127 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 58 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/wood_advisor.py    did NOT run -- no changed file is in its measured closure (closure: 133 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

TOKENS input_tokens=272 output_tokens=49239 cache_creation_input_tokens=294328 cache_read_input_tokens=6456239 turns=138
METER started=2026-12-17T03:10:50Z finished=2026-12-17T04:19:07Z wall_s=4097 logs_bytes=5623476 model=claude-sonnet-5-5
