head=61cd74d545bbf1a980e0547be27088f1aeb75947
target=61cd74d545bbf1a980e0547be27088f1aeb75947
main=edecd2c82e02044f1836a99e06e00ba6779c11cf
merged-tree=1bf11054ba41c9ff155c0d5d3fcfd8e79df1ced6
run.sh rc=0 MODE: SCOPED -- 4 script(s) run, 38 scoped out. (stress.py scoped out, no alone-run owed)
selftests rc=1 (selftest_scope.py selected 52 steps; replayed 54 steps incl. launch/waiters from one RUNNER_TEMP; 53 rc=0, step 46 rc=1)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

## selftests step 46 FAIL: 'Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal' -> 'ci_predict self-test: 5 failed'
Reproduced alone on a second run (nothing else running): same 5 checks fail, so not load. Cause per the log: the base's copy of the governance / wave-script AGREEMENT lane reports an UNREGISTERED grammar
  "claude|[Aa]ntigravity|[Aa]ntigravity-(?:ide|cli|server|agent)" in tools/audit/seat/seat_gen.py, tools/audit/seat/seat_gen_selftest.py
(the first check also lists "ci-predict-plant-(\d+)-x" in tests/wood_advisor.py, tools/audit/archscore/score.py, a planted fixture). The ci_predict fixtures expect the unregistered count 0 or the planted one only. seat_gen*.py are in this PR's diff vs main.
Failing checks: grammar registered only in head's copy predicted red; grammar base tip shares and registers under HEAD editing only the lane predicted green; lane edit under branch merge predicted green; comment in lane predicted green; head lane copy exiting 1 predicted green.

### last 60 lines of step 46 log
  ok   null control: a step the diff names no file of is not replayed
  ok   env_seconds keeps the default for empty, junk, 0 and a negative; null control: 2.5 overrides it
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
  ok   every JOB value is a name gate.REQUIRED owes
ci_predict self-test: 5 failed

TOKENS input_tokens=139 output_tokens=43934 cache_creation_input_tokens=213475 cache_read_input_tokens=4566988 turns=72
METER started=2026-12-18T01:12:34Z finished=2026-12-18T01:59:47Z wall_s=2833 logs_bytes=1346827 model=claude-sonnet-5-5
