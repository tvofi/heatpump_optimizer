head=db4c8c6ffa8d763f12c9871a87c9eb0aba245133
target=HEAD
main=31acef601d0d1d85bf4bc2029f5662188e1f28b1
merged-tree=eab8b7df4e0ea042526e5d7a2f89ee8556878f65
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=1 (82 step(s) run; 55 nonzero; SEE TAILS): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (printed for the record; see log)
VERDICT: FAIL

NOTES (env, not verified fixes):
- selftests: every nonzero step's own self-test prints a passing summary where it reaches one; the step fails on tee to $RUNNER_TEMP=/opt/hpo/runner-temp, which does not exist in this sandbox (env failure). Steps: session-yield figure-block budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup merge-train carry-check-and-the ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants SELFTESTS-SUMMARY 
- prepr, open-pr, pr-args, beatd, update-pr source /opt/hpo/runner-temp/bg/lib.sh, missing here: their self-tests did NOT run (env, unverified).
- codeql-leg-scope, merge-fast-path and cloud-dispatcher print passing summaries (94, 4 and 255 checks, 0 failed) before the same tee failure.
- gate (run.sh): 40 scripts start/ok, EXIT=0, final line '40 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN' (MODE line reports 3 scoped out). The log contains 67 lines beginning 'FAIL' (a3:* checks, e.g. a3:roster, a3:orjson, a3:finite) printed inside an unlabelled script output block; not judged here, recorded for the owner.

=== RUN.SH LOG, last 60 lines ===
ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
       5s  python3 tests/closure.py selftest
    1130s  python3 tests/features.py
     331s  python3 tests/features_plan.py
      51s  python3 tests/features_surface.py
      27s  python3 tests/features_inputs.py
      10s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
     983s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     152s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      27s  python3 tests/config_flow_steps.py
      47s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       8s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     121s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     388s  python3 tests/env_drift.py --all 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
      68s  python3 tests/arch_score_head.py
      38s  python3 tests/validate.py
      70s  python3 tests/edge.py
     102s  python3 tests/backtest.py
     291s  python3 tests/boost_drift_replay.py
     171s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     123s  node tests/card.mjs
       5s  node tests/card_drift.mjs 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
     473s  python3 tests/stress.py
     135s  python3 tests/harness_headers.py
    3598s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

40 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN
(see the NOT RUN block above -- this is not a full gate)
EXIT=0

