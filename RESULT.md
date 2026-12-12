head=6dc14ad891ec7ecaf1a8dd8756d500773fac6617
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=f2af29ea2db859930edbaf95f3971cfb5cffc8d7
run.sh rc=INCOMPLETE (pending) MODE: SCOPED -- 43 step(s) run
selftests rc=INCOMPLETE (20 of 43 step runs finished, 0 nonzero) the 43 scoped steps from selftest_scope.py select
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Reason: env failure, not a pass. tests/run.sh (GATE_SCOPE=auto) has been at tests/entities.py for over 14 minutes (process 2397, about 8.5 min CPU, no output since features_surface.py). The gate did not complete, so no gate rc exists. Self-tests stopped at dependency-graph-census/regret-oracle waiting on the gate lock held by run.sh-990. Lint and structure checks passed.

--- tail of run_sh.log (last 60 lines)
  changed files (2), measured against the recorded closures in tests/closures.json:
      dev/programme/delivery/4259.md
      tests/features_surface.py

      RUN   tests/doc_claims.py
      RUN   tests/entities.py
      RUN   tests/features_surface.py

      SKIP  tests/arch_score.py  (closure: 166 files, no changed file is in its measured closure)
      SKIP  tests/arch_score_head.py  (closure: 165 files, no changed file is in its measured closure)
      SKIP  tests/backtest.py  (closure: 52 files, no changed file is in its measured closure)
      SKIP  tests/block_duty.py  (closure: 149 files, no changed file is in its measured closure)
      SKIP  tests/boost_drift_replay.py  (closure: 126 files, no changed file is in its measured closure)
      SKIP  tests/boost_duration.py  (closure: 138 files, no changed file is in its measured closure)
      SKIP  tests/card.mjs  (closure: 144 files, no changed file is in its measured closure)
      SKIP  tests/card_drift.mjs  (closure: 142 files, no changed file is in its measured closure)
      SKIP  tests/config_flow_steps.py  (closure: 169 files, no changed file is in its measured closure)
      SKIP  tests/cycle_lane.py  (closure: 125 files, no changed file is in its measured closure)
      SKIP  tests/debug_collect.py  (closure: 138 files, no changed file is in its measured closure)
      SKIP  tests/deployment_shape.py  (closure: 164 files, no changed file is in its measured closure)
      SKIP  tests/edge.py  (closure: 50 files, no changed file is in its measured closure)
      SKIP  tests/env_drift.py  (closure: 234 files, no changed file is in its measured closure)
      SKIP  tests/features.py  (closure: 186 files, no changed file is in its measured closure)
      SKIP  tests/features_actuation.py  (closure: 144 files, no changed file is in its measured closure)
      SKIP  tests/features_cycle.py  (closure: 123 files, no changed file is in its measured closure)
      SKIP  tests/features_inputs.py  (closure: 125 files, no changed file is in its measured closure)
      SKIP  tests/features_model.py  (closure: 155 files, no changed file is in its measured closure)
      SKIP  tests/features_plan.py  (closure: 155 files, no changed file is in its measured closure)
      SKIP  tests/finite_boundary.py  (closure: 152 files, no changed file is in its measured closure)
      SKIP  tests/frontend.py  (closure: 6 files, no changed file is in its measured closure)
      SKIP  tests/golden.py  (closure: 236 files, no changed file is in its measured closure)
      SKIP  tests/guard_pins.py  (closure: 127 files, no changed file is in its measured closure)
      SKIP  tests/ha_contract.py  (closure: 37 files, no changed file is in its measured closure)
      SKIP  tests/harness_headers.py  (closure: 451 files, no changed file is in its measured closure)
      SKIP  tests/layout.py  (closure: 3 files, no changed file is in its measured closure)
      SKIP  tests/manual_plan.py  (closure: 145 files, no changed file is in its measured closure)
      SKIP  tests/md_tables.mjs  (closure: 10 files, no changed file is in its measured closure)
      SKIP  tests/open_meteo.py  (closure: 4 files, no changed file is in its measured closure)
      SKIP  tests/optimality.py  (closure: 52 files, no changed file is in its measured closure)
      SKIP  tests/plan_view.py  (closure: 130 files, no changed file is in its measured closure)
      SKIP  tests/solar_alignment.py  (closure: 124 files, no changed file is in its measured closure)
      SKIP  tests/stress.py  (closure: 57 files, no changed file is in its measured closure)
      SKIP  tests/structure.py  (closure: 121 files, no changed file is in its measured closure)
      SKIP  tests/typing_ruler.py  (closure: 121 files, no changed file is in its measured closure)
      SKIP  tests/validate.py  (closure: 50 files, no changed file is in its measured closure)
      SKIP  tests/wood_advisor.py  (closure: 130 files, no changed file is in its measured closure)

  A skipped script is a claim that no changed file is in its measured
  closure. The claim is re-checked by the FULL unscoped suite that runs
  on every push to main, so a wrong closure turns main red within one
  gate. Set GATE_SCOPE=full to run everything here and now.

########## 3 lanes in parallel: units golden e2e ##########
  [20:46:03] start  python3 tests/env_drift.py --claims-only cd983524fb22e34b93f3c1b56491194a10caefcb
  [20:46:04] ok     python3 tests/env_drift.py --claims-only cd983524fb22e34b93f3c1b56491194a10caefcb (1s)
  [20:46:04] start  python3 tests/closure.py selftest
  [20:46:08] ok     python3 tests/closure.py selftest (4s)
  [20:46:08] start  python3 tests/features_surface.py
  [20:46:44] ok     python3 tests/features_surface.py (36s)
  [20:46:44] start  python3 tests/entities.py

--- selftest driver log (last 60 lines)
ids 43 mapped 43 unmapped []
policy-lint-mutants rc=0 bytes=5002
fragment-check rc=0 bytes=1307
probe-bridge rc=0 bytes=1000
owner-only-launcher rc=0 bytes=11585
owner-only-channel rc=0 bytes=4867
field-coverage rc=0 bytes=2717
push-script-decisions rc=0 bytes=5266
app-push rc=0 bytes=15829
app-approval rc=0 bytes=21664
dependency-graph-census rc=0 bytes=1324
verdict-bus rc=0 bytes=25019
budget-raise-gate rc=0 bytes=19532
codeql-leg-scope rc=0 bytes=6720
temp-or-machine-path rc=0 bytes=2671
bare-array-expansion rc=0 bytes=105
push-names-the-host rc=0 bytes=10254
orchestrator-tick rc=0 bytes=107
critical-path-and-flow rc=0 bytes=2935
body-patch rc=0 bytes=12210
regret-oracle rc=0 bytes=92

METER started=2026-12-12T20:43:46Z finished=2026-12-12T21:00:17Z wall_s=991 logs_bytes=200168 model=claude-haiku-5-5
