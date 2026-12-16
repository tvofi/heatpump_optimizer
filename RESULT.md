head=752b46c2ccbba75713a57d595ad6432c6f52a9a8
target=HEAD
main=9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
merged-tree=99501df2ac77c96d80219b6a1609fc7c74a53b8c
run.sh rc=1 MODE: SCOPED -- 36 script(s) run, 5 scoped out. (FAILED: tests/stress.py, 894s)
selftests rc=0 RAN 86 FAILED 0 SKIPPED 53 (second replay, /root/ciproxy-logs/replay2/driver.log; the 83 selected ids plus launch, scope, unread)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## run.sh rc=1: last 60 lines of /root/ciproxy-logs/runsh.log
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
       5s  python3 tests/closure.py selftest
    1336s  python3 tests/features.py
     854s  python3 tests/features_plan.py
      60s  python3 tests/features_surface.py
      32s  python3 tests/features_inputs.py
      21s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1331s  python3 tests/entities.py
      18s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     255s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      38s  python3 tests/config_flow_steps.py
      77s  python3 tests/cycle_lane.py
      32s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      11s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     137s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     488s  python3 tests/env_drift.py --all 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
      85s  python3 tests/arch_score_head.py
      52s  python3 tests/validate.py
      76s  python3 tests/edge.py
     138s  python3 tests/backtest.py
     361s  python3 tests/boost_drift_replay.py
     290s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     135s  node tests/card.mjs
       7s  node tests/card_drift.mjs 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
     894s  python3 tests/stress.py
     192s  python3 tests/harness_headers.py
    5349s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

## notes
- stress.py: the gate reported FAILED after 894 s. No stress log was retained in /tmp/hpo-gate-RCa5wD. Direct reruns of tests/stress.py under /opt/hpo/venv-ci/bin/python3 (no homeassistant) and /opt/hpo/venv-ha/bin/python3 (no scipy) failed at import, so the failing check is not identified here.
- Replay 1 (/root/ciproxy-logs/replay/) reported 6 FAILs (verdict-bus, prepr, open-pr, pr-args, beatd, update-pr). Cause: the replay driver ran launch before scope, so the detached self-tests never started. Fixed in replay 2; replay 2 is the result above. verdict-bus passed in replay 2 (in replay 1 one null-control check, P354, failed).

TOKENS input_tokens=264 output_tokens=43918 cache_creation_input_tokens=158174 cache_read_input_tokens=14137930 turns=131
METER started=2026-12-16T14:20:46Z finished=2026-12-16T16:00:55Z wall_s=6009 logs_bytes=3667353 model=claude-haiku-5-5
