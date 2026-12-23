head=422c3863e6941a87f9a35f1bb59502daa0dfbf77
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=67408c13bbd22eac1cace408df0882652f8f81a4
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 9 scoped out.
selftests rc=1 policy-lint-mutants fragment-check probe-bridge round-metrics owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval merge-main-bot dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train pin-rule ci-prelude ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## The one standing red: ci-predictor (reproducible, from this PR)

`python3 ...ci_predict` self-test: 5 failed. All five carry the same line:
`AGREEMENT UNREGISTERED "\\$\\{[^}]*\\}" in tests/card.mjs, tools/audit/harnesses/r10_card_user_text.mjs`
`node tools/policy/agreement.mjs` run directly: unregistered=1 at the PR head, unregistered=0 at main (both exit rc 1 here, with refused=7 at both, so the rc alone does not separate them).
The regex now in tests/card.mjs is shared with r10_card_user_text.mjs and unregistered. The predictor names governance / wave-script as the CI job this turns red.

## prepr: failed once, passed on re-run

First run (beside the gate and the other self-tests): 626 passed, 2 failed (the two FAIL lines are below). Re-run with only the gate running: rc 0, 628 passed, 0 failed. Cause not established; consistent with load or a transient read. It is not counted as a standing red; selftests rc=1 stands on ci-predictor.

Notes: run.sh and the self-tests ran at the same time in two worktrees of the same tree. regret-oracle ran with PY unset, its documented replay path. The model id is left out of the METER line because this session's rules forbid model ids in pushed files.

### prepr first-run FAIL lines
```
  FAIL a commit with no check run yet is read cold with the other 519 (no red stands) (got 3:the check runs at a7bd83437bd9a7bd72938355d955e848069b2579 could not be read, so the ancestry reds are UNCHECKED this run, not confirmed empty:192, wanted 0::520)
  FAIL a red landing on that commit in the hour is named on the warm read: it and the tip alone are read again, never kept (got 0:closures:330, wanted 0:closures:2)
```
### ci-predictor FAIL lines
```
  FAIL a grammar registered only in the head's copy is predicted red (rc 1)
  FAIL a grammar the base tip shares and registers, under a HEAD that only edits the lane, is predicted green (CI merges HEAD into the tip) (rc 1)
  FAIL a lane edit under a branch merge, main already past it, is predicted green (null control: CI's origin/main is the base) (rc 1)
  FAIL a comment in the lane is predicted green (null control) (rc 1)
  FAIL a head copy of the lane that exits 1 is predicted green (null control: CI runs the base's) (rc 1)
```
### ci-predictor log, last 60 lines
```
  ok   a spent replay budget replays the step naming the changed file first and leaves the rest to CI, named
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
ci_predict self-test: 5 failed
```
### selftests replay log, last 60 lines
```
missing ids []
step launch rc=0 0s
step policy-lint-mutants rc=0 199s
step fragment-check rc=0 1s
step probe-bridge rc=0 0s
step round-metrics rc=0 63s
step owner-only-launcher rc=0 89s
step owner-only-channel rc=0 103s
step field-coverage rc=0 16s
step push-script-decisions rc=0 2s
step app-push rc=0 50s
step app-approval rc=0 38s
step merge-main-bot rc=0 1s
step dependency-graph-census rc=0 0s
step verdict-bus rc=0 132s
step budget-raise-gate rc=0 4s
step codeql-leg-scope rc=0 0s
step temp-or-machine-path rc=0 0s
step bare-array-expansion rc=0 1s
step push-names-the-host rc=0 6s
step orchestrator-tick rc=0 4s
step review-strength-enumerator rc=0 7s
step critical-path-and-flow rc=0 1s
step body-patch rc=0 30s
EXPR regret-oracle ['PY'] {'PY': '${{ steps.regret-oracle-python.outputs.python-path }}'}
step regret-oracle rc=0 42s
step self-tests-outside-seat rc=0 458s
step record-row-generator rc=0 1s
step review-packet rc=0 4s
step roster-library rc=0 3s
step seat-venv-recipe rc=0 1s
step gh-call-log-shim rc=0 7s
step outside-contract rc=0 4s
step tick-loop rc=0 114s
step selftest-absorb rc=0 4s
step hooks-setup rc=0 155s
step agy-local-ports rc=0 2s
step throwaway-git-helper rc=0 1s
step merge-train rc=0 84s
step pin-rule rc=0 0s
step ci-prelude rc=0 0s
step ci-shards rc=0 0s
step ci-probe-instrument rc=0 2s
step ci-predictor rc=1 124s
step prepr rc=2 0s
step open-pr rc=0 0s
step pr-args rc=0 0s
step beatd rc=0 0s
step update-pr rc=0 0s
step selftest-scope rc=0 15s
step selftest-scope-mutants rc=0 43s
step unread rc=0 0s
SELFTESTS rc 1
```
### owed-reds (record only)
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
TOKENS input_tokens=59 output_tokens=15126 cache_creation_input_tokens=109066 cache_read_input_tokens=2346003 turns=30
METER started=2026-12-23T03:58:32Z finished=2026-12-23T05:30:55Z wall_s=5543 logs_bytes=24620056 model=withheld
