head=7b1f0947ca2159b8be743e8eca5fabebeb14143c
target=HEAD
main=f5c94d305a971694f941fb62f3e16fc38a76fc2e
merged-tree=af76e7308676798c9546bcbe3624ff90554ddfae
run.sh rc=1 MODE: SCOPED -- 36 script(s) run, 5 scoped out.
selftests rc=0 selected=82 gated step(s) (MODE: SCOPED -- 82 step(s) run); 84 run incl. ungated; 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Why FAIL
- run.sh: 1 test script failed: tests/stress.py (FAILED after 487 s). Failure line, reproduced alone with the same result (rc=1):
  FAIL no scenario's production calls grew past what its work counts vouch for, on an unchanged plan (round 9)  [heavy_old/winter: 1052679 production calls against the baseline's 1290806 = 0.816x on work the counts vouch at 0.737x, over the 1.05x allowance (thermal_model.py +77856, cop_law.py +9339, dhw_planner.py +8486); summer/1z/dhw/fuse-cap: 293027 production calls against the baseline's 278124 = 1.054x on work the counts vouch at 1.002x, over the 1.05x allowance (thermal_model.py +14081, cop_law.py +344, duty_legs.py +100); summer/2z/dhw: 257308 production calls against the baseline's 238906 = 1.077x on work the counts vouch at 1.007x, over the 1.05x allowance (thermal_model.py +15727, 
- The check is a production-call count against origin/main (f5c94d305a97), on unchanged plans. Scenarios over the 1.05x allowance after work-count adjustment: summer/1z/dhw/fuse-cap, summer/2z/dhw, summer/2z/dhw/pin-off (and others listed above; full text in stress_rerun.log).
- Note: under CI's pull_request event with a scoped gate, lane_stress skips stress.py by name (#3885, HPO_CI_EVENT=pull_request). This seat ran it as a local run, so it executed. The push to main runs it under GATE_SCOPE=full.
- Environment: run.sh exports PYTHONPATH=tests/hastub; the stress rerun used the same path. No env failure was seen.
- Selftest selection: `select --base origin/main --head HEAD` in the merged worktree.

## Tail of runsh.log (run.sh rc=1)
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only f5c94d305a971694f941fb62f3e16fc38a76fc2e
       6s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1174s  /opt/hpo/venv-ci/bin/python3 tests/features.py
     347s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      51s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      28s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
       8s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
    1136s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      16s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     193s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      35s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
      52s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      31s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      31s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
       7s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      11s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     135s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
       9s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       3s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     583s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all f5c94d305a971694f941fb62f3e16fc38a76fc2e
      68s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
      87s  /opt/hpo/venv-ci/bin/python3 tests/validate.py
      98s  /opt/hpo/venv-ci/bin/python3 tests/edge.py
     116s  /opt/hpo/venv-ci/bin/python3 tests/backtest.py
     354s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
     165s  /opt/hpo/venv-ci/bin/python3 tests/optimality.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
     135s  node tests/card.mjs
       7s  node tests/card_drift.mjs f5c94d305a971694f941fb62f3e16fc38a76fc2e
     487s  /opt/hpo/venv-ci/bin/python3 tests/stress.py
     155s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    3926s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
TOKENS input_tokens=252 output_tokens=41812 cache_creation_input_tokens=140001 cache_read_input_tokens=15550495 turns=126
METER started=2026-12-13T06:14:55Z finished=2026-12-13T07:33:06Z wall_s=4691 logs_bytes=1908457 model=withheld-not-recorded-in-pushed-artifacts
