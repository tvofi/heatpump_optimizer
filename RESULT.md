head=9705b427610b79318c30eb2a4a0946118ff8ba01
target=9705b427610b79318c30eb2a4a0946118ff8ba01
main=7c4763c024278bf0069601d5aa0c47791942471e
merged-tree=e4f2e9fdef7143c721a908b1e938b1e99276ba98
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tests/run.sh changes the gate itself); 2 scripts FAILED in the run: tests/env_drift.py --all (rc 1, see below) and tests/stress.py (1 of 123 checks, 'its report costs less than one reference solve', report 104.5 ms vs 84.4 ms, measured while my self-test replay shared the box; re-run ALONE under the gate lease: rc=0, ALL 123 STRESS CHECKS PASSED)
selftests rc=0 the scope selected 90 steps (all gated ids selftest_scope selects for 8753aa6d..9705b427), plus launch/unread; 85 first-pass lines, 80 rc=0; the five waiter steps (prepr, open-pr, pr-args, beatd, update-pr) failed 0s in the first pass because my replay had not written selftest-scope.txt (replay fault, not the PR) and were re-run in full: launch, prepr 1406s, open-pr, pr-args, beatd, update-pr, unread all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (empty output)
VERDICT: FAIL

## env_drift --all 8753aa6d14b1 (rc 1) -- the failure that stands
Run on the merged tree (HEAD + origin/main 7c4763c0), baseline = merge-base 8753aa6d. Output tail:
    interpreter      2c0d5a52c59a
    mode             5cf7504d9781
    numeric_probe    554d2f4cd907
    numpy_build      706d9da04a53
    packages         805216f11c05
    platform         ecef79a0ecd4
    sensitive        541346c5f2b4
==========================================================================
STAMPED WITH CLAIMS: VERSION moves 10.4.11 ->
10.4.12, so this tree is a release stamp, and a stamp moves no
fixture. tests/golden/claimed_drift.txt still claims
  config_flow

Those claims describe the diff of the release being closed, not this
commit. Leaving them makes them the next branch's inherited list and
turns main red for whoever forks it next.

Empty the claim list (keep the '# claims-for:' line at
10.4.12 and any '# may-drift:' lines). tools/release/stamp.py does
this for you, and stamping by hand is what this check exists to catch.

Note: main's own stamp moved VERSION 10.4.11 -> 10.4.12 after the PR's merge base, so the merged tree reads as a stamped release while tests/golden/claimed_drift.txt still claims config_flow. Whether the PR's own head or only this merge-with-main trips it is not established here.

## stress.py: first run (in run.sh, shared box) 1 of 123 failed; alone-run rc=0.
## harness_headers.py: passed in run.sh (188s).
## Last 60 lines of run.log
  ok   an idle child past the wall cap reports 124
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
       1s  python3 tests/env_drift.py --claims-only 8753aa6d14b1f5391f30697363f9cd96a4e132d9
       4s  python3 tests/closure.py selftest
    1450s  python3 tests/features.py
     887s  python3 tests/features_plan.py
      54s  python3 tests/features_surface.py
      31s  python3 tests/features_inputs.py
      22s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1125s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     250s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      41s  python3 tests/config_flow_steps.py
       2s  python3 tests/assistant.py
      83s  python3 tests/cycle_lane.py
      32s  python3 tests/structure.py
      30s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
      10s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       2s  python3 tests/solar_alignment.py
      14s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     148s  python3 tests/finite_boundary.py
      11s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
       6s  python3 tests/env_drift.py --all 8753aa6d14b1f5391f30697363f9cd96a4e132d9
    1875s  python3 tests/arch_score.py
      68s  python3 tests/arch_score_head.py
     105s  python3 tests/validate.py
     178s  python3 tests/edge.py
     134s  python3 tests/backtest.py
     370s  python3 tests/boost_drift_replay.py
     338s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     158s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       7s  node tests/card_drift.mjs 8753aa6d14b1f5391f30697363f9cd96a4e132d9
     926s  python3 tests/stress.py
     188s  python3 tests/harness_headers.py
    5342s  TOTAL (3 lane(s))

2 TEST SCRIPT(S) FAILED

TOKENS input_tokens=459 output_tokens=84184 cache_creation_input_tokens=449344 cache_read_input_tokens=12998338 turns=231
METER started=2026-12-16T17:52:46Z finished=2026-12-16T19:41:45Z wall_s=6539 logs_bytes=5064136 model=claude-sonnet-5-5
