head=8f4b36f27161aba85521212acdd09828ba5b1a11
target=8f4b36f27161aba85521212acdd09828ba5b1a11
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=5c98f7d3cccdfd67b53da1e16fca801d3122561b
run.sh rc=1 MODE: SCOPED -- 37 script(s) run, 7 scoped out.
selftests rc=0 scope launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Gate FAILED scripts
```
  [03:28:36] FAILED /opt/hpo/venv-ci/bin/python3 tests/entities.py (1274s)
  [03:40:33] FAILED /opt/hpo/venv-ci/bin/python3 tests/class_ratchet.py (59s)
```

## Notes
- `ComfortLearner.observe_quiet_period` (comfort_learning.py:177, called at coordinator.py:10694) is added by this PR and absent from main. The learner-seam census in tests/entities.py reports it as `unlisted`; the two "controls" checks fail on the same unlisted seam.
- The container restarted at about 02:26Z and killed the first gate and self-test runs part-way, with no failure logged. Both were re-run from zero on the same merged tree; every rc here is from the complete second runs. The interrupted logs count in logs_bytes.
- Self-tests ran in a second worktree at the same merged commit, because some of them write into the checkout the gate was reading. `scope` ran just before `launch`, which reads its output.
- The METER model field is left unrecorded: this session's own rules keep model identifiers out of anything pushed.
- `tests/class_ratchet.py`: origin/main c2f41ca8 passes it (rc 0, failed=0), run after the gate. The two seams this PR adds are both in `HeatPumpOptimizerCoordinator.record_setpoint_override` (coordinator.py), quoted below.
- `tests/stress.py` passed inside the gate, with the self-tests already finished, so no alone re-run was needed.

## entities.py: the failing block
```
-- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
  FAIL R11 N-confounded-learner barrier: the census returns 316 seams (consumer arm 137, mutator arm 116, tripwire 132), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=316 live=['unlisted: comfort_learning.py::ComfortLearner.observe_quiet_period']]
  FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: comfort_learning.py::ComfortLearner.observe_quiet_period', 'unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify_slab', 'unlisted: planted.py::record_day', 'unlisted: planted.py::via__interval_measured_heat_kw', 'unlisted: planted.py::via_attribution', 'unlisted: planted.py::via_booked_dhw_share', 'unlisted: planted.py::via_delivered_ratio', 'unlisted: planted.py::via_served_space_alone']]
  FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=['unlisted: comfort_learning.py::ComfortLearner.observe_quiet_period', "guard-missing: accuracy.py::heat_loss_refit decides on no 'settled'", "guard-missing: accuracy.py::heat_loss_refit decides on no 'pair is not None'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no '_accuracy_freeze_allows_sample(indoor_frozen, unplanned)'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'pairs_interval'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._record_accuracy decides on no 'power_frozen in'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'unplanned_charge=unplanned'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no 'in_frost_band'", "guard-missing: coordinator.py::HeatPumpOptimizerCoordinator._settle_defrost decides on no '_cop_fold_blocked'", "guard-missing: coordinator.py::_fold_flow_lift decides on no '_space_evidence(coord, split, room_heat=learning_freeze.ROOM_HEAT_EXCLUDED)'", "guard-missing: coordinator.py::_fold_flow_lift decides on no 'dhw_share'", "guard-missing: coordinator.py::_fold_flow_lift decides on n
3 of 3254 ENTITY CHECKS FAILED
```

## class_ratchet.py: the failing lines and the seams main does not have
```
FAIL N-silent-zero: seams=53 above its recorded 52 (#3758): a new seam of the class; close it, or name why it is not one
FAIL N-stale-step-actuation: seams=31 above its recorded 30 (#3764): a new seam of the class; close it, or name why it is not one
RESULT classes=14 controls_run=11 void=2 failed=2
9a10
> SEAM N-silent-zero C2  custom_components/heatpump_optimizer/coordinator.py HeatPumpOptimizerCoordinator.record_setpoint_override :: if self._learning_frozen(CONF_INDOOR_TEMP_ENTITY, sample=learning_freeze.Sample.COMFORT) is not None: <reject>
81a83
> SEAM N-stale-step-actuation custom_components/heatpump_optimizer/coordinator.py	record_setpoint_override	step_keyed=0
```

## run: last 60 log lines
```

########## wall clock ##########
       2s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only 7aaeca63f4714c93fc586e68efb0b3bde8ec762a
       8s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1224s  /opt/hpo/venv-ci/bin/python3 tests/features.py
    1002s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      72s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      46s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
      34s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       7s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_dhw.py
    1274s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      13s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     222s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      34s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
       3s  /opt/hpo/venv-ci/bin/python3 tests/assistant.py
     151s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      32s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      29s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
       9s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      14s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     146s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
      59s  /opt/hpo/venv-ci/bin/python3 tests/class_ratchet.py
       8s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       3s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     356s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all 7aaeca63f4714c93fc586e68efb0b3bde8ec762a
    2116s  /opt/hpo/venv-ci/bin/python3 tests/arch_score.py
      75s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
      92s  /opt/hpo/venv-ci/bin/python3 tests/backtest.py
     300s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
     310s  /opt/hpo/venv-ci/bin/python3 tests/optimality.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
     222s  node tests/card.mjs
       7s  node tests/card_drift.mjs 7aaeca63f4714c93fc586e68efb0b3bde8ec762a
     785s  /opt/hpo/venv-ci/bin/python3 tests/stress.py
     185s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    5369s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED
```

## owed-reds (print only)
```
arch-score / arch-score
budget-raise-gate / budget-raise-gate
codeql / Analyze (actions)
codeql / Analyze (javascript-typescript)
codeql / Analyze (python)
gate
governance / env-matrix
governance / policy-docs
governance / wave-script
hassfest / hassfest
pr-contract / pr-contract
tests / arch-instrument
tests / briefs
tests / browser
tests / closure-scope
tests / closures
tests / coverage
tests / coverage-ratchet
tests / fast (3.14)
tests / mutation
tests / typing
validate / validate-hacs
```

TOKENS input_tokens=121 output_tokens=32204 cache_creation_input_tokens=152274 cache_read_input_tokens=5444661 turns=62
METER started=2026-12-23T01:49:28Z finished=2026-12-23T03:58:21Z wall_s=7733 logs_bytes=3292566 model=not-recorded