=== SELFTEST DRIVER LOG, last 60 lines ===
codeql-leg-scope rc=1
merge-fast-path rc=1
p3-move-ledger-and rc=1
temp-or-machine-path rc=0
bare-array-expansion rc=0
push-names-the-host rc=0
orchestrator-tick rc=1
review-strength-enumerator rc=1
critical-path-and-flow rc=1
body-patch rc=1
regret-oracle rc=0
self-tests-outside-seat rc=0
cloud-dispatcher rc=1
cloud-relay rc=1
obligations-ledger rc=1
post-merge-record-line rc=1
post-merge-bookkeeping rc=1
roster-queue-runner rc=1
topic-grammar rc=1
mutant-driver rc=1
handover-prompt rc=1
pr-merger rc=1
moved-path-reader rc=1
plan-page rc=1
open-driver rc=1
ref-pruner rc=1
round-closeout rc=1
record-row-generator rc=1
review-packet rc=1
review-carry rc=1
roster-editor rc=1
roster-library rc=1
roster-sync-reconciler rc=1
seat-venv-recipe rc=1
gh-call-log-shim rc=1
state-doc-writer rc=1
outside-contract rc=1
tick-loop rc=1
selftest-absorb rc=1
hooks-setup rc=1
throwaway-git-helper rc=0
merge-train rc=1
carry-check-and-the rc=1
pin-rule rc=0
ci-prelude rc=1
ci-shards rc=1
gantt-and-verdict-audit rc=1
survivor-list rc=1
ci-probe-instrument rc=1
ci-predictor rc=1
prepr rc=1
open-pr rc=1
pr-args rc=1
beatd rc=1
update-pr rc=1
selftest-scope rc=1
selftest-scope-mutants rc=1
SELFTESTS-SUMMARY policy-lint-mutants rc=0 fragment-check rc=0 lane-skip-decision rc=0 probe-bridge rc=0 plan-public rc=0 toolchain rc=0 round-metrics rc=0 session-yield rc=1 plant-recall rc=0 owner-only-launcher rc=0 corpus-mirror rc=0 owner-only-channel rc=0 loop-ledger rc=0 field-coverage rc=0 comment-poster rc=0 push-script-decisions rc=0 app-push rc=0 app-approval rc=0 merge-main-bot rc=0 figure-block rc=1 dependency-graph-census rc=0 app-verdict-poster rc=0 verdict-bus rc=0 budget-raise-gate rc=1 machinery-ratchet rc=1 codeql-leg-scope rc=1 merge-fast-path rc=1 p3-move-ledger-and rc=1 temp-or-machine-path rc=0 bare-array-expansion rc=0 push-names-the-host rc=0 orchestrator-tick rc=1 review-strength-enumerator rc=1 critical-path-and-flow rc=1 body-patch rc=1 regret-oracle rc=0 self-tests-outside-seat rc=0 cloud-dispatcher rc=1 cloud-relay rc=1 obligations-ledger rc=1 post-merge-record-line rc=1 post-merge-bookkeeping rc=1 roster-queue-runner rc=1 topic-grammar rc=1 mutant-driver rc=1 handover-prompt rc=1 pr-merger rc=1 moved-path-reader rc=1 plan-page rc=1 open-driver rc=1 ref-pruner rc=1 round-closeout rc=1 record-row-generator rc=1 review-packet rc=1 review-carry rc=1 roster-editor rc=1 roster-library rc=1 roster-sync-reconciler rc=1 seat-venv-recipe rc=1 gh-call-log-shim rc=1 state-doc-writer rc=1 outside-contract rc=1 tick-loop rc=1 selftest-absorb rc=1 hooks-setup rc=1 throwaway-git-helper rc=0 merge-train rc=1 carry-check-and-the rc=1 pin-rule rc=0 ci-prelude rc=1 ci-shards rc=1 gantt-and-verdict-audit rc=1 survivor-list rc=1 ci-probe-instrument rc=1 ci-predictor rc=1 prepr rc=1 open-pr rc=1 pr-args rc=1 beatd rc=1 update-pr rc=1 selftest-scope rc=1 selftest-scope-mutants rc=1
SELFTESTS-RC 1
EXIT=0

=== NONZERO SELF-TEST STEPS: last 3 lines of each ===
--- session-yield
  ok   a --repo that is no checkout refuses
session_yield self-test: 22 passed, 0 failed
tee: /opt/hpo/runner-temp/session-yield-self-test.txt: No such file or directory
--- figure-block
  ok   null: a file the instrument's run leaves changed in the head's tree is still listed
figure_block self-test: 21 checks, 0 failed
tee: /opt/hpo/runner-temp/figure-block-self-test.txt: No such file or directory
--- budget-raise-gate
  ok   e2e: --check-body: --base without --head exits 2
budget_raise_gate self-test: 305 checks, 0 failed
tee: /opt/hpo/runner-temp/brg-self-test.txt: No such file or directory
--- machinery-ratchet
  ok   --check-event: nothing set is push mode at HEAD
machinery_ratchet self-test: 72 checks, 0 failed
tee: /opt/hpo/runner-temp/mr-self-test.txt: No such file or directory
--- codeql-leg-scope
codeql_scope: python: 2 archive entries, 1 on the INERT list
codeql_scope: cannot read the extracted archive /tmp/tmpuezx0tkx/none.zip: [Errno 2] No such file or directory: '/tmp/tmpuezx0tkx/none.zip'
codeql_scope: cannot read the extracted archive /tmp/tmpuezx0tkx/bad.zip: File is not a zip file
--- merge-fast-path
tee: /opt/hpo/runner-temp/mfp-self-test.txt: No such file or directory
/root/ciproxy-wt/dev/audit/rounds/round6/D11/fix/codeowners_gap.py:931: SyntaxWarning: "\;" is an invalid escape sequence. Such sequences will not work in the future. Did you mean "\\;"? A raw string is also an option.
  ("find -exec", _run("find tools -name '*.sh' -exec {} \;")),
