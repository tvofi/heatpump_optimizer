head=c6ee3caf9448e027c8bfe8faf859cdd713101ce7
target=HEAD
main=8938c1bc223d61509b662a87c15188e9ba3813ff
merged-tree=385c9208b5243330bc3772924a826c7082dc1b8e
run.sh rc=1 MODE: SCOPED -- 37 script(s) run, 4 scoped out.
selftests rc=1 82 gated step ids selected by selftest_scope.py select; run in governance.yml order via scratch runner. FAILED in batch 2: verdict-bus=1 (concurrent with gate, see notes); owner-only-launcher=1 in batch 1 (timing, see notes)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (printed, not a gate)
closure-no-copies rc=0
VERDICT: FAIL

NOTES
- Gate: the only failing script is tests/stress.py ("FAILED python3 tests/stress.py (481s)"). Its CI rule is "alone on the box", but my self-test runner was running concurrently on this 4-CPU box during that window, so the red is contaminated by my own run. Rerun alone with PYTHONPATH=tests/hastub (run.sh exports it): "ALL 123 STRESS CHECKS PASSED", rc=0.
- owner-only-launcher: batch 1 FAILED "host: a git that does not return in time is refused on both questions" (a 0.3 s timeout assertion, timing-sensitive under load). Isolated rerun of owner_only.py --self-test: rc=0, 148 ok. Batch 2 step rc=0.
- verdict-bus: batch 2 FAILED, the fixture printed "src refspec verdict/7 does not match any" (concurrent with the gate). Isolated rerun of tools/audit/seat/bus.sh --self-test: "bus self-test: 261 checks, 0 failed", rc=0.
- Not run: uses: steps (checkout, setup-node, setup-python, upload-artifact) and trace-only steps (strace, drift, read-set artifacts), which CI runs only on main.
- Clean verdict needs one run of tests/run.sh with GATE_SCOPE=auto on an idle box; this run cannot give one because the self-tests and the gate overlapped.
- The no-copies check is clean: main at 8938c1bc already carries the #4268 hotfix, so no COPY-CLAIMED line and no main-known-only marker.
- Comms: seat_comms init and ckpt ran for topic ciproxy-4258-c6ee3caf; heartbeat loop started detached.

LAST 60 LINES OF EACH NONZERO LOG
=== run.sh (rc=1) last 60 lines
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 8938c1bc223d61509b662a87c15188e9ba3813ff
       5s  python3 tests/closure.py selftest
    1147s  python3 tests/features.py
     238s  python3 tests/features_plan.py
      50s  python3 tests/features_surface.py
      27s  python3 tests/features_inputs.py
       7s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     953s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     152s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      22s  python3 tests/config_flow_steps.py
      50s  python3 tests/cycle_lane.py
      25s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     103s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     434s  python3 tests/env_drift.py --all 8938c1bc223d61509b662a87c15188e9ba3813ff
      69s  python3 tests/arch_score_head.py
      38s  python3 tests/validate.py
      79s  python3 tests/edge.py
     117s  python3 tests/backtest.py
     333s  python3 tests/boost_drift_replay.py
     180s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     115s  node tests/card.mjs
       5s  node tests/card_drift.mjs 8938c1bc223d61509b662a87c15188e9ba3813ff
     481s  python3 tests/stress.py
     141s  python3 tests/harness_headers.py
    3477s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
