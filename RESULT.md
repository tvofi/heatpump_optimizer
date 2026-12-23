head=ea1c5325e21dffadca1f80ff5b648130a806c64d
target=HEAD
main=0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
merged-tree=d3fac3d644f50ea9ed4b4d19d33d31be8d2fd326
run.sh rc=UNKNOWN (incomplete: log ends at 'start python3 tests/boost_drift_replay.py' with no completion line; no live gate process found; MODE line not confirmed)
selftests rc=UNKNOWN (replay of 83 selected steps stalled after policy-lint-mutants started; completed: scope, launch)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL (incomplete: the gate and the self-test replay did not finish; no PASS can be stated)

--- last 60 lines of runsh.log ---
      RUN   tests/config_flow_steps.py
      RUN   tests/cycle_lane.py
      RUN   tests/debug_collect.py
      RUN   tests/deployment_shape.py
      RUN   tests/doc_claims.py
      RUN   tests/edge.py
      RUN   tests/entities.py
      RUN   tests/env_drift.py
      RUN   tests/features.py
      RUN   tests/features_actuation.py
      RUN   tests/features_cycle.py
      RUN   tests/features_dhw.py
      RUN   tests/features_inputs.py
      RUN   tests/features_model.py
      RUN   tests/features_plan.py
      RUN   tests/features_surface.py
      RUN   tests/finite_boundary.py
      RUN   tests/golden.py
      RUN   tests/guard_pins.py
      RUN   tests/harness_headers.py
      RUN   tests/manual_plan.py
      RUN   tests/md_tables.mjs
      RUN   tests/optimality.py
      RUN   tests/plan_view.py
      RUN   tests/card.mjs
      RUN   tests/card_drift.mjs
      RUN   tests/solar_alignment.py
      RUN   tests/stress.py
      RUN   tests/structure.py
      RUN   tests/typing_ruler.py
      RUN   tests/validate.py
      RUN   tests/wood_advisor.py

      SKIP  tests/arch_score.py  (closure: 166 files, no changed file is in its measured closure)
      SKIP  tests/frontend.py  (closure: 6 files, no changed file is in its measured closure)
      SKIP  tests/ha_contract.py  (closure: 40 files, no changed file is in its measured closure)
      SKIP  tests/layout.py  (closure: 3 files, no changed file is in its measured closure)
      SKIP  tests/open_meteo.py  (closure: 5 files, no changed file is in its measured closure)

  A skipped script is a claim that no changed file is in its measured
  closure. The claim is re-checked by the FULL unscoped suite that runs
  on every push to main, so a wrong closure turns main red within one
  gate. Set GATE_SCOPE=full to run everything here and now.

########## 3 lanes in parallel: units golden e2e ##########
  [14:03:33] start  python3 tests/env_drift.py --claims-only 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
  [14:03:33] start  python3 tests/env_drift.py --all 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
  [14:03:33] start  python3 tests/validate.py
  [14:03:33] ok     python3 tests/env_drift.py --claims-only 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d (0s)
  [14:03:33] start  python3 tests/closure.py selftest
  [14:03:38] ok     python3 tests/closure.py selftest (5s)
  [14:03:39] start  python3 tests/features.py
  [14:04:37] ok     python3 tests/validate.py (64s)
  [14:04:37] start  python3 tests/edge.py
  [14:05:46] ok     python3 tests/edge.py (69s)
  [14:05:46] start  python3 tests/backtest.py
  [14:07:51] ok     python3 tests/backtest.py (125s)
  [14:07:51] start  python3 tests/boost_drift_replay.py
  [14:13:12] ok     python3 tests/env_drift.py --all 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d (579s)
  [14:13:12] start  python3 tests/arch_score_head.py
--- progress.txt ---
STEP owed_reds rc=0 1s
STEP closure_no_copies rc=0 18s
STEP structure rc=0 47s
STEP scope rc=0 0s
STEP scope rc=0 0s
STEP launch rc=0 0s
STEP policy_lint rc=0 brief_lint rc=0 273s
STEP policy-lint-mutants rc=0 349s
STEP fragment-check rc=0 0s
STEP lane-skip-decision rc=0 0s
STEP probe-bridge rc=0 0s
STEP plan-public rc=0 1s
STEP toolchain rc=0 1s
TOKENS input_tokens=78 output_tokens=28400 cache_creation_input_tokens=107811 cache_read_input_tokens=2892259 turns=39
METER started=2026-12-23T13:58:20Z finished=2026-12-23T14:13:26Z wall_s=906 logs_bytes=54101 model=claude-haiku-5-5
