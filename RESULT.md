head=64a1995a3e108a0ae20d2532898ac2d795907721
target=64a1995a3e108a0ae20d2532898ac2d795907721
main=a4f1fc60c8d2616b9f907cb80559abdf926a13e3
merged-tree=acf759e117a060d38da988617d2c951670de8fdd
run.sh rc=1 MODE: SCOPED -- 28 script(s) run, 14 scoped out.
selftests rc=0 83 selected steps of 128 (tools/ci/selftest_scope.py select) plus launch and unread, replayed from governance.yml at the merged tree
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

NOTES
- run.sh (scoped, run alone after the self-test replay finished): 1 TEST SCRIPT(S) FAILED = tests/entities.py (1056 s), '1 of 3167 ENTITY CHECKS FAILED'. The failing check, from the line that reads FAIL in that run's log: 'A5 walks _OPTION_PAGES plus every menu, not a carried 23' with src_has_23=False (a companion line 'FAIL a5:pages_ok [raised=[learning:KeyError] ...' appears in both runs and is a null-control print).
- The alone re-run 'env PYTHONPATH=tests/hastub python3 tests/entities.py' (nothing else running): rc=0, 'ALL 3167 ENTITY CHECKS PASSED', and no 'FAIL A5 walks' line. So the failure did not reproduce alone; rc reported above as run.sh's is the full run's own rc=1, the alone rc=0 is stated here, not substituted. The first run of this PR also failed 1 check in entities.py inside run.sh.
- Self-test replay: first pass had prepr/open-pr/pr-args/beatd/update-pr rc=1 at 0 s because my replay omitted the scope step's selftest-scope.txt (replay's fault); re-ran launch + those five + unread with that file written: all rc=0 (prepr 816 s, update-pr 395 s). Every other selected step rc=0 in the first pass.
- structure, policy_lint, brief_lint, owed-reds (rc=0, print only), closure no-copies: all rc=0; no stress.py failure.

last 60 lines of run.sh log:

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only a4f1fc60c8d2616b9f907cb80559abdf926a13e3
       4s  python3 tests/closure.py selftest
     949s  python3 tests/features.py
     694s  python3 tests/features_plan.py
      40s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
      16s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1056s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     208s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
      27s  python3 tests/config_flow_steps.py
       2s  python3 tests/assistant.py
      27s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       2s  python3 tests/debug_collect.py
     106s  python3 tests/finite_boundary.py
       9s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     286s  python3 tests/env_drift.py --all a4f1fc60c8d2616b9f907cb80559abdf926a13e3
      59s  python3 tests/arch_score_head.py
     227s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     102s  node tests/card.mjs
       5s  node tests/card_drift.mjs a4f1fc60c8d2616b9f907cb80559abdf926a13e3
     149s  python3 tests/harness_headers.py
    3369s  TOTAL (3 lane(s))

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

TOKENS input_tokens=168 output_tokens=22589 cache_creation_input_tokens=123296 cache_read_input_tokens=4265597 turns=85
METER started=2026-12-17T04:25:48Z finished=2026-12-17T06:50:10Z wall_s=8662 logs_bytes=5928722 model=claude-sonnet-5-5
