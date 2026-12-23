head=9a8f81897dfe5f70a37890f79a95feff52e4156f
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=d8e812758cba2e1261fa041060feabe304010be3
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 6 scoped out.
selftests rc=0 launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## gate: last 60 lines
```

########## wall clock ##########
       2s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only 7aaeca63f4714c93fc586e68efb0b3bde8ec762a
       8s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1431s  /opt/hpo/venv-ci/bin/python3 tests/features.py
     815s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      56s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      40s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
      31s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       5s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_dhw.py
    1275s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      15s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       0s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     225s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       0s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      33s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/assistant.py
     139s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      35s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      23s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
      10s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       0s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      12s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     125s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
      71s  /opt/hpo/venv-ci/bin/python3 tests/class_ratchet.py
       9s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     506s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all 7aaeca63f4714c93fc586e68efb0b3bde8ec762a
      91s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
     105s  /opt/hpo/venv-ci/bin/python3 tests/validate.py
      95s  /opt/hpo/venv-ci/bin/python3 tests/edge.py
     120s  /opt/hpo/venv-ci/bin/python3 tests/backtest.py
     342s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
     362s  /opt/hpo/venv-ci/bin/python3 tests/optimality.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
     249s  node tests/card.mjs
       7s  node tests/card_drift.mjs 7aaeca63f4714c93fc586e68efb0b3bde8ec762a
     866s  /opt/hpo/venv-ci/bin/python3 tests/stress.py
     286s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    5524s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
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
```
gate FAIL lines (the other FAIL text in the log is passing scripts' own negative controls):
  FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=246.7s against 240s (50% of its 480s bound)]
Replay: the self-tests ran in worktrees of the same merged commit, separate from the gate's, under one RUNNER_TEMP. After the first steps the serial replay was stopped and the remaining steps ran in two lanes; field-coverage, in flight at the stop, was run again from the start.
GOLDEN_REF=7aaeca63f4714c93fc586e68efb0b3bde8ec762a (merge base of main and the tested head)
owed-reds rc=0 (print only):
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
## Diagnosis of run.sh rc=1 (does not change the verdict)
One script failed, tests/harness_headers.py, on 1 of its 112 checks: dev/audit/rounds/round4/D7/sysid_estimator_frontier.py used cpu=246.7s against the 240s cap (50% of its 480s bound). It exited 0. tests/stress.py passed in the same run.
Comparison, that harness alone, one run each, side by side on this box with one BLAS thread: main user CPU 202.8s, merged tree 194.7s; outputs identical but for the load1 line. This shows no added cost from the PR; the overrun reads as this box's speed. harness_headers.py itself was not re-run.
The model id is withheld: this session's rules keep model identifiers out of anything pushed.
TOKENS input_tokens=78 output_tokens=31761 cache_creation_input_tokens=138697 cache_read_input_tokens=3398091 turns=41
METER started=2026-12-23T01:39:02Z finished=2026-12-23T03:18:17Z wall_s=5955 logs_bytes=3184311 model=withheld
