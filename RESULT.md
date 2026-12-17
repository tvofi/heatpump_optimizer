head=ad0a2e212725ffdc7de9e5e3563f1243baa216a4
target=ad0a2e212725ffdc7de9e5e3563f1243baa216a4
main=1a50e099de2c2955cd79d06721002e18b7d9e1fc
merged-tree=e0f7052a3f03e68d1fa4d13dfefa5b1c0e1201d5
run.sh rc=1 MODE: SCOPED -- 36 script(s) run, 6 scoped out. (only tests/stress.py FAILED: sweep CPU 129.1 s vs 1.8 s reference = 70.13x over the 68.54x budget; 1 of 123 stress checks; run.sh run beside the self-test replay, then re-run alone: rc=1, same single FAIL, 70.13x vs 68.54x)
selftests rc=1 84 steps replayed (selected: SCOPED -- 83 steps, + launch); only prepr failed first time (rc 2: 607 passed, 1 failed: 'a second run in the hour reads the branch tip alone ... got 0::2, wanted 0::1', run beside the gate); prepr re-run ALONE rc=0 (608 passed, 0 failed); all other steps rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (printed only)
VERDICT: FAIL

Note: first alone stress attempt failed at import (my replay lacked run.sh's PYTHONPATH=tests/hastub, env failure); the second alone run, with it, is the figure above. Whether 70.13x vs 68.54x is machine noise or a regression on this head is not determined here.

--- stress.py FAIL lines (alone run) ---
178:  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [129.1 s of solver CPU vs 1.8 s of reference CPU = 70.13x, over the 68.54x budget]
213:1 of 123 STRESS CHECKS FAILED
--- run.sh log tail 60 ---

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 9700a28d8b56671e0ee926c029df3eb1c675c69c
       5s  python3 tests/closure.py selftest
    1348s  python3 tests/features.py
     874s  python3 tests/features_plan.py
      69s  python3 tests/features_surface.py
      42s  python3 tests/features_inputs.py
      22s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1262s  python3 tests/entities.py
      18s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     248s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      37s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      80s  python3 tests/cycle_lane.py
      35s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      13s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     130s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     504s  python3 tests/env_drift.py --all 9700a28d8b56671e0ee926c029df3eb1c675c69c
      79s  python3 tests/arch_score_head.py
      65s  python3 tests/validate.py
     101s  python3 tests/edge.py
     124s  python3 tests/backtest.py
     353s  python3 tests/boost_drift_replay.py
     306s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     151s  node tests/card.mjs
       6s  node tests/card_drift.mjs 9700a28d8b56671e0ee926c029df3eb1c675c69c
     880s  python3 tests/stress.py
     229s  python3 tests/harness_headers.py
    5353s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 39 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

TOKENS input_tokens=330 output_tokens=43813 cache_creation_input_tokens=198891 cache_read_input_tokens=9377371 turns=170
METER started=2026-12-17T14:23:06Z finished=2026-12-17T16:29:11Z wall_s=7565 logs_bytes=2952197 model=claude-sonnet-5-5