--- p3-move-ledger-and
  ok   a blob reads off the checkout, and an absent path reads None
plan_audit self-test: 112 checks, 0 failed
tee: /opt/hpo/runner-temp/pa-self-test.txt: No such file or directory
--- orchestrator-tick
orchestrator_tick self-test: 424 checks, 0 failed
tee: /opt/hpo/runner-temp/ot-self-test.txt: No such file or directory
--- review-strength-enumerator
ok: the live map: harness names fix-review.md step 2; other and conflict name no clause
review_strength self-test: 146 checks, 0 failed
tee: /opt/hpo/runner-temp/review-strength-self-test.txt: No such file or directory
--- critical-path-and-flow
ok: workflow_needs: a scalar, a block list and an inline list; an expression name dropped, a matrix name's prefix kept
ci_critpath self-test: 27 checks, 0 failed
tee: /opt/hpo/runner-temp/ci-critpath-self-test.txt: No such file or directory
--- body-patch
ok   MUTANT commit-list read check deleted: an unreadable list now patches
body_patch self-test: 109 checks, 0 failed
tee: /opt/hpo/runner-temp/body-patch-self-test.txt: No such file or directory
--- cloud-dispatcher
cloud_dispatch: the fire log was not read (no HPO_STATE_DIR); no window check
roster_lib: origin/handoff/audit-r10-roster is absent in this clone (fetch it); reading origin/main, which lags the round's roster edits
cloud_dispatch: the fire log was not read (no HPO_STATE_DIR); no window check
--- cloud-relay
ledger: dispose wrote to /tmp/cloud_relay_st.k5uIal, not the default home; the tick reads /tmp/cloud_relay_st.k5uIal/state
ledger: dispose wrote to /tmp/cloud_relay_st.k5uIal, not the default home; the tick reads /tmp/cloud_relay_st.k5uIal/state
ledger: dispose wrote to /tmp/cloud_relay_st.k5uIal, not the default home; the tick reads /tmp/cloud_relay_st.k5uIal/state
--- obligations-ledger
ledger: import refused: 'refs/heads/wip-sync/x' matches no ledger arm (refs/heads/probe/, refs/heads/handoff-body/, refs/heads/handoff/, refs/heads/design-verdict/, refs/heads/design/, refs/heads/review/, refs/heads/handoff-wip/)
ledger: import refused: 'OWED 2026-10-21T07:00:00Z 11 frobnicate aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa' is no relay OWED shape
ledger: import refused: 'OWED 2026-10-21T07:00:00Z 11 frobnicate aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa' is no relay OWED shape
--- post-merge-record-line
record_beat self-test: 30 checks, 0 failed
tee: /opt/hpo/runner-temp/record-beat-self-test.txt: No such file or directory
--- post-merge-bookkeeping
  ok   mutant q_ignored killed by: Q is the value given, else $HPO_STATE_DIR (null control: unset reads the env, never a train dir)
postmerge self-test: 70 checks, 0 failed
tee: /opt/hpo/runner-temp/postmerge-self-test.txt: No such file or directory
--- roster-queue-runner
roster: `all` needs --mark (a cursor-less run must mark what it applied)
no group NOPE in the roster at 2db3ec66d89cf6ce491b02bdc64903c2befbe3a7
cannot list dev/programme/rosters/ at nosuchref in /tmp/tmpioyy1emz/repo: fatal: Not a valid object name nosuchref
--- topic-grammar
  ok   a held upper-case ref refuses its lower-case twin, read from a real origin in a case-sensitive directory
topic_grammar self-test: ok
tee: /opt/hpo/runner-temp/topic-grammar-self-test.txt: No such file or directory
--- mutant-driver
mutant_run self-test: 0 skipped (each printed above as a `skip` line with its reason)
mutant_run self-test: 125 checks, 0 failed
tee: /opt/hpo/runner-temp/mutant-run-self-test.txt: No such file or directory
--- handover-prompt
handover_prompt self-test: 20 checks, 0 failed
tee: /opt/hpo/runner-temp/handover-prompt-self-test.txt: No such file or directory
--- pr-merger
  ok   null control: a ready stage beside GitHub's BLOCKED still exits 1 not clean
