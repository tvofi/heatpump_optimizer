batch=a19c1343a92f5416c3eb996dfde7bcd195866e54
tree=1df804a14ead519c980b682f5b19a7bbc0945816
base=e62f56bbf76f39a2da9adcb5ec0b825167a74618
part=e (also pushed unchanged as part i)
sweep=parts e and i run as one sweep: all 135 selected steps, odd numbers belong to e, even to i
selected by tools/ci/selftest_scope.py select --base BASE --head BATCH: MODE: FULL, 135 of 135 gated steps
policy-lint-mutants rc=0 seconds=210 number=1(e)
fragment-check rc=0 seconds=0 number=2(i)
lane-skip-decision rc=0 seconds=0 number=3(e)
probe-bridge rc=0 seconds=0 number=4(i)
plan-public rc=0 seconds=1 number=5(e)
outside-intake rc=0 seconds=10 number=6(i)
bottleneck-alert rc=0 seconds=0 number=7(e)
scorecard rc=0 seconds=3 number=8(i)
toolchain rc=0 seconds=1 number=9(e)
replay_draws rc=0 seconds=0 number=10(i)
round-metrics rc=0 seconds=60 number=11(e)
token-ledger rc=0 seconds=2 number=12(i)
session-yield rc=0 seconds=3 number=13(e)
plant-recall rc=0 seconds=3 number=14(i)
finder-overlap rc=0 seconds=2 number=15(e)
owner-only-launcher rc=0 seconds=74 number=16(i)
corpus-mirror rc=0 seconds=103 number=17(e)
leak-detectors rc=0 seconds=1 number=18(i)
owner-only-channel rc=0 seconds=95 number=19(e)
loop-ledger rc=0 seconds=31 number=20(i)
field-coverage rc=0 seconds=18 number=21(e)
day-chart rc=0 seconds=0 number=22(i)
comment-poster rc=0 seconds=0 number=23(e)
record-predicate-sweep rc=0 seconds=0 number=24(i)
push-script-decisions rc=0 seconds=2 number=25(e)
app-push rc=0 seconds=52 number=26(i)
app-approval rc=0 seconds=42 number=27(e)
merge-main-bot rc=0 seconds=0 number=28(i)
superseded-run-canceller rc=0 seconds=1 number=29(e)
figure-block rc=0 seconds=0 number=30(i)
dependabot-merge-decision rc=0 seconds=0 number=31(e)
dependency-graph-census rc=0 seconds=0 number=32(i)
app-verdict-poster rc=0 seconds=4 number=33(e)
verdict-bus rc=0 seconds=152 number=34(i)
budget-raise-gate rc=0 seconds=4 number=35(e)
machinery-ratchet rc=0 seconds=8 number=36(i)
codeql-leg-scope rc=0 seconds=0 number=37(e)
merge-fast-path rc=0 seconds=0 number=38(i)
p3-move-ledger-and rc=0 seconds=0 number=39(e)
temp-or-machine-path rc=0 seconds=0 number=40(i)
bare-array-expansion rc=0 seconds=1 number=41(e)
push-names-the-host rc=0 seconds=16 number=42(i)
sweep-template rc=0 seconds=0 number=43(e)
orchestrator-tick rc=0 seconds=5 number=44(i)
selftest-wiring rc=0 seconds=0 number=45(e)
review-strength-enumerator rc=0 seconds=6 number=46(i)
critical-path-and-flow rc=0 seconds=1 number=47(e)
body-patch rc=0 seconds=35 number=48(i)
regret-oracle rc=0 seconds=43 number=49(e)
self-tests-outside-seat rc=0 seconds=507 number=50(i)
ci-watcher rc=0 seconds=2 number=51(e)
cloud-dispatcher rc=0 seconds=13 number=52(i)
cloud-relay rc=0 seconds=212 number=53(e)
obligations-ledger rc=0 seconds=3 number=54(i)
post-merge-record-line rc=0 seconds=0 number=55(e)
post-merge-bookkeeping rc=0 seconds=4 number=56(i)
roster-queue-runner rc=0 seconds=2 number=57(e)
owed-line-reader rc=0 seconds=0 number=58(i)
topic-grammar rc=0 seconds=0 number=59(e)
detached-launcher rc=0 seconds=0 number=60(i)
delivery-row-writer rc=0 seconds=0 number=61(e)
failure-log-reader rc=0 seconds=0 number=62(i)
features-block rc=0 seconds=0 number=63(e)
mutant-driver rc=0 seconds=33 number=64(i)
handoff-push rc=0 seconds=2 number=65(e)
handover-prompt rc=0 seconds=0 number=66(i)
pr-merger rc=0 seconds=23 number=67(e)
moved-path-reader rc=0 seconds=0 number=68(i)
plan-table rc=0 seconds=0 number=69(e)
gantt-drift rc=0 seconds=0 number=70(i)
plan-page rc=0 seconds=0 number=71(e)
dispatch-cap rc=0 seconds=0 number=72(i)
ci-priority rc=0 seconds=0 number=73(e)
open-driver rc=0 seconds=1 number=74(i)
seat-gen rc=0 seconds=6 number=75(e)
proof-watcher rc=0 seconds=0 number=76(i)
ref-pruner rc=0 seconds=1 number=77(e)
round-closeout rc=0 seconds=1 number=78(i)
programme-pulse rc=0 seconds=1 number=79(e)
record-row-generator rc=0 seconds=0 number=80(i)
gh-read-run rc=0 seconds=0 number=81(e)
resume-renderer rc=0 seconds=0 number=82(i)
review-packet rc=0 seconds=4 number=83(e)
review-carry rc=0 seconds=4 number=84(i)
roster-editor rc=0 seconds=22 number=85(e)
roster-ops-mutation-harness rc=0 seconds=3 number=86(i)
stamp-round-close-mutation rc=0 seconds=0 number=87(e)
ledger-mutation-harness rc=0 seconds=1 number=88(i)
mandate-guard-mutation-harness rc=0 seconds=0 number=89(e)
roster-library rc=0 seconds=3 number=90(i)
roster-sync-reconciler rc=0 seconds=1 number=91(e)
twin-run-reader rc=0 seconds=0 number=92(i)
seat-venv-recipe rc=0 seconds=0 number=93(e)
gh-call-log-shim rc=0 seconds=7 number=94(i)
cloud-setup-profile rc=0 seconds=0 number=95(e)
state-doc-writer rc=0 seconds=11 number=96(i)
outside-contract rc=0 seconds=6 number=97(e)
tick-loop rc=0 seconds=114 number=98(i)
heartbeat-andon rc=0 seconds=1 number=99(e)
beat-job-rows rc=0 seconds=67 number=100(i)
selftest-absorb rc=0 seconds=3 number=101(e)
hooks-setup rc=0 seconds=152 number=102(i)
offline-spy rc=0 seconds=0 number=103(e)
agy-local-ports rc=0 seconds=2 number=104(i)
throwaway-git-helper rc=0 seconds=0 number=105(e)
merge-train rc=0 seconds=86 number=106(i)
head-readiness rc=0 seconds=0 number=107(e)
carry-check-and-the rc=0 seconds=0 number=108(i)
train-launcher rc=0 seconds=36 number=109(e)
figure-check rc=0 seconds=0 number=110(i)
figure-census rc=0 seconds=0 number=111(e)
pin-rule rc=0 seconds=0 number=112(i)
github-rest-client rc=0 seconds=0 number=113(e)
ci-prelude rc=0 seconds=0 number=114(i)
ci-shards rc=0 seconds=0 number=115(e)
gate-predicate rc=0 seconds=0 number=116(i)
gate-sweep rc=0 seconds=0 number=117(e)
code-scanning-alert-lister rc=0 seconds=0 number=118(i)
ruleset-cut-over-instrument rc=0 seconds=0 number=119(e)
sweep-driver rc=0 seconds=0 number=120(i)
gantt-and-verdict-audit rc=0 seconds=26 number=121(e)
survivor-list rc=0 seconds=0 number=122(i)
mutant-router rc=0 seconds=0 number=123(e)
ci-probe-instrument rc=0 seconds=2 number=124(i)
code-scanning-wait rc=0 seconds=0 number=125(e)
ci-predictor rc=1 seconds=122 number=126(i)
local-alert-lister rc=0 seconds=0 number=127(e)
alert-lister-mutants rc=0 seconds=0 number=128(i)
prepr rc=2 seconds=0 number=129(e)
open-pr rc=0 seconds=0 number=130(i)
pr-args rc=0 seconds=0 number=131(e)
beatd rc=0 seconds=0 number=132(i)
update-pr rc=0 seconds=0 number=133(e)
selftest-scope rc=0 seconds=14 number=134(i)
selftest-scope-mutants rc=0 seconds=40 number=135(e)
scope rc=0 seconds=0
launch rc=0 seconds=0
unread rc=0 seconds=0

