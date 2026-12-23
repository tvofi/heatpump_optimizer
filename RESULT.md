head=7f5b19fa51029e15411e32798a23b071a93a16de
target=HEAD
main=ed93672c04138000de371b57df5c5c09f228bab3
merged-tree=33e1c6cce94ac8733e7193d44e643490a3b12cf0
run.sh rc=<not finished at STOP> MODE: SCOPED -- 41 script(s) run, 3 scoped out.
selftests rc=<not finished at STOP> 12 of 83 steps run, all rc=0 so far (launch, policy-lint-mutants, fragment-check, lane-skip-decision, probe-bridge, plan-public, toolchain, round-metrics, session-yield, plant-recall, owner-only-launcher); remaining steps not run
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: INCOMPLETE

Reds seen so far: none. run.sh was still running at STOP (last line: python3 tests/arch_score_head.py ok); the self-test replay had not finished; app-approval and verdict-bus self-tests were deferred until run.sh finished and did not run. Ordered by the orchestrator's STOP at the time.

Notes: model field carries no model identifier per session policy; PREPR_SKIP variables were unset for self-test steps per brief step 3b; the owner ruling asks prepr/open_pr/update_pr/handoff_push to run scoped, and that conflicts with the unset instruction for self-tests (not resolved here).

--- last 60 lines of run.log (run.sh not finished) ---
      RUN   tests/deployment_shape.py
      RUN   tests/doc_claims.py
      RUN   tests/edge.py
      RUN   tests/entities.py (its tests/closures.json entry changed)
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
      RUN   tests/frontend.py
      RUN   tests/golden.py
      RUN   tests/guard_pins.py
      RUN   tests/harness_headers.py
      RUN   tests/manual_plan.py
      RUN   tests/md_tables.mjs
      RUN   tests/open_meteo.py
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
      SKIP  tests/ha_contract.py  (closure: 40 files, no changed file is in its measured closure)
      SKIP  tests/layout.py  (closure: 3 files, no changed file is in its measured closure)

  A skipped script is a claim that no changed file is in its measured
  closure. The claim is re-checked by the FULL unscoped suite that runs
  on every push to main, so a wrong closure turns main red within one
  gate. Set GATE_SCOPE=full to run everything here and now.

########## 3 lanes in parallel: units golden e2e ##########
  [16:32:19] start  python3 tests/env_drift.py --claims-only ed93672c04138000de371b57df5c5c09f228bab3
  [16:32:19] start  python3 tests/validate.py
  [16:32:19] start  python3 tests/env_drift.py --all ed93672c04138000de371b57df5c5c09f228bab3
  [16:32:19] ok     python3 tests/env_drift.py --claims-only ed93672c04138000de371b57df5c5c09f228bab3 (0s)
  [16:32:19] start  python3 tests/closure.py selftest
  [16:32:23] ok     python3 tests/closure.py selftest (4s)
  [16:32:23] start  python3 tests/features.py
  [16:33:05] ok     python3 tests/validate.py (46s)
  [16:33:05] start  python3 tests/edge.py
  [16:35:02] ok     python3 tests/edge.py (117s)
  [16:35:02] start  python3 tests/backtest.py
  [16:37:45] ok     python3 tests/backtest.py (163s)
  [16:37:45] start  python3 tests/boost_drift_replay.py
  [16:42:06] ok     python3 tests/env_drift.py --all ed93672c04138000de371b57df5c5c09f228bab3 (587s)
  [16:42:06] start  python3 tests/arch_score_head.py
  [16:43:36] ok     python3 tests/arch_score_head.py (90s)
  [16:44:09] ok     python3 tests/boost_drift_replay.py (384s)
  [16:44:09] start  python3 tests/optimality.py
TOKENS input_tokens=82 output_tokens=22217 cache_creation_input_tokens=80334 cache_read_input_tokens=3124679 turns=41
METER started=2026-12-23T16:27:32Z finished=2026-12-23T16:44:12Z wall_s=1000 logs_bytes=79023 model=unnamed
