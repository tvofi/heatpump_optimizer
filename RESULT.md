head=c63c4430aaf839f9a15abc7d89b76a32af4c30fb
target=c63c4430aaf839f9a15abc7d89b76a32af4c30fb
main=7bf6b58b01cadd64932a6dca8465409a5f97a8c6
merged-tree=17cca568c271377fd5af62a8e3b3b58662f49c59
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/workflows/tests.yml changes the gate itself) ; only FAILED script: tests/env_drift.py --all (stamped-with-claims, see below); tests/stress.py ok (730s, ran while the self-test replay's waiters were also running)
selftests rc=0 87 selected steps replayed (selftest_scope select --base merge-base: MODE: SCOPED -- 87 step(s) run); push-only 'drift' step not applicable. Replay note: my first replay omitted the scope step's selftest-scope.txt, so the five bg waiters failed for that replay fault; launch+prepr,open-pr,pr-args,beatd,update-pr re-run with it: all rc=0; every other step rc=0 in the first replay
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

## env_drift.py --all rc=1 -- STAMPED WITH CLAIMS
VERSION on main is 10.4.16 (release stamp) while tests/golden/claimed_drift.txt on main still lists claims (config_flow, coord_*, legionella_due*). The PR's diff against origin/main touches neither VERSION nor either claim file (git diff origin/main HEAD -- those files is empty), so this red is inherited from main's state, not introduced by the PR. Output tail:
    interpreter      2c0d5a52c59a
    mode             5cf7504d9781
    numeric_probe    554d2f4cd907
    numpy_build      706d9da04a53
    packages         805216f11c05
    platform         9e840c081387
    sensitive        541346c5f2b4
==========================================================================
STAMPED WITH CLAIMS: VERSION moves 10.4.15 ->
10.4.16, so this tree is a release stamp, and a stamp moves no
fixture. tests/golden/claimed_drift.txt still claims
  config_flow, coord_all_features, coord_dhw, coord_grid_fee,
  coord_minimal, coord_pv_forecast_sensor, coord_two_zone,
  legionella_due, legionella_due_low_setpoint

Those claims describe the diff of the release being closed, not this
commit. Leaving them makes them the next branch's inherited list and
turns main red for whoever forks it next.

Empty the claim list (keep the '# claims-for:' line at
10.4.16 and any '# may-drift:' lines). tools/release/stamp.py does
this for you, and stamping by hand is what this check exists to catch.

## run.sh log tail (60)
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 1a50e099de2c2955cd79d06721002e18b7d9e1fc
       6s  python3 tests/closure.py selftest
    1322s  python3 tests/features.py
     812s  python3 tests/features_plan.py
      46s  python3 tests/features_surface.py
      28s  python3 tests/features_inputs.py
      16s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1114s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     224s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      34s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      67s  python3 tests/cycle_lane.py
      36s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     107s  python3 tests/finite_boundary.py
      10s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
      11s  python3 tests/env_drift.py --all 1a50e099de2c2955cd79d06721002e18b7d9e1fc
    1780s  python3 tests/arch_score.py
      63s  python3 tests/arch_score_head.py
      44s  python3 tests/validate.py
      60s  python3 tests/edge.py
     113s  python3 tests/backtest.py
     332s  python3 tests/boost_drift_replay.py
     318s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     169s  node tests/card.mjs
       0s  node tests/setup_qa_render.mjs
       8s  node tests/card_drift.mjs 1a50e099de2c2955cd79d06721002e18b7d9e1fc
     730s  python3 tests/stress.py
     158s  python3 tests/harness_headers.py
    4784s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
TOKENS input_tokens=241 output_tokens=35695 cache_creation_input_tokens=205687 cache_read_input_tokens=5443938 turns=121
METER started=2026-12-18T11:37:14Z finished=2026-12-18T13:26:37Z wall_s=6563 logs_bytes=4854276 model=claude-sonnet-5-5
