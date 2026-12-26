VERDICT: PASS

Decision: whether the four failures of the prediction tool's self-test show on a clean checkout of the tools batch head.
head=33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916 (refs/heads/handoff-wip/r12-batch-tools6)
origin/main=bb113e71a625d0147772f1ef50977e09192b802e (set locally, not fetched after)
Command: python3 tools/pr/ci_predict.py --self-test (detached, own rc below)
Result: 0 failed; the four failures did not reproduce on this clean checkout. The NOTE stale tree lines are notes, not failures.
Steps: unshallow fetch rc=0; update-ref rc=0; pip install -r tests/requirements-ci.txt rc=0; worktree rc=0; self-test rc=0.

Output (whole):
```
== unshallow
rc=0
== update origin/main
rc=0
== pip requirements
rc=0
== worktree
rc=0
== self-test
NOTE stale tree: 33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916 lacks origin/main bb113e71a625d0147772f1ef50977e09192b802e; roster read at origin/main
NOTE stale tree: 33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916 lacks origin/main bb113e71a625d0147772f1ef50977e09192b802e; roster read at origin/main
  ok   a carry to a live group of the roster is predicted green
NOTE stale tree: 33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916 lacks origin/main bb113e71a625d0147772f1ef50977e09192b802e; roster read at origin/main
  ok   a carry to a group the roster lacks is predicted red
NOTE stale tree: 33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916 lacks origin/main bb113e71a625d0147772f1ef50977e09192b802e; roster read at origin/main
  ok   a finding with no carry at all is predicted red
  ok   a file re-added at a path whose move landed is predicted red (rc 1)
  ok   the re-added path under a second commit is predicted red (rc 1)
  ok   the re-added path with its entry dropped from the staged manifest is predicted red (rc 1)
  ok   a new line citing a landed path is predicted red (rc 1)
  ok   a manifest that does not parse is predicted red (rc 1)
  ok   a comment citing nothing is predicted green (null control) (rc 0)
  ok   the re-added path staged and not committed is predicted green (null control) (rc 0)
  ok   an unregistered push site is predicted red (rc 1)
  ok   a guarded pusher's guard dropped in HEAD and restored in the index is predicted red (rc 1)
  ok   a line that pushes nothing and names the seat's home is predicted green (null control: CI judges with the runner's identity) (rc 0)
  ok   the push site staged and not committed is predicted green (null control) (rc 0)
  ok   a grammar registered only in the head's copy is predicted red (rc 1)
  ok   a grammar the base tip shares and registers, under a HEAD that only edits the lane, is predicted green (CI merges HEAD into the tip) (rc 0)
  ok   a grammar in two files the lane does not load, the lane untouched, is not run (null control: the key; prepr step 3f4 refuses it under either copy) (rc 0)
  ok   a lane edit under a branch merge, main already past it, is predicted green (null control: CI's origin/main is the base) (rc 0)
  ok   a comment in the lane is predicted green (null control) (rc 0)
  ok   a head copy of the lane that exits 1 is predicted green (null control: CI runs the base's) (rc 0)
  ok   the registration staged and not committed is predicted green (null control) (rc 0)
  ok   a self-testing tool the diff adds with no workflow run line is predicted red (rc 1)
  ok   an INERT read the host's inert_reads omit is predicted for the one host that runs it: a self-test named two lines from the file counts, one past the window does not, an inert_reads-only listing does not, and the file is never its own host
  ok   a plain read the host's closure omits is UNDER-SCOPED
  ok   null control: a record inside the host's closure is not
  ok   a read in the file's own closure but not the host's is graded under the host's key (null control for the file-key mutant: grading under the file's own key passes it)
  ok   a self-test the recorder cannot finish is a note, never a red
  ok   null control: a file the diff does not change is never recorded
  ok   a host runs the self-test by `--self-test` or the quoted `self-test` subcommand (lane_skip's shape); a comment, or a `self_test` table key, is no host
  ok   rekey: a key whose line only moved is re-keyed to its new line
  ok   rekey: a key whose line text changed is kept (null control)
  ok   rekey: a key whose text is on two lines at HEAD is kept (null control)
  ok   rekey: a key the inventory holds no such kind for at the new line is kept
  ok   rekey: a key outside ## Unpinned sites is never touched
  ok   rekey: exactly one key is re-keyed
  ok   an unwired self-testing tool the diff adds is predicted red
  ok   the same tool named by a workflow run line is not
  ok   null control: a tool main already carries is not this branch's
  ok   a planted MISMATCH on a changed instrument page is predicted red
  ok   null control: the same MISMATCH on a page the diff leaves alone
  ok   a planted target edited so its anchor is gone is predicted red
  ok   the same target with its anchor intact is predicted green
  ok   a diff touching only the driver runs it: the driver is its own target
  ok   null control: a diff touching no planted target runs no driver (the anchor is gone, no red)
  ok   a pool of only a comment-free file is predicted red
  ok   null control: a pool holding a commented file predicts nothing
  ok   a mixed pool still has a null control
  ok   an empty pool predicts nothing
  ok   an unpinned site in a comment-free file is refused, rc=1
  ok   null control: the same site in a commented file is no refusal, rc=0
  ok   tools/policy/vendor/markdown-it.min.js keys every restoring job
  ok   tools/policy/budget_raise_gate.py keys every restoring job
  ok   dev/governance/config/corpus_excluded.json keys no job (a data file CI reads as the branch has it)
  ok   a restored path the base tip lacks keys no job (nothing to restore it from)
  ok   the arm's job set is every restoring step the workflows hold (the enumeration rule's count)
  ok   the arm makes every pinned run but the agreement arm's and the exempt
  ok   every pinned run line is runnable as CI runs it (null control: no gap)
  ok   a run line passing a token RUN_TOKENS does not map is a gap
  ok   an exemption no run line holds is a gap
  ok   a run inside `$(...)` beside a quoted string, and a quoted `|` or newline, split as the shell does (null control: an unquoted `|` still ends the run)
  ok   pr-contract's retried gh reads grade no file and owe no token (null control: its preflight run is graded)
  ok   a second workflow's restored grader edited so the head passes what the base refuses is predicted red, job by job (the class, not governance.yml's three)
  ok   the same workflow with its program unedited and the corpus alone changed is not run (null control)
  ok   a run line reading the pull request's live state is run, predicted with what it ran without, and noted partial
  ok   an exclusion written into the restored grader is predicted red (#2916's shape)
  ok   an edit to a vendored file the grader requires is predicted red (round 3's markdown-it.min.js)
  ok   an edit to a gate the grader spawns is predicted red (round 2's budget_raise_gate.py)
  ok   the exclusion in the unrestored data file, the grader keyed by a comment, is predicted green (null control: the repair)
  ok   a corpus-only diff the base's grader refuses is not run (null control: the key; prepr runs the same copy CI does)
  ok   the inline exclusion staged and not committed is predicted green (null control)
  ok   a bash run line is a graded run: its $INTENDED is every issue the body closes and its stdin is the body
  ok   the event tokens are stood in (head, title, author), the stdout redirect is not an argument
  ok   a partial run's missing input is noted and is no verdict (null control: a plain run's refusal is)
  ok   two workflows sharing a job name are keyed `<stem>/<job>` apart
  ok   a run reading the body is skipped, noted, never passed, with no body to read (null control: the run that reads none still runs)
  ok   pr-contract's code-scanning wait grades no file and is exempt (null control: its preflight run is graded)
  ok   the closing line owes no repair when every red is a BOOTSTRAP (null control: one repairable red does)
  ok   predict reaches the graders arm by name (its call site, not only its helper)
  ok   a summary line the head stops printing is predicted red, in a's step and in c's, whose tool names a.sh
  ok   null control: the head still printing it is not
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
  ok   gated arms: GATED_ARMS is exactly self-test-reads, graders, step-replay, selftest-scope and class-ratchet
  ok   gated arms: a default call runs every ungated arm and none of the five named gated ones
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
NOTE stale tree: 33a9a0e73d92e8fcc9f8fa9d3b9668a3e374b916 lacks origin/main bb113e71a625d0147772f1ef50977e09192b802e; roster read at origin/main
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
  ok   class-ratchet: every class in class_ratchet.json declares its `reads`
  ok   class-ratchet: class-ratchet runs under --record-self-tests and by name, never on a default call
  ok   class-ratchet: select: the config selects every ratcheted class
  ok   class-ratchet: select: a tests/hastub module selects the three classes that import the package, and N-finally-return
  ok   class-ratchet: select: a translation selects only N-leaf-imports-solver
  ok   class-ratchet: select: tools/audit/enumerate.py and a round's D1/s3/out file select N-swallowed-failure
  ok   class-ratchet: select: manifest.json selects the three classes that find the tree by it
  ok   class-ratchet: select: a nested package .py selects the recursive classes and no top-level-only one
  ok   class-ratchet: domain: every tracked file the 25 quick enumerators open selects its class
  ok   class-ratchet: domain null: a read outside every scope, and a class the hook read nothing for, are named
  ok   class-ratchet: domain: the hook follows a child process given a PYTHONPATH of its own
  ok   class-ratchet: select: empty and non-py docs diffs select no class
  ok   class-ratchet: select: www JS selects N-finally-return, and N-step-grid only without --no-card
  ok   class-ratchet: select: tools/other.py selects only N-finally-return
  ok   class-ratchet: select: tools/replay/export.py selects N-finally-return and N-silent-zero
  ok   class-ratchet: select: services.yaml selects only N-step-grid
  ok   class-ratchet: select: top-level package .py selects every known class
  ok   class-ratchet: select: touching an enumerator selects that class and N-finally-return
  ok   class-ratchet: select: touching ratchet.py selects every known class
  ok   class-ratchet: select: a round-directory read selects its class with no round hardcoded
  ok   class-ratchet: select: a class with no `reads`, or one that is no list, fails closed on any non-empty diff
  ok   class-ratchet: null control 1 (non-production diff) skips enumerators even when tree holds a seam
  ok   class-ratchet: null control 2 (clean production diff) runs selected classes and passes
  ok   class-ratchet: positive control (planted +1 seam) predicts fast refusal
  ok   class-ratchet: repairs() names tests/class_ratchet.py on a CLASS RATCHET prediction only
  ok   class-ratchet: drop control emits advisory note and keeps rc=0
  ok   class-ratchet: pure deletion of a production file is selected by predict() (not dropped by tracked filter)
  ok   class-ratchet: silent enumerator predicts refusal
  ok   class-ratchet: a seam line the count does not hold predicts refusal
  ok   class-ratchet: a timed-out enumerator is silent, never a count
  ok   class-ratchet: a timed-out enumerator predicts refusal
  ok   class-ratchet: an enumerator failing on `import voluptuous` is a note
  ok   class-ratchet: an enumerator failing on `import heatpump_optimizer.gone` is a refusal
  ok   class-ratchet: a missing enumerator is named missing
  ok   class-ratchet: a diff deleting the config predicts refusal; a tree without one, untouched, does not
  ok   class-ratchet: a config-only diff recording a count below the tree predicts refusal
  ok   class-ratchet: unreadable class_ratchet.json predicts refusal
  ok   every JOB value is a name gate.REQUIRED owes
ci_predict self-test: 0 failed
SELFTEST_RC=0
```
