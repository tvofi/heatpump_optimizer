head=2200b5f6a45ea9f5b848003c0a8a43ac10adabd1
target=HEAD
main=a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3
merged-tree=d1a40df0cb7a117979698349039bb26c0aa4833e
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=1 MODE: FULL, every gated step run (governance.yml is a gate file); 136 steps ok, 1 failed: ci-predictor
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
closure-check rc=0
VERDICT: FAIL

## The failure
Step ci-predictor (python3 -I tools/pr/ci_predict.py --self-test): 5 arms fail, all on one line:
UNREGISTERED "    timeout-minutes: (\\d+)" in tests/entities.py, tests/replay.py
The closures-limit check this pull request adds to tests/entities.py (_CLOSURES_CAP) uses a pattern tests/replay.py also carries, and tools/policy/agreement.mjs has no registration for the pair.
Control, node tools/policy/agreement.mjs run on each tree: main a1e6856484a1f321dfe4ee552ffcc39f7f9c72d3 unregistered=0; merged tree unregistered=1.
Per ci_predict's own text, governance / wave-script grades with the base's copy of the lane, so a registration added only in this head would still be refused there; a check in tests/entities.py that does not repeat the pattern avoids that.

## Notes
- run.sh: ALL TEST SCRIPTS PASSED; tests/stress.py passed in it, so no alone re-run was owed.
- Full closures derive: rc=0, 05:51:45 to 06:41:04 UTC, three lanes, nothing else of this seat's running but the heartbeat; every recorded script exit 0.
- run.sh ran in one worktree of the merged commit, the self-tests and quick checks in a second, the closures job in a third, all at the same commit.
- The self-tests ran beside run.sh. Steps strace and drift were not run: the workflow runs them only on a push. regret-oracle used this seat's Python 3.14.
- owed-reds (print only) rc=0: tests / fast (3.14); tests / mutation; tests / typing; validate / validate-hacs (last 4 lines of its output)

## ci-predictor log, last 60 lines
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
TOKENS input_tokens=79 output_tokens=22982 cache_creation_input_tokens=137584 cache_read_input_tokens=4128946 turns=41
METER started=2026-12-23T04:20:00Z finished=2026-12-23T06:41:24Z wall_s=8484 logs_bytes=5194417 model=withheld (session rule: no model id in pushed content)
