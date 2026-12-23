head=81019ef910e10e55d4e625a75a2b9bc0a5452bfa
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=2e8b28a6f3b62c6da2986dd7f04c7cb19dc3cd1b
run.sh rc=1 MODE: SCOPED -- 41 script(s) run, 3 scoped out.
selftests rc=0 scope launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Notes
run.sh failed 2 scripts: tests/class_ratchet.py, tests/stress.py.

### class_ratchet.py: reproduces alone at HEAD (rc=1); rc=0 at main
```
FAIL N-stale-step-actuation: seams=31 above its recorded 30 (#3764): a new seam of the class; close it, or name why it is not one
new at HEAD: SEAM N-stale-step-actuation custom_components/heatpump_optimizer/coordinator.py:10573	_freq_view	step_keyed=0
gone at HEAD: none
```
### stress.py: gate run rc=1; alone-run rc=1 (under the gate lease, run.sh's environment)
```
gate run:
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [118.5 s of solver CPU vs 1.7 s of reference CPU = 68.64x, over the 68.54x budget]
1 of 133 STRESS CHECKS FAILED
alone run:
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [112.2 s of solver CPU vs 1.6 s of reference CPU = 69.27x, over the 68.54x budget]
1 of 133 STRESS CHECKS FAILED
```
No stress.py control was run at main, so its cause (PR or this machine) is not established. A first alone attempt lacked PYTHONPATH=tests/hastub, died on import and is discarded.

Self-tests, structure and lints ran in separate worktrees at the same commit as the gate's. GH_TOKEN/GITHUB_TOKEN were unset for the self-tests, and regret-oracle used its own venv. The policy_lint and brief_lint codes come from a rerun in a clean worktree: the first run (both rc 0) overlapped policy-lint-mutants. The METER model field is withheld: this session's rules bar a model id in pushed files.

## run (last 60 lines)
```

########## wall clock ##########
       1s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
       5s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1357s  /opt/hpo/venv-ci/bin/python3 tests/features.py
     860s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      56s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      36s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
      28s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       5s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_dhw.py
    1356s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      16s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     260s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      37s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/assistant.py
     162s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      36s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      31s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
      10s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       0s  /opt/hpo/venv-ci/bin/python3 tests/open_meteo.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      14s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     141s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
      69s  /opt/hpo/venv-ci/bin/python3 tests/class_ratchet.py
       8s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     528s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
      80s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
      62s  /opt/hpo/venv-ci/bin/python3 tests/validate.py
     109s  /opt/hpo/venv-ci/bin/python3 tests/edge.py
     134s  /opt/hpo/venv-ci/bin/python3 tests/backtest.py
     356s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
     301s  /opt/hpo/venv-ci/bin/python3 tests/optimality.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
       0s  /opt/hpo/venv-ci/bin/python3 tests/frontend.py
     204s  node tests/card.mjs
       6s  node tests/card_drift.mjs c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
     937s  /opt/hpo/venv-ci/bin/python3 tests/stress.py
     227s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    5668s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED
```
## owed-reds rc=0 (for the record)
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
TOKENS input_tokens=130 output_tokens=72147 cache_creation_input_tokens=250748 cache_read_input_tokens=5843380 turns=65
METER started=2026-12-23T03:16:41Z finished=2026-12-23T05:11:54Z wall_s=6913 logs_bytes=3203311 model=withheld
