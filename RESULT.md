head=83fc71910cb523be806a0f96af9a3bd511017a43
target=HEAD
main=ed8258cbcfa9aec655f749244a0d218d11e0afd2
merged-tree=54bd03f5b0caf8af76255ae1f85f6e1406b3fa7b
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=1 83 selected step(s) run (selftest_scope select, base ed8258cb); 78 pass, 5 fail: prepr, open-pr, pr-args, beatd, update-pr
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
Notes: (1) run.sh: "1 TEST SCRIPT(S) FAILED" = tests/entities.py (FAILED after 1053 s, cause not diagnosed from the gate log; a rerun with PYTHON=/opt/hpo/venv-ci/bin/python3 died at import: No module named 'homeassistant' (tests/harness.py:31), an environment failure, so that rerun proves nothing about the gate's failure). (2) selftests: the 5 FAILs all read "No such file: /root/runner-temp/bg/lib.sh" -- an ungated launch step (9 ungated steps, not run by this seat's runner) creates it; env failure of the seat's runner, not a verdict on the code. (3) An earlier run of the 83 steps (RUNNER_TEMP was the inherited /opt/hpo/runner-temp, absent here) had 55 such environment failures; superseded by the rerun above.
Tails follow (last 60 lines of each nonzero log).
----
=== 3a gate tail (rc=1) ===

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only ed8258cbcfa9aec655f749244a0d218d11e0afd2
       6s  python3 tests/closure.py selftest
    1128s  python3 tests/features.py
     546s  python3 tests/features_plan.py
      51s  python3 tests/features_surface.py
      28s  python3 tests/features_inputs.py
      17s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1053s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     204s  python3 tests/doc_claims.py
       0s  python3 tests/wood_advisor.py
      29s  python3 tests/config_flow_steps.py
      61s  python3 tests/cycle_lane.py
      25s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     102s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     404s  python3 tests/env_drift.py --all ed8258cbcfa9aec655f749244a0d218d11e0afd2
      59s  python3 tests/arch_score_head.py
      44s  python3 tests/validate.py
      86s  python3 tests/edge.py
     100s  python3 tests/backtest.py
     265s  python3 tests/boost_drift_replay.py
     246s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     124s  node tests/card.mjs
       6s  node tests/card_drift.mjs ed8258cbcfa9aec655f749244a0d218d11e0afd2
     592s  python3 tests/stress.py
     146s  python3 tests/harness_headers.py
    4059s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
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
rc=1
=== selftest prepr tail ===
bash: line 1: /root/runner-temp/bg/lib.sh: No such file or directory
=== selftest open-pr tail ===
bash: line 2: /root/runner-temp/bg/lib.sh: No such file or directory
=== selftest pr-args tail ===
bash: line 2: /root/runner-temp/bg/lib.sh: No such file or directory
=== selftest beatd tail ===
bash: line 2: /root/runner-temp/bg/lib.sh: No such file or directory
=== selftest update-pr tail ===
bash: line 2: /root/runner-temp/bg/lib.sh: No such file or directory
=== entities rerun (PYTHON=venv-ci) tail ===
Traceback (most recent call last):
  File "/root/ci-4308/tests/entities.py", line 48, in <module>
    from harness import (
    ...<11 lines>...
    )
  File "/root/ci-4308/tests/harness.py", line 31, in <module>
    from homeassistant.config_entries import ConfigEntry, ConfigEntryState
ModuleNotFoundError: No module named 'homeassistant'
rc=1
----
TOKENS input_tokens=368 output_tokens=60856 cache_creation_input_tokens=184283 cache_read_input_tokens=6042893 turns=184
METER started=2026-12-16T09:48:39Z finished=2026-12-16T11:42:50Z wall_s=6851 logs_bytes=2701846 model=claude-haiku-5-5
