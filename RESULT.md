head=28cae1ef670763ce53caef43dd3ec921cc6ff36d
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=697f87b0c1c0ba3bae70187d9929eb65d9ca20b9
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 5 scoped out.
selftests rc=0 launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push merge-main-bot figure-block dependency-graph-census app-verdict-poster budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants app-approval verdict-bus unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes
- The live head was 353959a2278ff5e0f3d51c3452cc728888b84483 when this was pushed: it moved after the checks began, and every result here is for the tested head only.
- The head already contains main, so the merge was a no-op and the merged tree is the head's tree.
- run.sh: 41 TEST SCRIPT(S) PASSED; 4 SCOPED OUT AND NOT RUN. The only FAIL lines in its log are the a3:/a4: arms of a checker's own planted fixtures.
- The self-tests ran in a second worktree at the same merged commit, because policy-lint-mutants writes into its checkout while the gate reads its own. 85 steps including launch and unread; app-approval and verdict-bus ran after run.sh ended.
- owed-reds rc=0: arch-score / arch-score;budget-raise-gate / budget-raise-gate;codeql / Analyze (actions);codeql / Analyze (javascript-typescript);codeql / Analyze (python);gate;governance / env-matrix;governance / policy-docs;governance / wave-script;hassfest / hassfest;pr-contract / pr-contract;tests / arch-instrument;tests / briefs;tests / browser;tests / closure-scope;tests / closures;tests / coverage;tests / coverage-ratchet;tests / fast (3.14);tests / mutation;tests / typing;validate / validate-hacs

