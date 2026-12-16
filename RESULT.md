head=17db6a51b635834519a1437046e80c81289e56db
target=HEAD
main=ed8258cbcfa9aec655f749244a0d218d11e0afd2
merged-tree=76f8df2d968697d8a3ff634e8fcff54f7ba55fd0
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=1 91 step(s) replayed from governance.yml instrument-self-tests (83 selected + launch/scope/unread); 1 nonzero: "Refuse a self-test read set the committed table misses"
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Failures are genuine check failures, not environment: tests/features.py reports "1 of 6489 FEATURE CHECKS FAILED" (hot-water path settlement check, log line 5078); the selftest "Refuse a self-test read set the committed table misses" exits 1 (st/drift.log). Not bent or re-run to pass. Also in the gate log: one "FAIL a16:debug_capped" (bundle 269020B against 40000B cap) at line 18465, the summary of the run is "1 TEST SCRIPT(S) FAILED".

=== last 60 lines of 3a-run.log (run.sh rc=1) ===

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only ed8258cbcfa9aec655f749244a0d218d11e0afd2
       5s  python3 tests/closure.py selftest
    1251s  python3 tests/features.py
     599s  python3 tests/features_plan.py
      57s  python3 tests/features_surface.py
      31s  python3 tests/features_inputs.py
      15s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1007s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     207s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      27s  python3 tests/config_flow_steps.py
      59s  python3 tests/cycle_lane.py
      26s  python3 tests/structure.py
      26s  python3 tests/typing_ruler.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     107s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     366s  python3 tests/env_drift.py --all ed8258cbcfa9aec655f749244a0d218d11e0afd2
    1804s  python3 tests/arch_score.py
      55s  python3 tests/arch_score_head.py
      40s  python3 tests/validate.py
      49s  python3 tests/edge.py
      98s  python3 tests/backtest.py
     301s  python3 tests/boost_drift_replay.py
     300s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     178s  node tests/card.mjs
       7s  node tests/card_drift.mjs ed8258cbcfa9aec655f749244a0d218d11e0afd2
     606s  python3 tests/stress.py
     147s  python3 tests/harness_headers.py
    4218s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
RC=1

=== last 60 lines of 3b-selftests.log (selftests rc=1) ===
[selected] rc=0 Refuse a temp or machine path in a tracked script or decision
[selected] rc=0 Refuse a bare array expansion in a set -u script
[selected] rc=0 Refuse a push that names the host, and an unregistered pusher
[selected] rc=0 Show the orchestrator tick deciding its own fixtures
[selected] rc=0 Show the review-strength enumerator deciding its own fixtures
[selected] rc=0 Show the critical-path and flow instruments deciding their own fixtures
[selected] rc=0 Show the body PATCH refusing its own fixtures
[selected] rc=0 Show the regret oracle reading its planted and null controls
[selected] rc=0 Show the self-tests outside tools/audit/seat/ refusing their own fixtures
[selected] rc=0 Show the cloud dispatcher refusing its own fixtures
[selected] rc=0 Show the cloud relay refusing its own fixtures
[selected] rc=0 Show the obligations ledger refusing its own fixtures
[selected] rc=0 Show the post-merge record line refusing its own fixtures
[selected] rc=0 Show the post-merge bookkeeping refusing its own fixtures
[selected] rc=0 Show the roster queue runner refusing its own fixtures
[selected] rc=0 Show the topic grammar refusing a bare number and a prefix as family members
[selected] rc=0 Show the mutant driver killing, sparing and restoring its own fixtures
[selected] rc=0 Show the handover prompt refusing its own fixtures
[selected] rc=0 Show the PR merger refusing its own fixtures
[selected] rc=0 Show the moved-path reader refusing its own fixtures
[selected] rc=0 Show the plan page refusing its own fixtures
[selected] rc=0 Show the open driver refusing its own fixtures
[selected] rc=0 Show the ref pruner refusing its own fixtures
[selected] rc=0 Show the round closeout refusing its own fixtures
[selected] rc=0 Show the record-row generator refusing its own fixtures
[selected] rc=0 Show the review packet refusing its own fixtures
[selected] rc=0 Show the review carry deciding its own fixtures
[selected] rc=0 Show the roster editor refusing its own fixtures
[selected] rc=0 Show the roster library refusing its own fixtures
[selected] rc=0 Show the roster-sync reconciler refusing its own fixtures
[selected] rc=0 Show the seat venv recipe refusing its own fixtures
[selected] rc=0 Show the gh call-log shim refusing its own fixtures
[selected] rc=0 Show the state-doc writer refusing its own fixtures
[selected] rc=0 Show the outside-contributor contract (tools/pr/outside.py) refusing its own fixtures
[selected] rc=0 Show the tick loop refusing its own fixtures
[selected] rc=0 Show the selftest-absorb beat row absorbing main's red runs at the tip and refusing its fixtures
[selected] rc=0 Show the hook installer refusing its own fixtures
[selected] rc=0 Show the Antigravity local ports refusing unset env, host paths, and invalid states
[selected] rc=0 Refuse a throwaway git repository built without the shared helper
[selected] rc=0 Show the merge train refusing its own fixtures
[selected] rc=0 Show the carry check and the queue pre-flight refusing their own fixtures
[selected] rc=0 Show the pin rule refusing every probe and admitting its controls
[selected] rc=0 Show the CI prelude (tools/ci/prelude.py) refusing its own fixtures
[selected] rc=0 Show the fast-lane shard planner (tools/ci/shards.py) refusing its own fixtures
[selected] rc=0 Show the beat's Gantt, verdict-audit, owed-watch and churn-guard instruments (sweep_gantt.py, verdict_audit.py, owed_watch.py, churn_guard.py) refusing their own fixtures
[selected] rc=0 Show the survivor-list check (tools/audit/seat/survivor_list.py) refusing its own fixtures
[selected] rc=0 Show the CI probe instrument (tools/audit/seat/ci_probe.py) refusing its own fixtures
[selected] rc=0 Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal
[selected] rc=0 Show the pre-PR self-check refusing its own fixtures
[selected] rc=0 Show the PR opener (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures
[selected] rc=0 Show the PR argument builder refusing its own fixtures
[selected] rc=0 Show the supervised beat refusing its own fixtures
[selected] rc=0 Show the PR updater (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures
[selected] rc=0 Show the self-test scope (tools/ci/selftest_scope.py) refusing its own fixtures
[selected] rc=0 Show the self-test scope refusing each mutant of its trace rules
[unconditional] rc=1 Refuse a self-test read set the committed table misses
[unconditional] rc=0 Refuse a detached self-test whose status no step read
TOTAL 91 NONZERO 1
FAIL ('Refuse a self-test read set the committed table misses', 1, '/root/ciproxy-logs/st/drift.log')
RC=0

TOKENS input_tokens=200 output_tokens=58089 cache_creation_input_tokens=233265 cache_read_input_tokens=4320297 turns=100
METER started=2026-12-16T11:46:51Z finished=2026-12-16T13:05:43Z wall_s=4732 logs_bytes=2899939 model=claude-haiku-5-5