merge_pr self-test: 54 checks, 0 failed
tee: /opt/hpo/runner-temp/merge-pr-self-test.txt: No such file or directory
--- moved-path-reader
  ok   a binary file in a walked directory is skipped, not a crash
moved_paths self-test: 12 checks, 0 failed
tee: /opt/hpo/runner-temp/moved-paths-self-test.txt: No such file or directory
--- plan-page
tee: /opt/hpo/runner-temp/plan-page-self-test.txt: No such file or directory
plan_page: phases /tmp/tmplj53xvnu/repo/dev/programme/round9/phases.json: as_of: not ISO-8601 UTC (None)
plan_page: phases /tmp/tmplj53xvnu/repo/dev/programme/round9/phases.json: phases[0] x: unknown phase (one of round-start, finders, verify-judge, plan, fix-waves, stamps, instrument-triage, closure)
--- open-driver
open_driver self-test: 116 checks, 0 failed
tee: /opt/hpo/runner-temp/open-driver-self-test.txt: No such file or directory
--- ref-pruner
  PASS  receipts: an unreadable remote raises, not an empty listing
SELF-TEST PASS (103 checks)
tee: /opt/hpo/runner-temp/prune-refs-self-test.txt: No such file or directory
--- round-closeout
closeout self-test: 48 checks, 0 failed
tee: /opt/hpo/runner-temp/closeout-self-test.txt: No such file or directory
closeout: REFUSE: --orch-root is required (it names the state directory this run may collect; there is no default)
--- record-row-generator
gh_read self-test: 181 checks, 0 failed
record_row self-test: all checks passed
tee: /opt/hpo/runner-temp/record-row-self-test.txt: No such file or directory
--- review-packet
  ok   C wiring: gather and handoff read the landed carries and the hot files through landed_reading and hot_reading, and an unset train state is an unread boarded fact (None), not an empty train
review_packet self-test: 147 checks, 0 failed
tee: /opt/hpo/runner-temp/review-packet-self-test.txt: No such file or directory
--- review-carry
  ok   an unknown sha cannot decide
review_carry self-test: 35 checks, 0 failed
tee: /opt/hpo/runner-temp/review-carry-self-test.txt: No such file or directory
--- roster-editor
roster_edit: REFUSED: no dev/programme/rosters/wave-r<N>-groups.json at origin/main in /tmp/hpo-fr8-selftest-dpdhnfjo/drv3; pass --roster-path or --roster-ref
TOTAL: 0 error(s) across 1 file(s)
TOTAL: 0 error(s) across 1 file(s)
--- roster-library
  scope  18 registered stage(s), 0 absent from web-fix-wave.js KNOWN_STAGES
roster_lib self-test: 135 checks, 0 failed
tee: /opt/hpo/runner-temp/roster-lib-self-test.txt: No such file or directory
--- roster-sync-reconciler
roster_sync self-test: 98 checks, 0 failed
tee: /opt/hpo/runner-temp/roster-sync-self-test.txt: No such file or directory
--- seat-venv-recipe
  ok   --install-shims fixes the host-wide log home, not the caller's HPO_STATE_DIR
seat_venv self-test: 29 checks, 0 failed
tee: /opt/hpo/runner-temp/seat-venv-self-test.txt: No such file or directory
--- gh-call-log-shim
  ok   --log reads that file alone
gh_calls self-test: 229 checks, 0 failed
tee: /opt/hpo/runner-temp/gh-calls-self-test.txt: No such file or directory
--- state-doc-writer
roster_sync: REFUSED: git -C /tmp/tmp5v40etnr/sync-drv fetch -q origin +refs/heads/handoff/audit-r9-roster:refs/remotes/origin/handoff/audit-r9-roster (in .) failed: error: cannot lock ref 'refs/remotes/origin/train-hold': is at aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa but expected bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb
beat: roster-sync returned 2; nothing recorded, the next pass retries
state_docs: REFUSED: which round: no dev/programme/rosters/wave-r<N>-groups.json at main in /tmp/tmp99bt4sqw/two; pass --roster-path or --roster-ref
--- outside-contract
ok   tests.yml's laneskip step carries the same-repository conjunct: a fork head restores no lane proof and always runs
outside self-test: 266 checks, 0 failed
tee: /opt/hpo/runner-temp/outside-self-test.txt: No such file or directory
--- tick-loop
tick_loop self-test: 48 checks, 0 failed
tee: /opt/hpo/runner-temp/tick-loop-self-test.txt: No such file or directory
tools/audit/seat/tick_loop.sh: line 263: printf: write error: Broken pipe
--- selftest-absorb
  ok     mutant stop_orphans_tool (sh reaps on the timeout only): the stopped pass leaves its tool running