=== selftests (rc=1) last 60 lines
STEP p3-move-ledger-and rc=0
STEP temp-or-machine-path rc=0
STEP bare-array-expansion rc=0
STEP push-names-the-host rc=0
STEP orchestrator-tick rc=0
STEP review-strength-enumerator rc=0
STEP critical-path-and-flow rc=0
STEP body-patch rc=0
STEP regret-oracle rc=0
STEP self-tests-outside-seat rc=0
STEP cloud-dispatcher rc=0
STEP cloud-relay rc=0
STEP obligations-ledger rc=0
STEP post-merge-record-line rc=0
STEP post-merge-bookkeeping rc=0
STEP roster-queue-runner rc=0
STEP topic-grammar rc=0
STEP mutant-driver rc=0
STEP handover-prompt rc=0
STEP pr-merger rc=0
STEP moved-path-reader rc=0
STEP plan-page rc=0
STEP open-driver rc=0
STEP ref-pruner rc=0
STEP round-closeout rc=0
STEP record-row-generator rc=0
STEP review-packet rc=0
STEP review-carry rc=0
STEP roster-editor rc=0
STEP roster-library rc=0
STEP roster-sync-reconciler rc=0
STEP seat-venv-recipe rc=0
STEP gh-call-log-shim rc=0
STEP state-doc-writer rc=0
STEP outside-contract rc=0
STEP tick-loop rc=0
STEP selftest-absorb rc=0
STEP hooks-setup rc=0
STEP throwaway-git-helper rc=0
STEP merge-train rc=0
STEP carry-check-and-the rc=0
STEP pin-rule rc=0
STEP ci-prelude rc=0
STEP ci-shards rc=0
STEP gantt-and-verdict-audit rc=0
STEP survivor-list rc=0
STEP ci-probe-instrument rc=0
STEP ci-predictor rc=0
STEP prepr rc=0
STEP open-pr rc=0
STEP pr-args rc=0
STEP beatd rc=0
STEP update-pr rc=0
STEP selftest-scope rc=0
STEP selftest-scope-mutants rc=0
STEP unread rc=0
RAN scope=0 launch=0 policy-lint-mutants=0 fragment-check=0 lane-skip-decision=0 probe-bridge=0 plan-public=0 toolchain=0 round-metrics=0 session-yield=0 plant-recall=0 owner-only-launcher=0 corpus-mirror=0 owner-only-channel=0 loop-ledger=0 field-coverage=0 comment-poster=0 push-script-decisions=0 app-push=0 app-approval=0 merge-main-bot=0 figure-block=0 dependency-graph-census=0 app-verdict-poster=0 verdict-bus=1 budget-raise-gate=0 machinery-ratchet=0 codeql-leg-scope=0 merge-fast-path=0 p3-move-ledger-and=0 temp-or-machine-path=0 bare-array-expansion=0 push-names-the-host=0 orchestrator-tick=0 review-strength-enumerator=0 critical-path-and-flow=0 body-patch=0 regret-oracle=0 self-tests-outside-seat=0 cloud-dispatcher=0 cloud-relay=0 obligations-ledger=0 post-merge-record-line=0 post-merge-bookkeeping=0 roster-queue-runner=0 topic-grammar=0 mutant-driver=0 handover-prompt=0 pr-merger=0 moved-path-reader=0 plan-page=0 open-driver=0 ref-pruner=0 round-closeout=0 record-row-generator=0 review-packet=0 review-carry=0 roster-editor=0 roster-library=0 roster-sync-reconciler=0 seat-venv-recipe=0 gh-call-log-shim=0 state-doc-writer=0 outside-contract=0 tick-loop=0 selftest-absorb=0 hooks-setup=0 throwaway-git-helper=0 merge-train=0 carry-check-and-the=0 pin-rule=0 ci-prelude=0 ci-shards=0 gantt-and-verdict-audit=0 survivor-list=0 ci-probe-instrument=0 ci-predictor=0 prepr=0 open-pr=0 pr-args=0 beatd=0 update-pr=0 selftest-scope=0 selftest-scope-mutants=0 unread=0
SKIPPED uses:actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 (None); uses:actions/setup-node@949feb2413d6458794dcd2491c4babbbce0c15c1 (None); trace-only:strace; uses:actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 (regret-oracle-python); trace-only:drift; uses:actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 (Keep this run's measured read sets); uses:actions/upload-artifact@cf430e030ddbb5b0abf93d22962f4752f3646cd9 (Keep the absorbed table to commit)
FAILED ['verdict-bus=1']
her=1']

TOKENS input_tokens=146 output_tokens=36760 cache_creation_input_tokens=107334 cache_read_input_tokens=8106644 turns=73
METER started=2026-12-13T03:32:36Z finished=2026-12-13T04:47:00Z wall_s=4464 logs_bytes=2869978 model=claude-haiku-5-5
