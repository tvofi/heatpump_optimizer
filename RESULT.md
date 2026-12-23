head=c541b389b3e5ed98125b78111a1cca2af1615ab9
target=c541b389b3e5ed98125b78111a1cca2af1615ab9
main=352b31b694022c01ad6bd86f11ead7f905a88638
merged-tree=95dc696190d55941c7c63aa9e9b5e2fe52ef4fc0
run.sh rc=1 MODE: SCOPED -- 41 script(s) run, 3 scoped out.
selftests rc=1 policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## What failed, and what a re-run alone gave

The verdict is FAIL because two first-run rcs are nonzero and the brief's alone-run rule names only stress.py. Neither failure reproduced:

1. run.sh: one script of 41, tests/harness_headers.py, on one check, a CPU-time bound: dev/audit/rounds/round4/D7/sysid_estimator_frontier.py used 248.1 s against 240 s. Every RESULT value matched its header. Re-run alone, under the gate lease, once everything else had finished: rc=0 on the merged tree, rc=0 on plain main:
   main:   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py: cpu=230.4s of the 480s bound
   ALL 112 HARNESS HEADER CHECKS PASSED
   alone:   dev/audit/rounds/round4/D7/sysid_estimator_frontier.py: cpu=229.1s of the 480s bound
   ALL 112 HARNESS HEADER CHECKS PASSED
   tests/stress.py passed inside run.sh.
2. selftests: 1 failed of 83 selected, app-approval, on one check of 367: "three transient failures and an answer on the fourth read, the budget's last, are approved (got '143', want '0')". 143 is a SIGTERM exit; the replay shared 4 cores with run.sh. Re-run by itself on the merged tree: rc=0, 367 checks, 0 failed, with run.sh still in entities.py. On plain main: rc=0. The diff touches nothing under tools/.

Cause not proven beyond that: both read as machine load or speed, not as the diff.

Replay notes: the self-tests ran from a second worktree at the same merge commit, with one RUNNER_TEMP, in workflow order; the scope step ran before launch, because launch reads the file it writes. A first attempt at the harness_headers re-runs lacked run.sh's PYTHONPATH, exited on an import error and was discarded.

owed-reds rc=0
```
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

## run.sh: harness_headers.py non-ok lines
```
########## python3 tests/harness_headers.py ##########
  LEASE: tests/harness_headers.py runs under the gate lease as run.sh-6056