selftest_absorb self-test: 112 checks, 0 failed
tee: /opt/hpo/runner-temp/selftest-absorb-self-test.txt: No such file or directory
--- hooks-setup
hooks_setup: nothing to change
hooks_setup self-test: 74 checks, 0 failed
tee: /opt/hpo/runner-temp/hooks-setup-self-test.txt: No such file or directory
--- merge-train
roster_lib: WARNING: origin/main carries roster changes origin/handoff/audit-r11-roster has not merged; merge main into it
roster_lib: WARNING: origin/main carries roster changes origin/handoff/audit-r11-roster has not merged; merge main into it
roster_lib: WARNING: origin/main carries roster changes origin/handoff/audit-r11-roster has not merged; merge main into it
--- carry-check-and-the
carry_audit: --pr 'pr#3425' is not a pull request number: spell it #<N>
carry_audit self-test: 462 checks, 0 failed
tee: /opt/hpo/runner-temp/ca-self-test.txt: No such file or directory
--- ci-prelude
prelude self-test: 168 checks, 0 failed
tee: /opt/hpo/runner-temp/prelude-self-test.txt: No such file or directory
--- ci-shards
  ok   #3902: run.sh refuses a shard its plan does not hold, and runs nothing
shards self-test: 28 checks, 0 failed
tee: /opt/hpo/runner-temp/shards-self-test.txt: No such file or directory
--- gantt-and-verdict-audit
sweep_gantt self-test: 25 checks, 0 failed
tee: /opt/hpo/runner-temp/sweep-gantt-self-test.txt: No such file or directory
--- survivor-list
ok   tests/mutation_table.py still prints 'def survivor_sites(run: str | None) -> list[str]:'
survivor_list self-test: 20 checks, 0 failed
tee: /opt/hpo/runner-temp/survivor-list-self-test.txt: No such file or directory
--- ci-probe-instrument
ci_probe self-test: 55 checks, 0 failed
tee: /opt/hpo/runner-temp/ci-probe-self-test.txt: No such file or directory
--- ci-predictor
  ok   every JOB value is a name gate.REQUIRED owes
ci_predict self-test: 0 failed
tee: /opt/hpo/runner-temp/ci-predict-self-test.txt: No such file or directory
--- prepr
/root/ciproxy-logs/tmpikp15m4m.sh: line 1: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory
--- open-pr
/root/ciproxy-logs/tmp7lg7pqcc.sh: line 2: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory
--- pr-args
/root/ciproxy-logs/tmp3ki_u51r.sh: line 2: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory
--- beatd
/root/ciproxy-logs/tmp91o5d9tw.sh: line 2: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory
--- update-pr
/root/ciproxy-logs/tmpq7qk8h0_.sh: line 2: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory
--- selftest-scope
  ok   the live job settles the index in an untraced step before its first traced one
selftest_scope self-test: 185 checks, 0 failed
tee: /opt/hpo/runner-temp/selftest-scope-self-test.txt: No such file or directory
--- selftest-scope-mutants
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f0daccf0a90>: it's not found as __main__._fold_worker
SELFTEST-SCOPE MUTANTS: every mutant refused
tee: /opt/hpo/runner-temp/selftest-scope-mutants.txt: No such file or directory
--- SELFTESTS-SUMMARY

TOKENS input_tokens=238 output_tokens=38716 cache_creation_input_tokens=117998 cache_read_input_tokens=11544417 turns=103
METER started=2026-12-13T11:47:48Z finished=2026-12-13T12:50:58Z wall_s=3790 logs_bytes=2628856 model=withheld