Deviations from the brief's replay, all recorded here: (1) the sweep was stopped once by the background time limit after step 97 and resumed from the recorded rows; no step ran twice. (2) app-approval and verdict-bus ran after unread, last, with nothing beside them. (3) PREPR_SKIP_CODE=1 and PREPR_SKIP_CLOSURES=1 were exported only for steps that run prepr.sh, open_pr.sh, update_pr.sh or handoff_push.sh, after an unset at the start, per the owner ruling. (4) setup-python (step 53), strace, drift and the artifact uploads did not run: SELFTEST_TRACE was empty, so no trace was taken, and python 3.14 was on PATH. (5) GATE_SCOPE=auto was set with GATE_SCOPE_BASE=BASE.

VERDICT: FAIL
Two steps are red. (a) ci-predictor rc=1 is red on BASE too (alone, batch rc=1, base rc=1, same 4 FAIL lines): a failure the batch did not cause, counted as failed. (b) prepr rc=2 is red only on the batch: its self-test gives 627 passed, 1 failed on the batch and 628 passed, 0 failed on BASE (alone, batch rc=2, base rc=0). The failing arm is inline_walk_line's null control (tools/pr/prepr.sh:3923). Its scratch tree copies only tests/harness_headers.py from the batch, and that file is new in the batch (+598 lines). Its blob b36292610a7c is identical at heads 4878, 4890, 4891, 4893, 4894 and 4895; head 4888 carries a different blob (f90ec48eeeb1). So the batch copy is one of those six, but which pull request added it is not shown, so no single PR is named.