=== harness header EXPECTED vs RESULT (#817) ===
  dev/audit/rounds/round3/D2/dst_window_factors.py: cpu=0.6s of the 60s bound
  dev/audit/rounds/round3/D2/window_size_sweep.py: cpu=0.9s of the 60s bound
  dev/audit/rounds/round3/D5/option_doc_coverage.py: cpu=1.0s of the 60s bound
  dev/audit/rounds/round4/D10/qs_rules.py: cpu=0.8s of the 60s bound
  dev/audit/rounds/round4/D6/claims.py: cpu=4.0s of the 60s bound
  dev/audit/rounds/round4/D7/sysid_estimator_frontier.py: cpu=248.1s of the 480s bound
  FAIL dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound  [cpu=248.1s against 240s (50% of its 480s bound)]
  dev/audit/rounds/round4/D9/h2_cycle.py: cpu=4.9s of the 60s bound
  dev/audit/rounds/round4/D9/h7_memory_gate.py: cpu=6.2s of the 60s bound
  dev/audit/rounds/round4/D9/h9_batch_cost_loop.py: cpu=12.2s of the 60s bound

1 of 112 HARNESS HEADER CHECKS FAILED
```

## run.log, last 60 lines
```

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 352b31b694022c01ad6bd86f11ead7f905a88638
       5s  python3 tests/closure.py selftest
    1461s  python3 tests/features.py
     881s  python3 tests/features_plan.py
      64s  python3 tests/features_surface.py
      43s  python3 tests/features_inputs.py
      31s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1394s  python3 tests/entities.py
      17s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     293s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      41s  python3 tests/config_flow_steps.py
       4s  python3 tests/assistant.py
     188s  python3 tests/cycle_lane.py
      38s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
      10s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      14s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     137s  python3 tests/finite_boundary.py
      71s  python3 tests/class_ratchet.py
      10s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     531s  python3 tests/env_drift.py --all 352b31b694022c01ad6bd86f11ead7f905a88638
      99s  python3 tests/arch_score_head.py
      53s  python3 tests/validate.py
      84s  python3 tests/edge.py
     152s  python3 tests/backtest.py
     389s  python3 tests/boost_drift_replay.py
     321s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     214s  node tests/card.mjs
       6s  node tests/card_drift.mjs 352b31b694022c01ad6bd86f11ead7f905a88638
     933s  python3 tests/stress.py
     288s  python3 tests/harness_headers.py
    5965s  TOTAL (3 lane(s))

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

1 TEST SCRIPT(S) FAILED
```

## app-approval.log, the FAIL line and the last 60 lines
```
FAIL three transient failures and an answer on the fourth read, the budget's last, are approved (got '143', want '0')
...
ok   refused naming the driver file
ok   CARRY: an empty commit of the branch's own after a carried bot commit's driver-file write (null control)
ok   CARRY: an empty commit of the branch's own after a merge from main (null control)
ok   CARRY: a revert, an absorb of main and the re-apply (L6)
ok   NO CARRY: the same with a re-apply one byte away
ok   CARRY: main rewrote a context line beside the branch's lines in a .md file (P17)
ok   NO CARRY: the same context rewrite in a .py file (code stays strict)
ok   refused by the branch's own comparison
ok   NO CARRY: a .md file where main made one of the branch's + lines its own
ok   NO CARRY: a .md hunk whose context count main changed
ok   a merge verdict at V is approved at a head it carries to
ok   at the live head, and the review says it was carried
ok   printing the carry it relied on
ok   a carry whose first fetch failed with git's 502 is fetched again and approved
ok   after one transient failure and one settle
ok   REFUSE: a carry fetch git rejected is not fetched again (null control)
ok   at once, with no settle
ok   REFUSE: a carry fetch still failing transiently when the read budget is spent
ok   after 4 fetches, naming the count
ok   REFUSE: the verdict at V does not carry to a head one byte away (null control)
ok   saying why
ok   and nothing was minted or posted
ok   REFUSE: a carried verdict whose evidence names neither head
ok   CARRY on a fork head: the automatic merge of main
ok   ... and on a head of ours (null control)
ok   CARRY on a head of ours: a closures bot commit
ok   NO CARRY on a fork head: a closures bot commit
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: a ledger bot commit
ok   NO CARRY on a fork head: a ledger bot commit
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: an empty commit of the branch's own
ok   NO CARRY on a fork head: an empty commit of the branch's own
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: an empty ci: commit
ok   NO CARRY on a fork head: an empty ci: commit
ok   refused as a commit on a head that is not ours
ok   CARRY on a head of ours: a delivery-row commit
ok   NO CARRY on a fork head: a delivery-row commit
ok   refused as a commit on a head that is not ours
ok   NO CARRY on a fork head: a main merge whose merge-driver file is not main's
ok   refused naming the driver file
ok   NO CARRY on a fork head: a merge of a branch that is not main
ok   NO CARRY on a fork head: a merge that is not of main, though it adds no commit
ok   refused as a merge with no main side
ok   NO CARRY: origin's branch heads unreadable, even for an automatic merge of main (fail closed)
ok   saying the heads could not be listed
ok   CARRY on a head of ours listed first among 20001 branch heads of origin
ok   NO CARRY: the same 20000 heads without it (null control)
ok   refused as a head that is not ours
ok   a verdict at V is approved at a bot commit's head when the pull request's head is a branch of ours
ok   REFUSE: the same head when it is only refs/pull/7/head (a fork's)
ok   saying why
ok   and nothing was minted or posted
fatal: cannot lock ref 'refs/heads/fix/closures': 'refs/heads/fix' exists; cannot create 'refs/heads/fix/closures'
ok   CARRY: genuine ci: re-record closures rewriting tests/closures_recorded/tests/golden.py.json
ok   NO CARRY: bare ci: rewriting tests/closures_recorded/tests/golden.py.json (dr-12)
ok   NO CARRY: bare ci: deleting tests/closures_recorded/tests/golden.py.json (dr-12 :512)
ok   NO CARRY: missing/deleted path equality at :524 refuses (dr-12)
app_approve self-test: 367 checks, 1 failed
```

TOKENS input_tokens=86 output_tokens=19211 cache_creation_input_tokens=119204 cache_read_input_tokens=4320543 turns=45
METER started=2026-12-23T05:38:00Z finished=2026-12-23T07:32:26Z wall_s=6866 logs_bytes=3101421 model=withheld