Mutation (inbox NOTE 1; not part of the verdict): tests.yml mutation job's command, --scope changed --base origin/main --max 10 --jobs 3 --budget-minutes 120, rc=0
```
  637 unpinned site(s) of 10786 candidate sites, 637 at the ratchet base 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0; the ledger agrees with the deterministic inventory
PIN RE-VERIFICATION: 2 reproduced, 0 not reproduced, 8 not re-verified
  ok    custom_components/heatpump_optimizer/away.py:439 CLAMP_DROP  -- killed by tests/doc_claims.py
  SKIP  custom_components/heatpump_optimizer/comfort_band.py:154 GUARD_OFF  -- skip-budget
  SKIP  custom_components/heatpump_optimizer/comfort_band.py:198 CMP_BOUND  -- skip-budget
  SKIP  custom_components/heatpump_optimizer/coordinator.py:8327 RETURN_DEL  -- skip-budget
  SKIP  custom_components/heatpump_optimizer/coordinator.py:8592 BOOLOP  -- skip-budget
  SKIP  custom_components/heatpump_optimizer/coordinator.py:8592 GUARD_OFF  -- skip-budget
  ok    custom_components/heatpump_optimizer/manual_plan.py:274 CMP_BOUND  -- killed by tests/manual_plan.py
  SKIP  custom_components/heatpump_optimizer/manual_plan.py:431 GUARD_OFF  -- skip-budget
  SKIP  custom_components/heatpump_optimizer/optimizer.py:3085 BOOLOP  -- skip-budget
  SKIP  custom_components/heatpump_optimizer/pump_arbiter.py:1489 RETURN_DEL  -- skip-budget
  0 survivor(s) of 2 evaluated = 0.0%, cap 20.0%
MUTATION TABLE PASSED (partial: 2 evaluated, 0 timed out, 8 not started for the budget, 0 exclusive tails cut)

All 47 new pins, each driven by mutation_table.py --anchor with its own recorded killer: 47 of 47 reproduced
00 rc=0 coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold BOOLOP 23b6e4c8 | tests/guard_pins.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
01 rc=0 coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold CMP_BOUND 23b6e4c8 | tests/guard_pins.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
02 rc=0 coordinator.py:HeatPumpOptimizerCoordinator._guard_floor_hold GUARD_OFF 23b6e4c8 | tests/guard_pins.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
03 rc=0 optimizer.py:OptimizationConfig.get_temp_bounds CMP_BOUND ba56d7b2 | tests/guard_pins.py | PIN RE-VERIFICATION: 2 reproduced, 0 not reproduced, 0 not re-verified
04 rc=0 coordinator.py:HeatPumpOptimizerCoordinator._fixed_mode_action CMP_BOUND 2b8104d0 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
05 rc=0 manual_plan.py:ManualOverride.judge_now BOOLOP 19b90465 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
06 rc=0 manual_plan.py:ManualOverride.judge_now BOOLOP 8e5a6472 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
07 rc=0 manual_plan.py:ManualOverride.judge_now CMP_BOUND 8e5a6472 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
08 rc=0 manual_plan.py:ManualOverride.state_at GUARD_OFF 712e4fc1 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
09 rc=0 manual_plan.py:apply_fixed_pin GUARD_OFF 51dc480e | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
10 rc=0 manual_plan.py:apply_fixed_pin GUARD_OFF e2429337 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
11 rc=0 manual_plan.py:apply_fixed_pin GUARD_OFF e783aafa | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
12 rc=0 manual_plan.py:apply_fixed_pin GUARD_OFF fcf2aaa0 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
13 rc=0 manual_plan.py:apply_fixed_pin RETURN_DEL a8227ccf | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
14 rc=0 manual_plan.py:fixed_duty GUARD_OFF 6ab10d58 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
15 rc=0 manual_plan.py:fixed_duty GUARD_OFF c30b9b79 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
16 rc=0 manual_plan.py:fixed_duty RETURN_DEL 60539261 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
17 rc=0 manual_plan.py:space_held RETURN_DEL e70aea30 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
18 rc=0 pump_arbiter.py:_flow_target GUARD_OFF c369f171 | tests/manual_plan.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
19 rc=0 optimizer.py:OptimizationConfig.get_temp_bounds BOOLOP 4d16fd5d | tests/plan_view.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
20 rc=0 away.py:comfort_lookup RETURN_DEL d2deb2f8 | tests/typing_ruler.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
21 rc=0 away.py:comfort_lookup._at RETURN_DEL b5de4689 | tests/typing_ruler.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
22 rc=0 coordinator.py:HeatPumpOptimizerCoordinator._fixed_mode_action BOOLOP c5de11bb | tests/typing_ruler.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
23 rc=0 coordinator.py:HeatPumpOptimizerCoordinator._fixed_mode_action GUARD_OFF c5de11bb | tests/typing_ruler.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
24 rc=0 coordinator.py:HeatPumpOptimizerCoordinator._manual_plan_state RETURN_DEL b321f196 | tests/typing_ruler.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
25 rc=0 pump_arbiter.py:_leased RETURN_DEL 4d515ee5 | tests/typing_ruler.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
26 rc=0 comfort_band.py:_pair_violations BOOLOP caacf2f0 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
27 rc=0 comfort_band.py:_pair_violations CMP_BOUND 22d40704 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
28 rc=0 comfort_band.py:_pair_violations CMP_BOUND 25c230e1 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
29 rc=0 comfort_band.py:_pair_violations CMP_BOUND 40b25938 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 2 reproduced, 0 not reproduced, 0 not re-verified
30 rc=0 comfort_band.py:_pair_violations CMP_BOUND 646ca739 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
31 rc=0 comfort_band.py:_pair_violations CMP_BOUND caacf2f0 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 2 reproduced, 0 not reproduced, 0 not re-verified
32 rc=0 comfort_band.py:_pair_violations GUARD_OFF 22d40704 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
33 rc=0 comfort_band.py:_pair_violations GUARD_OFF 25c230e1 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
34 rc=0 comfort_band.py:_pair_violations GUARD_OFF 646ca739 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
35 rc=0 comfort_band.py:_pair_violations GUARD_OFF caacf2f0 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
36 rc=0 comfort_band.py:_pair_violations RETURN_DEL bcb32d24 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
37 rc=0 comfort_band.py:violations GUARD_OFF 4acc42f1 | tests/config_flow_steps.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
38 rc=0 pump_arbiter.py:_flow_target BOOLOP c369f171 | tests/features_actuation.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
39 rc=0 pump_arbiter.py:_leased BOOLOP 4d515ee5 | tests/features_actuation.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
40 rc=0 optimizer.py:OptimizationConfig.get_temp_bounds CLAMP_DROP 2c030a92 | tests/features_model.py | PIN RE-VERIFICATION: 2 reproduced, 0 not reproduced, 0 not re-verified
41 rc=0 optimizer.py:OptimizationConfig.get_temp_bounds GUARD_OFF 4d16fd5d | tests/features_model.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
42 rc=0 away.py:solve_bands CLAMP_DROP b68f1438 | tests/features.py | PIN RE-VERIFICATION: 2 reproduced, 0 not reproduced, 0 not re-verified
43 rc=0 away.py:solve_bands GUARD_OFF 028cf3ee | tests/features.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
44 rc=0 pump_arbiter.py:_feedback_on BOOLOP d33d208f | tests/features.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
45 rc=0 pump_arbiter.py:_feedback_on GUARD_OFF d33d208f | tests/features.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
46 rc=0 pump_arbiter.py:_planned_duty GUARD_OFF 4bb6251e | tests/features.py | PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced, 0 not re-verified
```
TOKENS input_tokens=94 output_tokens=22558 cache_creation_input_tokens=152095 cache_read_input_tokens=5234709 turns=48
METER started=2026-12-23T09:30:13Z finished=2026-12-23T13:53:36Z wall_s=15803 logs_bytes=3112287 model=withheld