Not a CPU-bound case: the harness-time-bound rule does not apply, because no harness timed out.

## FAIL lines and the last 60 lines of each red step's log (sanitized)
### ci-predictor (sweep log)
  ok   a self-testing tool the diff adds with no workflow run line is predicted red (rc 1)
  ok   an INERT read the host's inert_reads omit is predicted for the one host that runs it: a self-test named two lines from the file counts, one past the window does not, an inert_reads-only listing does not, and the file is never its own host
  ok   a self-test the recorder cannot finish is a note, never a red
  ok   a host runs the self-test by `--self-test` or the quoted `self-test` subcommand (lane_skip's shape); a comment, or a `self_test` table key, is no host
  ok   an unwired self-testing tool the diff adds is predicted red
  ok   gated arms: GATED_ARMS is exactly self-test-reads, graders, step-replay and selftest-scope
  ok   gated arms: null: --record-self-tests runs every arm, in order
ci_predict self-test: 4 failed
--- last 60 lines ---
  ok   null control: under the default budget both steps are replayed and none is left
  ok   a step that runs only after another step failed is not replayed alone; null control: one conditioned on another's success is
  ok   a step red at the base too is a note, not this branch's red
  ok   a step that outlives the bound at the head is UNMEASURED, not a red
  ok   null control: rc 1 at the head and 0 at the base is still predicted
  ok   a step whose recorded closure reads the changed file, its run text naming none, is replayed and predicted red
  ok   null control: a closure not holding the changed file is not replayed
  ok   a closure's `tools/lib/**` entry covers the changed file
  ok   no table: no recorded reader, nothing replayed, nothing raised
  ok   predict reaches the step-replay arm by name (its call site, not only its helper)
  ok   selftest-scope: a tree without the tool predicts nothing and runs nothing
  ok   selftest-scope: each refusal of precheck is a predicted instrument red; a step's names its record command
  ok   selftest-scope: precheck is run isolated, against the given base, in the tree
  ok   selftest-scope: rc 3 (no strace) is a note and no red
  ok   selftest-scope: rc 0 predicts nothing (null control)
  ok   selftest-scope: a precheck that could not run is a red, never a pass
  ok   selftest-scope: an indented line under an rc that is neither 0, 1 nor 3 is no refusal: the run is unreadable
  ok   selftest-scope: --only selftest-scope is an arm predict accepts (an unknown name is refused)
  ok   gated arms: GATED_ARMS is exactly self-test-reads, graders, step-replay and selftest-scope
  ok   gated arms: a default call runs every ungated arm and none of the four named gated ones
  ok   gated arms: null: --record-self-tests runs every arm, in order
  ok   gated arms: --only selftest-scope runs that arm alone
  ok   clone's round ref is the stale local branch before the fetch (tracking=True)
  ok   fetch_round_rosters takes root's remote-tracking ref
  ok   clone's round ref is the stale local branch before the fetch (tracking=False)
  ok   fetch_round_rosters leaves the ref and does not raise
  ok   ci_tree_run calls fetch_round_rosters on one `# mut:roundrefs` line
  ok   the seat's round ref is stale before the refresh
  ok   refresh_round_rosters moves it to origin's branch and returns no note
  ok   an unreachable origin leaves the ref, raises nothing and notes ROSTER UNFETCHED with git's reason (null control)
NOTE stale tree: a19c1343a92f5416c3eb996dfde7bcd195866e54 lacks origin/main 9f0a815d3cfc8550aa5fcfe082f1b55ef24484b7; roster read at origin/main
  ok   predict with a body refreshes the round rosters and notes a failed refresh
  ok   predict without a body fetches nothing (null control)
  ok   with the stacked base named main, the stack's own merge is on the walk (fail-before)
  ok   before origin/main resolves, the base is its own main line tip
  ok   a stacked base's main line tip is its merge base with origin/main
  ok   with that tip named main, the stack's own merge is off the walk
  ok   a base on main's line is its own tip (null)
  ok   ci_tree_run names main_line_tip origin/main on one `# mut:stackbase` line
  ok   a bare-name import executed in process makes seat/grammar.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/grammar.py as INERT READS or pairs it for --apply-inert
  ok   a bare-name import executed in process makes seat/nested.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/nested.py as INERT READS or pairs it for --apply-inert
  ok   a bare-name import executed in process makes seat/spelled.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/spelled.py as INERT READS or pairs it for --apply-inert
  ok   a bare-name import executed in process makes seat/sub/leaf.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/sub/leaf.py as INERT READS or pairs it for --apply-inert
  ok   the executing script is named for its --single re-record
  ok   its repair line names INERT_EXCEPT, not --apply-inert
  ok   null control: no UNDER-SCOPED INERT line, no such repair line
  ok   null control: a new INERT sibling nothing imports stays INERT READS and paired
  ok   null control: the same edge to a non-INERT target is plain UNDER-SCOPED, unpaired
  ok   a package's `from datetime import x` draws no edge to its own datetime.py
  ok   null control: the same directory with no __init__.py is a script's own root
  ok   a name both a SEARCH root and the own directory resolve takes the SEARCH root's
  ok   null control: with no SEARCH candidate the own directory resolves it
  ok   the --single repair line sums the scripts' per-script recordings (42 s), not a legacy table's
  ok   null control: a script with no recording adds 0 s
  ok   every JOB value is a name gate.REQUIRED owes
ci_predict self-test: 4 failed

### prepr (sweep log)
  ok   a settings file whose hook is self-test-fails is refused
  ok   the session-start self-test passes while git's clock ticks between its reports (null control)
  ok   a raw repository build in an instrument self-test is refused
  ok   6d asks the predictor to record each changed file's own self-test (SELF-TEST READS)
  ok   and predict_line turns its fifth argument into --record-self-tests on the predictor's command line
  ok   a change to prepr.sh owes the self-test
  ok   a change to a program a step runs owes the self-test
  ok   a change to a fixture owes the self-test
  ok   a mktemp file or directory inside the self-test lands under its root
  ok   the main flow calls take_slot at the mutants, field coverage, self-test, closures and diff-mutants steps (and defines it once; 3f5 is light and stays unleased)
  ok   the self-test runs inside the slot
  ok   gate_priority.py's derived-default self-test passes
  ok   the self-test checks the floor, then takes its temp root, before any fixture
  ok   and 3h's self-test, the heaviest, runs through heavy_run
  ok   (P841) tools/pr/hunks.py self-test passes
627 passed, 1 failed
--- last 60 lines ---
  ok   the main flow starts the summary after step 1 and ends on its result line
  ok   merged_steps: tests/structure.py passes on HEAD merged with a clean main (the (d) arm's null control)
  ok   (d) a clean merge whose tests/structure.py fails is refused, though HEAD alone passes
  ok   a full run's merged_steps leaves ci predict to step 6d
  ok   (e) under PREPR_SKIP_CODE a ci predict red on the merged main is refused
  ok   and passes once main is green again (the (e) arm's null control)
  ok   a head that does not merge cleanly with main is refused, never measured on HEAD alone
  ok   receipt: a passing run with a body writes <HEAD sha> <tree sha> in the git dir
  ok   receipt: PREPR_SKIP_CLOSURES alone still writes one
  ok   receipt: a refused run writes none
  ok   receipt: a run with no body writes none
  ok   receipt: a PREPR_SKIP_CODE run (app_push --reuse) writes none
  ok   receipt: any other PREPR_SKIP_* writes none
  ok   receipt: a dirty tree writes none
  ok   receipt: HEAD moved past the run's start (a commit landing mid-run) is refused and writes none
  ok   receipt: a run whose start HEAD was not read writes none
  ok   receipt: --body-check writes none
  ok   body_push: the receipt at the code head becomes the Prepr: trailer
  ok   body_push: a receipt at a sha not in the code head gives none, and names it
  ok   body_push: a receipt whose tree is not the head's gives none, and names it
  ok   body_push: a receipt whose tree is the head's but whose sha (an ancestor) is not gives none
  ok   (a) a PREPR_SKIP_CODE run takes no heavy slot and drops the code-keyed steps
  ok   (a) and runs tests/structure.py and ci predict on HEAD merged with main, once each
  ok   (a) a run with a body removes an earlier receipt first, so one that writes none leaves none
  ok   (a, receipt) a receipt ref at HEAD's tree covers the code lane: no heavy slot, the code-keyed steps dropped
  ok   (a, receipt) null control: with the ref deleted nothing covers it
  ok   (a, receipt) an uncovered receipt hands step 3h's trigger the paths it did not measure
  ok   (a, hotfix) the main flow on a hotfix branch prints the scope line and the hotfix code-steps line, not a receipt reuse
  ok   (a, hotfix) null control: the caller's skips set, the same branch prints no scope line and the receipt line
  ok   (hotfix) a roster-classed hotfix branch prints the scope line and the hotfix code-steps line (never a receipt claim), and defaults both skips on in this shell only
  ok   (hotfix) null control: a non-hotfix branch prints nothing and sets neither skip
  ok   (hotfix) an explicit empty PREPR_SKIP_CODE (a full code run) wins; the closures default stays
  ok   (hotfix) an explicit empty PREPR_SKIP_CLOSURES wins; the code default stays
  ok   (hotfix) explicit values pass through unchanged and, both set, no scope line; a caller's own value is still a receipt reuse
  ok   (hotfix) the hotfix code-steps line is keyed to the roster's scoping, not to the value: a caller's literal PREPR_SKIP_CODE=hotfix is a receipt reuse
  ok   (hotfix) end to end: hotfix_class answers 1 for the roster's hotfix group only, through gate_priority.py --hotfix
  ok   (hotfix) null control: the same fixture's lease priority is 2 and 1, so the 1 / 0 above is the class, not the priority
  ok   (hotfix) the main flow decides the scope once, before REUSE is read from PREPR_SKIP_CODE
  ok   (P806) app_push:* caller defaults to PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1
  ok   (P806) null control: non-app_push caller leaves skips unset
  ok   (P806) PREPR_FULL='<reason>' skips both app_push and hotfix scoping
  ok   (P806) PREPR_FULL clears inherited PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES
  ok   (P806) receipt_cover is skipped when PREPR_FULL is set
  ok   (P806) blank PREPR_FULL refuses (exit 2)
  ok   (P806) code_steps_line names scoped default rather than a receipt
  ok   (P806) scopes_ledger_line refuses a D5 ledger seat over max_units
  ok   (P806) scopes_ledger_line checks all seats of a dim when ledger.max_units changes
  ok   (P806) scopes_ledger_line passes once scopes.json raises/recuts the seat (null control)
  ok   (P806) scopes_ledger_line skips when no D5/D6 ledger file changed
  ok   (P841) tools/pr/hunks.py self-test passes
  ok   (P841) lang_subsets_line prints advisory SUBSET line for strict language subset
  ok   (P841) lang_subsets_line stays silent when no subset literal is added (null control)
  ok   (P839) rule C advises when body omits a drawn LINE_REVERT site
  ok   (P839) rule C still advises when body names the line with no outcome word
  ok   (P839) rule C still advises on 'No proof for m.py:2 yet.'
  ok   (P839) rule C still advises on 'PENDING m.py:2 LINE_REVERT'
  ok   (P839) rule C is silent when body names PROOF for the LINE_REVERT site (null control)
  ok   (P839) rule C skips when no LINE_REVERT is drawn (null control)

627 passed, 1 failed

## Alone reruns (batch, then BASE)
ci-predictor-batch rc=1
prepr-batch rc=2
ci-predictor-base rc=1
prepr-base rc=0

Not part of this verdict: the closures job (part f).

TOKENS input_tokens=226 output_tokens=64240 cache_creation_input_tokens=265310 cache_read_input_tokens=9402194 turns=112
METER started=2026-12-23T18:52:47Z finished=2026-12-23T20:23:53Z wall_s=5466 logs_bytes=1392994 model=withheld
