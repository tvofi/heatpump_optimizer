head=7b11b786aeea0e5af1aa44b678188a5eb4b844e6
target=7b11b786aeea0e5af1aa44b678188a5eb4b844e6
main=3efca419f5cf325ea99f6190ce0aa23aa48b92f3
merged-tree=53be56a0b1d0ceb67b44340bb8e0b086ab99ec9c
run.sh rc=1 MODE: SCOPED -- 40 script(s) run, 2 scoped out. (one script red: tests/harness_headers.py)
selftests rc=0 85 steps replayed (launch, the 83 selected by selftest_scope select, unread); all rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

NOTE: the first run.sh pass was killed by a worker restart; run.sh was run again from scratch (its log run.log). In the first pass tests/features_plan.py failed once under CPU contention with structure.py/selftests; it passed in the rerun.
Red check: tests/harness_headers.py (1 of 112 header checks): 'the executed harnesses leave their committed output byte-identical' -- uncommitted M dev/audit/rounds/round4/D6/claims.json and claims.md after the harness ran. The harness measures 29 option pages (README/docs C26-C29, documented=29 measured=29, ten + nineteen) where the committed record says 28 (ten + eighteen): the record was not regenerated for the added page. Regenerate with: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py

--- run.log lines 22300-22314
  ok   dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header
  ok   an idle child past the CPU limit is not killed by it
  ok   a spinning child is killed at the CPU limit
  ok   an idle child past the wall cap reports 124
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

1 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py
--- run.log last 60 lines
1 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 3efca419f5cf325ea99f6190ce0aa23aa48b92f3
       6s  python3 tests/closure.py selftest
     831s  python3 tests/features.py
     605s  python3 tests/features_plan.py
      37s  python3 tests/features_surface.py
      23s  python3 tests/features_inputs.py
      14s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     985s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     178s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      24s  python3 tests/config_flow_steps.py
       1s  python3 tests/assistant.py
      51s  python3 tests/cycle_lane.py
      23s  python3 tests/structure.py
      19s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       6s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       8s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      98s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     268s  python3 tests/env_drift.py --all 3efca419f5cf325ea99f6190ce0aa23aa48b92f3
      52s  python3 tests/arch_score_head.py
      31s  python3 tests/validate.py
      39s  python3 tests/edge.py
      69s  python3 tests/backtest.py
     204s  python3 tests/boost_drift_replay.py
     208s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
      97s  node tests/card.mjs
       4s  node tests/card_drift.mjs 3efca419f5cf325ea99f6190ce0aa23aa48b92f3
     506s  python3 tests/stress.py
     127s  python3 tests/harness_headers.py
    3573s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED

--- owed-reds (print only)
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

TOKENS input_tokens=266 output_tokens=50025 cache_creation_input_tokens=313542 cache_read_input_tokens=11396599 turns=141
METER started=2026-12-17T00:08:49Z finished=2026-12-17T02:06:37Z wall_s=7068 logs_bytes=2916315 model=claude-sonnet-5-5
