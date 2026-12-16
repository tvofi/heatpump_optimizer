head=a44999271039934161e2517402517e56082cd426
target=HEAD
main=b07ba1e0a4ec9f2f5f6b398eb8a05caa9e338e85
merged-tree=116d24ce080fc43490797b4ed476e0e5610ca923
run.sh rc=0 MODE: SCOPED -- 36 script(s) run, 5 scoped out. (NOT RUN block reports 4 scoped out; 38 TEST SCRIPT(S) PASSED)
selftests rc=1 (57 of 83 selected steps nonzero; driver tests/ci/selftest_step.sh per step; see tails below)
structure rc=0 (STRUCTURE RATCHET PASSED)
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

NOTES: run.sh FAIL-prefixed lines at runsh.log:12963-13098 are inside a block whose summary is ok; not individually verified as expected negatives. Selftest nonzero steps are NOT verified environmental: several logs show '0 failed', others show missing /opt/hpo/runner-temp, unexpanded ${{ }} (regret-oracle rc=127), and a pickling error in selftest-scope-mutants. Not attributable until reproduced with CI's runner environment.

=== selftest summary
SUMMARY total=83 nonzero=57
NONZERO ('session-yield', 1)
NONZERO ('figure-block', 1)
NONZERO ('verdict-bus', 1)
NONZERO ('budget-raise-gate', 1)
NONZERO ('machinery-ratchet', 1)
NONZERO ('codeql-leg-scope', 1)
NONZERO ('merge-fast-path', 1)
NONZERO ('p3-move-ledger-and', 1)
NONZERO ('orchestrator-tick', 1)
NONZERO ('review-strength-enumerator', 1)
NONZERO ('critical-path-and-flow', 1)
NONZERO ('body-patch', 1)
NONZERO ('regret-oracle', 127)
NONZERO ('cloud-dispatcher', 1)
NONZERO ('cloud-relay', 1)
NONZERO ('obligations-ledger', 1)
NONZERO ('post-merge-record-line', 1)
NONZERO ('post-merge-bookkeeping', 1)
NONZERO ('roster-queue-runner', 1)
NONZERO ('topic-grammar', 1)
NONZERO ('mutant-driver', 1)
NONZERO ('handover-prompt', 1)
NONZERO ('pr-merger', 1)
NONZERO ('moved-path-reader', 1)
NONZERO ('plan-page', 1)
NONZERO ('open-driver', 1)
NONZERO ('ref-pruner', 1)
NONZERO ('round-closeout', 1)
NONZERO ('record-row-generator', 1)
NONZERO ('review-packet', 1)
NONZERO ('review-carry', 1)
NONZERO ('roster-editor', 1)
NONZERO ('roster-library', 1)
NONZERO ('roster-sync-reconciler', 1)
NONZERO ('seat-venv-recipe', 1)
NONZERO ('gh-call-log-shim', 1)
NONZERO ('state-doc-writer', 1)
NONZERO ('outside-contract', 1)
NONZERO ('tick-loop', 1)
NONZERO ('selftest-absorb', 1)
NONZERO ('hooks-setup', 1)
NONZERO ('agy-local-ports', 1)
NONZERO ('merge-train', 1)
NONZERO ('carry-check-and-the', 1)
NONZERO ('ci-prelude', 1)
NONZERO ('ci-shards', 1)
NONZERO ('gantt-and-verdict-audit', 1)
NONZERO ('survivor-list', 1)
NONZERO ('ci-probe-instrument', 1)
NONZERO ('ci-predictor', 1)
NONZERO ('prepr', 1)
NONZERO ('open-pr', 1)
NONZERO ('pr-args', 1)
NONZERO ('beatd', 1)
NONZERO ('update-pr', 1)
NONZERO ('selftest-scope', 1)
NONZERO ('selftest-scope-mutants', 1)

=== last 60 lines of selftests/session-yield.log
tee: /opt/hpo/runner-temp/session-yield-self-test.txt: No such file or directory
  ok   simple commands: `2>&1` is no separator, `|`, `&&`, `;` and a newline are
  ok   an instrument is a tracked file, by relative, ./ or absolute path; an untracked one is none
  ok   a run is the command word or an interpreter's script, past assignments and wrappers; a file read as an argument is no run of it
  ok   a quoted instrument path is the path; an unbalanced quote falls back to the separators
  ok   every instrument's declared wait code is deferred, and only there
  ok   sessions and subagent files read per class; the class given no dir prints NO-READ, never 0
  ok   loads per rule from nested_memory lines, subagent files included, a rule never loaded at 0
  ok   refusals by exit status: prepr exit 2, app_push 1, push.sh 2, bus.sh 1, the hook, the subagent's x.py
  ok   prepr's REFUSE pr-body, an Edit, then exit 0 reads fix
  ok   app_push's REFUSE then a git push carrying an ALLOW_ token reads override
  ok   push.sh exit 2 in its column form is a refusal (not argparse's usage), never re-run: nothing
  ok   bus.sh's `BUS refused` (no leading REFUSE) is a refusal by its exit, its line carried; re-run passing with no edit between, it reads nothing, not fix
  ok   a hook denial is the hook's refusal
  ok   a subagent's refusal is its own row, its outcome read in its own file (a git commit between: fix)
  ok   structural rows: usage, crash, not-run, killed, deferred (75 and merge_pr's declared 3), masked, marked at exit 0, unread (a background run)
  ok   a Workflow call prints its script, time and notified status
  ok   --since past every event reads 0 refusals and 0 loads (the window's null control)
  ok   --until is exclusive at the boundary (T(1) excludes T(1) events)
  ok   exit 3 is deferred only where the instrument declares it: from x.py it is a refusal
  ok   exit 2 is usage only in argparse's form, even after leading blank lines
  ok   _text unwraps nested dicts/strings in lists and _stamp_of returns '' when absent
  ok   null control: an instrument that passed and an untracked command's non-zero exit log 0 refusals
  ok   no stray refusal row in the quiet report
  ok   a --repo that is no checkout refuses
  ok   antigravity report preserves lines[:2] and prints agy-brain session count
  ok   antigravity absent --agy-brain prints NO-READ without zeroing (null control)
  ok   antigravity view_file loads rule while run_command sed does not
  ok   antigravity run_command exit code + replace_file_content -> fix, Cortex exitCode 2 -> nothing, BeforeTool hook -> hook refusal, IsDaemon -> unread
  ok   parallel id-less functionCall parts keep every rule load and refusal
  ok   CORTEX_STEP_TYPE_REPLACE_FILE_CONTENT resolves Cortex refusal to outcome=fix
  ok   non-daemon background task and exitless error read unread while non-bash hook denial records hook refusal
  ok   antigravity --until excludes Cortex steps at or after cutoff and --since is inclusive across arms
  ok   CLI accepts absent --agy-brain leaving it NO-READ while keeping local reads
  ok   CLI accepts --agy-brain alone without --projects
  ok   CLI still refuses absent --projects rc 2
  ok   CLI refuses absent --projects and --agy-brain rc 2
  ok   --self-test --no-mutants skips in-process mutants
  ok   mutant agy_exit_banner_ignored killed by: antigravity run_command exit code + replace_file_content -> fix, Cortex exitCode 2 -> nothing, BeforeTool hook -> hook refusal, IsDaemon -> unread
  ok   mutant replace_file_content_not_edit killed by: antigravity run_command exit code + replace_file_content -> fix, Cortex exitCode 2 -> nothing, BeforeTool hook -> hook refusal, IsDaemon -> unread
  ok   mutant view_file_not_read killed by: antigravity view_file loads rule while run_command sed does not
  ok   mutant absent_agy_brain_zeroed killed by: antigravity absent --agy-brain prints NO-READ without zeroing (null control)
  ok   mutant cortex_run_command_ignored killed by: antigravity run_command exit code + replace_file_content -> fix, Cortex exitCode 2 -> nothing, BeforeTool hook -> hook refusal, IsDaemon -> unread
  ok   mutant parallel_function_call_overwrite killed by: parallel id-less functionCall parts keep every rule load and refusal
session_yield self-test: 43 passed, 0 failed

=== last 60 lines of selftests/figure-block.log
tee: /opt/hpo/runner-temp/figure-block-self-test.txt: No such file or directory
  ok   a body with no block passes, its free-form line beside it (null control)
  ok   render prints the base registry's instrument at the head
  ok   a body storing a rendered block is refused, the block named
  ok   an empty marker is refused: no writer fills it
  ok   a typed block is refused
  ok   two stored blocks are two refusals
  ok   a malformed marker is refused, not skipped
  ok   an unclosed block is refused
  ok   a close marker with no block above it is refused
  ok   a second close marker after a closed block is refused too
  ok   a marker cut short of its name is refused
figure_block verify: 0 stored block marker(s) refused
  ok   a body with no stored block passes at a head moved under it
  ERROR   [figure-block] line 3: a stored figure block (`mb`); a body stores no rendered figure -- pr-contract renders the registered instruments at the head it grades into its job summary. Delete the block: `figure_block.py strip <body>`
figure_block verify: 1 stored block marker(s) refused
  ok   and the block rendered at the old head, stored, is refused there
figure_block: stripped 2 block(s)
figure_block verify: 0 stored block marker(s) refused
  ok   strip deletes each stored block and keeps every other line
figure_block: stripped 0 block(s)
  ok   null: strip writes nothing to a body with no block
  ok   strip refuses an unclosed block and leaves the file
  ok   an instrument registered only by the head is refused (null: the base's own mb renders above)
  ok   an unknown name is refused
  ok   an instrument that exits non-zero is refused
  ok   a program main changed or added after the fork runs as the base's and is not the head's diff
  ok   null: a file the instrument's run leaves changed in the head's tree is still listed
figure_block self-test: 21 checks, 0 failed

=== last 60 lines of selftests/verdict-bus.log
  ok   R11: a red inherited with main's tip still red names the wait for main's fix
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.7R4XvRQxFH/origin.git'
  ok   null control (R11): a red with the inherited read CLEAR says nothing of inheritance
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.7R4XvRQxFH/origin.git'
  ok   R11: a moved head refuses before any inherited read
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.7R4XvRQxFH/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.7R4XvRQxFH/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.7R4XvRQxFH/origin.git'
  ok   and dispatches once the group's carries name the pull request (P310, the null control)
  ok   a body's own-group status line passes when the head ref is the group's branch (CARRY-LANDED-OWN-TOPIC)
  ok   null control: the same line under another group's head ref is still refused
  ok   an unreadable body is still reported by carry_landed, and the dispatch goes on (CARRY-LANDED-UNREAD)
  ok   the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)
  ok   a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)
  ok   watch --once under a live watcher's lock refuses and names its pid (P102)
  ok   null control: a dead watcher's lock is taken over, the pass runs, and its exit releases the lock
  ok   adopt: an allowlisted contributor's merge verdict on a class-F head is proposed on review/7
  ok   ... its first line the contributor's, with the provenance line and the fork's evidence
  ok   ... under a dispatch record whose reviewer is outside:<login>
  ok   ... after main's policy_lint --pr-body and carry_audit.py ran over the live body
  ok   ... and the throwaway worktree of main is gone
  ok   ... and bus.sh confirm signs and posts it as any reviewer's proposal
  ok   adopt refuses a head touching the class-R path tools/pr/x.py, moving nothing
  ok   adopt refuses a head touching the class-R path .github/workflows/x.yml, moving nothing
  ok   adopt refuses a head touching the class-R path tests/closures.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/golden/x.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/structure_budgets.json, moving nothing
  ok   adopt refuses a head touching the class-R path dev/governance/config/outside_contributors.json, moving nothing
  ok   adopt refuses a head touching the class-R path newroot.txt, moving nothing
  ok   adopt refuses a head touching the class-R path scripts/x.sh, moving nothing
  ok   adopt refuses a head touching a class-O path with no owner read, moving nothing
  ok   adopt refuses a verdict naming a commit that is not the live head, moving nothing
  ok   adopt refuses a blocked verdict, moving nothing
  ok   adopt refuses a comment whose first line is outside the grammar, moving nothing
  ok   adopt refuses a VERDICT.md whose first line is not the comment's, moving nothing
  ok   adopt refuses a review commit holding a file beside VERDICT.md and ev/, moving nothing
  ok   adopt refuses an evidence path with a space, moving nothing
  ok   adopt refuses a body main's policy_lint refuses, moving nothing
  ok   adopt refuses a body main's carry_audit refuses, moving nothing
  ok   adopt refuses a comment by an account that is not the allowlist entry, moving nothing
  ok   adopt refuses a head branch name a shell would expand, moving nothing
  ok   adopt refuses by MAIN's copy of outside.py, not this checkout's (which admits), moving nothing
  ok   adopt-from-main refuses to run from a tree that is not the main it was handed
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 261 checks, 1 failed

=== last 60 lines of selftests/budget-raise-gate.log
  ok   tests/mutation_budgets.json: null control, the file against itself
  ok   tests/mutation_budgets.json: every cap moved the strict way is routine (2 cap(s))
  ok   tests/mutation_budgets.json: every cap moved the loose way is a raise
  ok   tests/stress_budgets.json: has a schema
  ok   tests/stress_budgets.json: carries at least one cap the gate reads
  ok   tests/stress_budgets.json: null control, the file against itself
  ok   tests/stress_budgets.json: every cap moved the strict way is routine (216 cap(s))
  ok   tests/stress_budgets.json: every cap moved the loose way is a raise
  ok   tests/structure_budgets.json: has a schema
  ok   tests/structure_budgets.json: carries at least one cap the gate reads
  ok   tests/structure_budgets.json: null control, the file against itself
  ok   tests/structure_budgets.json: every cap moved the strict way is routine (21 cap(s))
  ok   tests/structure_budgets.json: every cap moved the loose way is a raise
  ok   tests/typing_budgets.json: has a schema
  ok   tests/typing_budgets.json: carries at least one cap the gate reads
  ok   tests/typing_budgets.json: null control, the file against itself
  ok   tests/typing_budgets.json: every cap moved the strict way is routine (2 cap(s))
  ok   tests/typing_budgets.json: every cap moved the loose way is a raise
  ok   e2e: a routine edit exits 0 (null control)
  ok   e2e: ... reads no reviews
  ok   e2e: ... compares at the fork point, not the moved base
  ok   e2e: ... and reports every budget file it read
  ok   e2e: a budget file moved to its new path, unchanged, is no raise (R9-RO-2)
  ok   e2e: ... and one raised as it moved is a raise, named at its old path
  ok   e2e: an unapproved raise exits 1
  ok   e2e: ... names the raise
  ok   e2e: ... after asking for this PR's reviews, every page
  ok   e2e: a raise approved on the head, on the second page, exits 0
  ok   e2e: a raise whose latest approval is stale exits 1
  ok   e2e: a raise approved at the head under a mandate in force exits 0
  ok   e2e: ... after reading the comment, every record issue since it was written, then the body
  ok   e2e: ... after running the base's scorer three-dot, fork to head
  ok   e2e: ... and leaving no scratch worktree behind
  ok   e2e: a planted false IMPROVES under a mandate exits 1, naming the measured figure
  ok   e2e: ... and on a head whose own scorer prints it under a mandate exits 1, naming the measured figure
  ok   e2e: ... and exits 1 when the body has no raise justification
  ok   e2e: ... and exits 1 when the body read fails
  ok   e2e: ... and exits 1 once tvofi revokes it
  ok   e2e: a cited mandate that does not exist exits 1
  ok   e2e: a mandate read that fails otherwise exits 1
  ok   e2e: a reviews read that exits non-zero exits 1, whatever it printed
  ok   e2e: a cap edited to NaN exits 1
  ok   e2e: an added budget file with no schema exits 1
  ok   e2e: a deleted budget file exits 1
  ok   e2e: a per-file cap dropped while the file stays exits 1
  ok   e2e: --repo is the repository asked
  ok   e2e: without --repo, GITHUB_REPOSITORY is
  ok   e2e: no --pr exits 2 and asks nothing
  ok   e2e: an unknown flag exits 2 and asks nothing
  ok   e2e: a trailing flag with no value exits 2 and asks nothing
  ok   e2e: an unresolvable base fails closed
  ok   e2e: --check-body: a raise whose body has no section exits 1, names the raise, asks nothing
  ok   e2e: --check-body: ... a routine edit with no section exits 0 (null control)
  ok   e2e: --check-body: ... a raise with a well-formed section exits 0
  ok   e2e: --check-body: a raise whose body quotes a dS the scorer did not measure exits 1 and says so
  ok   e2e: --check-body: ... the same body on a diff that raises nothing is shape-checked alone (null control)
  ok   e2e: --check-body: a malformed section is refused on a diff that raises nothing
  ok   e2e: --check-body: a diff that cannot be read exits 2
  ok   e2e: --check-body: --base without --head exits 2
budget_raise_gate self-test: 305 checks, 0 failed

=== last 60 lines of selftests/machinery-ratchet.log
  ok   the same candidate at exactly cap+band exits 0 (4 <= 3 + 1)
  ok   push mode at the base inside cap+band exits 0 (3 <= 2 + 1)
  ok   over() refuses only past cap+band
  ok   over() refuses the churn ratio past its cap+band
  ok   null control: a pure move across the boundary leaves M1 and M2 identical
  ok   ...and the move with one line added counts that merge production
  ok   a rename's lines are charged to its destination
  ok   a whitespace-only reformat of product code costs 0 product lines
  ok   splitting a machinery merge raises M1 by exactly 1 and leaves M2 flat
  ok   splitting a production merge leaves M2 flat
  ok   exemption: no entry refuses
  ok   exemption: exactly 20% refuses
  ok   exemption: exactly 20% as floats refuses
  ok   exemption: 21% with evidence passes
  ok   exemption: 21% right-first-time (a gain) passes
  ok   exemption: 21% with a missing evidence path refuses
  ok   exemption: an entry naming another pull request refuses
  ok   exemption: an unknown measure refuses
  ok   exemption: a bool `before` is not a number and refuses
  ok   exemption: an int `before` of the same value passes (null control)
  ok   exemption: an entry lacking `pr` is refused, not raised
  ok   exemption: an entry lacking `measure` is refused, not raised
  ok   exemption: an entry lacking `before` is refused, not raised
  ok   exemption: an entry lacking `after` is refused, not raised
  ok   exemption: an entry lacking `before_command` is refused, not raised
  ok   exemption: an entry lacking `after_command` is refused, not raised
  ok   exemption: an entry lacking `evidence` is refused, not raised
  ok   improvement() is exact: 100 -> 80 is 1/5
  ok   positive control: an entry its own merge added takes that merge out of the window
  ok   an entry appended later for an already-merged PR leaves M1 and M2 unchanged
  ok   one merge appending entries for two merged PRs leaves M1 and M2 unchanged
  ok   an entry added before its PR merged exempts nothing when that PR merges
  ok   load_budgets reads the fixture's caps
  ok   load_budgets refuses an unread key
  ok   load_budgets refuses a float cap
  ok   load_budgets refuses a missing band
  ok   load_budgets refuses a zero window
  ok   load_budgets refuses exemptions not a list
  ok   target: 1 merge past the anchor is still 2, so a machinery candidate at 2 passes
  ok   target: 2 merges past it falls to 0 and refuses the machinery candidate under its cap
  ok   target: a record candidate is not production and is refused too
  ok   target: a production candidate is never refused by it (a report line)
  ok   target: an exempted machinery candidate passes
  ok   target: push mode reports it and stays green under the cap
  ok   target: --measure prints it beside the metrics
  ok   target: no file, no target: the refused candidate passes (null control)
  ok   target: an unread key is refused, never read as no target
  ok   target: a zero every_merges is refused, never read as no target
  ok   target: a short anchor is refused, never read as no target
  ok   target: an anchor off the history is refused, never read as no target
  ok   target: a file that is not an object is refused
  ok   target: every_merges 1 and step 0 are the bounds it reads (null control)
  ok   target: the band is added to it, at the boundary (2 <= 0 + 2 passes, 2 > 0 + 1 refuses)
  ok   target: a schedule driven past zero holds at 0, never below it
  ok   target: a PR head carrying a merge of main is scheduled on the base (2 past, target 0)
  ok   target: a non-merge first-parent commit past the anchor is not counted
  ok   --check-event: a base and a PR number select PR mode
  ok   --check-event: a base with no PR number is push mode at the head
  ok   --check-event: nothing set is push mode at HEAD
machinery_ratchet self-test: 72 checks, 0 failed

=== last 60 lines of selftests/codeql-leg-scope.log
  ok   event push analyzes python on an inert diff
  ok   event schedule analyzes python on an inert diff
  ok   event merge_group analyzes python on an inert diff
  ok   event workflow_dispatch analyzes python on an inert diff
  ok   event (none) analyzes python on an inert diff
  ok   an empty file list analyzes
  ok   a blank-lines-only file list analyzes
  ok   an unknown leg analyzes
  ok   the reason names the file that forced analysis
  ok   main: an unreadable list exits non-zero, never a word
  ok   main: a usage error exits 2
  ok   main: changed with a bad range exits 2, never a list
  ok   a rename lists its source too: lib.py -> lib.md lists both
  ok   so the python leg analyzes the rename
  ok   the seam is real: porcelain git diff lists only lib.md (null control)
  ok   the list is closure.changed_between's, not a copy (#2406)
  ok   a proof whose entries all analyzed actions skips it
  ok   push to main analyzes actions on the same evidence (null control)
  ok   a push to a batch/ ref analyzes actions: the proof is the dispatch
  ok   a dispatch on main analyzes actions
  ok   a proof's .github/ change analyzes actions
  ok   a proof whose entries all analyzed javascript-typescript skips it
  ok   push to main analyzes javascript-typescript on the same evidence (null control)
  ok   a push to a batch/ ref analyzes javascript-typescript: the proof is the dispatch
  ok   a dispatch on main analyzes javascript-typescript
  ok   a proof's .github/ change analyzes javascript-typescript
  ok   a proof whose entries all analyzed python skips it
  ok   push to main analyzes python on the same evidence (null control)
  ok   a push to a batch/ ref analyzes python: the proof is the dispatch
  ok   a dispatch on main analyzes python
  ok   a proof's .github/ change analyzes python
  ok   a proof with one entry lacking python analyzes python
  ok   and still skips the leg both entries carry
  ok   a proof with an unreadable entry list analyzes
  ok   a proof with no entry analyzes
  ok   a proof with no changed file list analyzes
  ok   a proof's reason names the bare entry
  ok   proven_legs: only a completed, successful codeql job counts
  ok   proven_legs: no job, no leg
  ok   proof_entries: a merge_train chain reads its base and both heads in order
  ok   proof_entries: a link whose tree is not its parents' merge is refused
  ok   proof_entries: a link naming another head is refused
  ok   proof_entries: a tip that is no proof is refused
  ok   D-5: a python archive of extractable files is sound (null control)
  ok   D-5: a javascript-typescript archive of extractable files is sound (null control)
  ok   D-5: a actions archive of extractable files is sound (null control)
  ok   D-5 plant: .py joining python's INERT list fails the check
  ok   D-5 plant: .json is inert to python, so a json in the archive fails
  ok   D-5: an upper-case suffix is the same suffix
  ok   D-5: an empty archive is not a pass
  ok   D-5: an unknown leg is not a pass
  ok   D-5 main: a sound archive exits 0
  ok   D-5 main: an inert file in the archive exits 1
  ok   D-5 main: a missing archive exits 2, never 0
  ok   D-5 main: a corrupt archive exits 2
  ok   stand-in: the base commit's own analysis wins over a newer one
  ok   stand-in: no analysis at the base takes main's newest
  ok   stand-in: none for a leg main never analyzed (the leg analyzes)
  ok   stand-in: main's provenance and category are dropped, the results kept
codeql_scope self-test: 94 checks, 0 failed

=== last 60 lines of selftests/merge-fast-path.log
tee: /opt/hpo/runner-temp/mfp-self-test.txt: No such file or directory
  ok   file_class with nothing measured calls every budget file a budget (merge_train.py's batch routing)
  ok   ... and a measured one is no class of its own (null control)
/tmp/ci-wt/dev/audit/rounds/round6/D11/fix/codeowners_gap.py:931: SyntaxWarning: "\;" is an invalid escape sequence. Such sequences will not work in the future. Did you mean "\\;"? A raw string is also an option.
  ("find -exec", _run("find tools -name '*.sh' -exec {} \;")),
  ok   the grader specs are the restore pathspecs the workflows name
  ok   this tree's workflows pin the governance programs
merge_fastpath self-test: 4 checks, 0 failed

=== last 60 lines of selftests/p3-move-ledger-and.log
  ok   projection A of another roster blob is refused (a stale pin)
  ok   a B that keeps an unreached rank-2 group is refused (the floor cost shrunk)
  ok   lead time reads production groups only
  ok   the record holds the floor cost: A less B, and each rank-1 group's delay
  ok   lead time runs from the plan's start, the clock 0018 starts at the roster entry (dr2-a)
  ok   the same inputs under another VERSION give the same record (dr2-c)
  ok   a committed record equal to the re-run's bytes passes; one edited is refused
  ok   a term entry that is not an object is refused by shape, once, not read key by key
  ok   the grammar reaches a term's and an edge's keys
  ok   a card alone makes a group rank 1 (no examining pass owed)
  ok   a rank-1 `cards` id no register holds is refused by name
  ok   a rank-1 `escapes` id no register holds is refused by name
  ok   a rank-1 `classes` id no register holds is refused by name
  ok   an escape row ruled `in` makes a group rank 1
  ok   every rank-1 key derived_rank reads is a REGISTERED key, checked against its register
  ok   the escapes ledger yields its `in` rows' groups; a ledger with no header yields none
  ok   the baseline is the previous round's record, one blob everywhere: passes
  ok   a baseline path the plan chose is refused (#3703 review item 2)
  ok   a record of another round is refused
  ok   a record edited on the plan's branch, or at its tree, is refused; an absent one too
  ok   a ranked done group is refused by name (#3703 review item 4)
  ok   and the floor keeps a done group whatever its rank
  ok   an objective entry that is not an object is refused by shape and read no further
  ok   a rank-2 group waiting on a rank-2 group owes no edge
  ok   a rank-1 group waiting on a rank-1 group owes no edge
  ok   the floor drops a rank-2 group only another rank-2 group reaches
  ok   the rank edge reads the whole `after` closure, not the first hop
  ok   hours are seconds over 3600, to the hundredth
  ok   a percentile over no value is None, not an index error
  ok   the floor cost is rounded to the hundredth
  ok   a projection started at another instant than the pin is refused
  ok   a B missing a group the floor keeps is refused
  ok   a term read on both sides, moved as predicted, with its keyed effect HELD: HELD
  ok   a term NO-READ on one side settles UNDECIDED, never HELD
  ok   a term that improved with no HELD keyed effect is UNPREDICTED, not banked
  ok   perturbation: one record value flipped flips exactly one settlement line
  ok   a share settles on its counts' band; a tie inside it is no move
  ok   a relative band left unset by the owner is UNDECIDED
  ok   cause, re-report and escape keys are NOT-DUE at the plan's own close
  ok   at the next close they settle on keyed rows, and with none they are UNDECIDED
  ok   perturbation: the flipped line's status flips, HELD to MISSED (a move against `down`)
  ok   a move the other way than an `up` prediction is MISSED
  ok   `hold` settles MISSED on a worse move, HELD on a tie and on a credited better move
  ok   `undecided` on a read term settles UNDECIDED, whichever way it moved
  ok   a term no band reads settles UNDECIDED, named so
  ok   only a rank-2 group owes an examining pass: UNDECIDED with no rows
  ok   and with rows, HELD where a row names the group, MISSED where none does
  ok   escape and class keys settle at the next close on their own rows
  ok   the next close settles no term and no own-close effect
  ok   only a production group owes an `injected` line
  ok   a plan with no round is round 0, so a round-1 record is its next close
  ok   a share reads off its counts to four places; a zero denominator is no share
  ok   a count's band is twice the root of the two counts
  ok   a share's band is twice the pooled standard error
  ok   a value that is neither a count nor a share has no band
  ok   a ledger row too short to hold its ruling is skipped, not an index error
  ok   a plan with no round is round 0: its baseline is round -1's record
  ok   a count move equal to its band is a tie
  ok   a blob reads off the checkout, and an absent path reads None
plan_audit self-test: 112 checks, 0 failed

=== last 60 lines of selftests/orchestrator-tick.log
tee: /opt/hpo/runner-temp/ot-self-test.txt: No such file or directory
orchestrator_tick self-test: 424 checks, 0 failed

=== last 60 lines of selftests/review-strength-enumerator.log
ok: a verdict counts at its committer time, not its author time (20: in 10-05T09:46..09:48)
ok: merge walk: first-parent only; 17's side-branch merge is not its merge (17: 5 lines, S<150)
ok: merge subject: a tab inside it leaves the parents field whole (18 merged: 700, L>=600)
ok: merge subject: a two-parent commit naming a PR merge after a prefix is no merge (16 stays M<600)
ok: group regex: 0 and 9 at every position (16 R1-0909 fixer g0, 17 R1-9090 fixer g9)
ok: group regex: a digit inside the ranges at every position (20 R1-555 fixer g5)
ok: cloud: a nonce and a confirmation with no space after the colon are read (22, 23)
ok: class: the word up to its own colon, none when the first word has none (21: '' and harness)
ok: group regex: a group's inner dashes are part of it (18 R10-FLOW-YIELD-PROBE, not R10-FLOW)
ok: main prints the bus line once and each outside subject cut at 100
ok: a review ref archived as archive/review/<pr> is still read, once
ok: its archive/verdict/<pr> copy's cloud id still marks it cloud
ok: verdict_classes reads only the VERDICT_CLASSES literal, and only its quoted words opening with a letter
ok: class sets are sorted
ok: route crosses with another stratum (kind+route)
ok: a verdict commit under another archive family (archive/handoff/) is not read
ok: a bus-confirmed copy under another archive family (archive/other/) marks nothing cloud
ok: a wave script without VERDICT_CLASSES refuses
ok: the live vocabulary is read: harness and conflict are taught, defect is not
ok: class sets: taught real and untaught real are REAL_CATCH; taught bookkeeping shares no word with it
ok: route: a taught word is itself, an untaught one other, a merge (merge)
ok: REAL_EXTRA is the study record's nine words outside the list, word for word
ok: load reads every guardrail word real, a taught bookkeeping word and an untaught one not
ok: a planted miss of each class trips: 4/30 trips the all arm (P = 0.0495), 5/30 does not (0.1161)
ok: the seat-family arm at the carry's point: 2/20 is ok (P = 0.0526 > ALPHA), 1/20 trips (0.0123)
ok: the all arm prints its span, incidence and four-decimal P
ok: blocks under a bookkeeping or an unclassified word catch nothing: 30/30 of them trip at 0/30
ok: a null window at the baseline (8/30, 6/20) trips no arm
ok: fewer PRs than N is insufficient, never a trip
ok: each family arm reads only its own seats: cloud 6/20 ok, local 1/20 trips, the all arm the last 30
ok: a model arm reads only the verdicts that model gave: opus 1/20 trips, the cloud arm 6/20 does not
ok: a PR's own later catch counts, one at until does not; the latest N by first verdict, ties on PR number
ok: the latest N by FIRST verdict, not PR number and not a PR's later re-review (9002 before 9001)
ok: unclassified: a blocked word neither real nor taught, once and sorted; a merge's word, a taught one and one at until are not
ok: main --guardrail counts the extended list and closes its output with one line per arm and the unclassified words
ok: main --guardrail cuts at the latest window's until, and prints '-' with no unclassified word
ok: verdict_clauses reads only the VERDICT_CLAUSES literal: a decoy object, a non-const name and a comment's pair are not read
ok: verdict_clauses refuses no VERDICT_CLAUSES literal
ok: verdict_clauses refuses a taught class with no key
ok: verdict_clauses refuses a key no class teaches
ok: verdict_clauses refuses a class keyed twice
ok: verdict_clauses refuses a key that does not open with a lowercase letter
ok: verdict_clauses refuses a value that is neither a quoted clause nor null
ok: verdict_clauses' refusal names each taught class with no key, sorted
ok: verdict_clauses' refusal names each key no class teaches, sorted
ok: verdict_clauses' refusal names each class keyed twice and no other, sorted
ok: clause_rows: steps 1, 9 and 19 resolve on a line opening `N. `; a leading zero, step 0, `4)`, `5.f`, a role name opening with a bracket and one with no `.md` do not
ok: stratum: --by clause with no map reads a block's word as untaught, never a crash
ok: --by clause: the planted harness blocks count on the row of the clause the map names (2 PRs, 2 verdicts, 2 real)
ok: --by clause: a two-digit step resolves and counts its bookkeeping block
ok: --by clause: a class mapped to null, an untaught word, a block naming no class and a merge each keep their own row
ok: --by clause: a step the role file does not number, a role file that does not exist and a section name read UNRESOLVED
ok: --by clause: each UNRESOLVED clause is printed once, before the first section, in class order
ok: --by clause, the null control: a merges-only window prints 0 verdicts on every clause row, never a missing row
ok: --by clause crosses with another stratum (kind+clause)
ok: --by clause on a tree whose wave script has no VERDICT_CLAUSES refuses, never an unread zero
ok: a tree with no VERDICT_CLAUSES still reads every other stratum
ok: the live map: every taught class has one key, and every clause it names resolves in the role contract
ok: the live map: harness names fix-review.md step 2; other and conflict name no clause
review_strength self-test: 146 checks, 0 failed

=== last 60 lines of selftests/critical-path-and-flow.log
tee: /opt/hpo/runner-temp/ci-critpath-self-test.txt: No such file or directory
ok: run 39625218966 walls 48.6 min (the study's figure)
ok: its critical path is closure-scope > coverage > closures > composed-proof
ok: the path names each job's longest step
ok: a re-run reads nothing: the run, its jobs and its needs are cached
ok: W1 on 39625218966 ends inside the study's 27-30 min (27.2)
ok: run 39619839750 walls 47.8 min (47.8) and W1 about 41 (41.0)
ok: a charge off the critical path moves nothing (typing +60 s)
ok: a charge on the critical path moves the wall by exactly the charge
ok: dropping only the edge keeps composed-proof, which still needs coverage and closures
ok: dropping an edge the workflow does not have refuses
ok: deleting the last job ends the run at its need's end (closures, +2837 s)
ok: --last reads the run list paged and skips cancelled runs (2 of 100 qualify)
ok: over runs: the counterfactual's median and p90 print
ok: a full first page reads a second; with each run's jobs cached nothing else is read
ok: needs at a head git does not hold are read from the contents API, raw
ok: needs at a head git holds are read from git, not the API (0 reads)
ok: --event and --branch reach the run-list query, and only its rows return
ok: with neither flag the query carries no filter
ok: p90 is nearest rank
ok: a read past --max-reads refuses
ok: a run with more than 100 jobs is read over two pages
ok: a run still in progress refuses and caches nothing
ok: a matrix instance maps to its key and a named job to its name:
ok: a skipped job leaves the graph, and its edge with it
ok: a job cancelled before it started (no timestamps) leaves the graph
ok: a job the workflow file does not name is reported unmapped
ok: workflow_needs: a scalar, a block list and an inline list; an expression name dropped, a matrix name's prefix kept
ci_critpath self-test: 27 checks, 0 failed

=== last 60 lines of selftests/body-patch.log
ok   after the pre-write read and exactly 3 read-back attempts
ok   REFUSE: GitHub refuses the PATCH
ok   (the token is revoked on a refusal too)
ok   only the real red is passed: neither gate nor pr-contract / pr-contract is asked of the body
ok   REFUSE: a short sha
ok   REFUSE: a non-numeric pull request
ok   REFUSE: an empty body file
ok   REFUSE: no App identity files (fail closed)
ok   none of those made a call
ok   REFUSE: the live head cannot be read
ok   (and nothing minted)
ok   --title on a MERGED pull request: patched
ok   the live title is the new title, exactly
ok   and the body is untouched (the PATCH carries the title only)
ok   one PATCH
ok   no body contract on a merged pull request: pr-contract never re-runs on one
ok   the last line is the title OK line
ok   round trip: record_row accepts the row regenerated from the patched title, refuses the old one (null control)
ok   --title on an OPEN pull request: patched
ok   an open pull request's live body is judged by the contract with the NEW title
ok   and its body is untouched
ok   REFUSE: the contract refuses the new title on an open pull request
ok   never sent, never minted
ok   REFUSE: the title read back is not the title sent
ok   and no OK line
ok   REFUSE: --title at a head other than the expected one
ok   (and nothing minted)
ok   REFUSE: bad title 1 of 4 (empty, leading space, trailing space, two lines)
ok   REFUSE: bad title 2 of 4 (empty, leading space, trailing space, two lines)
ok   REFUSE: bad title 3 of 4 (empty, leading space, trailing space, two lines)
ok   REFUSE: bad title 4 of 4 (empty, leading space, trailing space, two lines)
ok   none of those made a call
ok   --dry-run --title exits 0
ok   and prints the title-only payload
ok   (null control: nothing minted, the title untouched)
ok   MUTANT head check deleted: the moved-head control now MINTS (the pre-write re-read still stops the write), so the control catches it
ok   MUTANT pre-write head check deleted: the control now WRITES
ok   MUTANT policy_lint arm deleted: the refused body is now SENT
ok   MUTANT carry_audit arm deleted: the refused body is now SENT
ok   MUTANT --roster-ref dropped: the carry check runs without the round roster (first assertion fails)
ok   MUTANT --roster-ref dropped: the real carry check reads main's roster and accepts the body the ref refuses (the real-roster control catches it)
ok   MUTANT body read-back deleted: a mangled body now reads OK
ok   MUTANT head re-read deleted: a head moved around the write now reads OK
ok   MUTANT retry-exhaustion guard deleted: a body never read back now reads OK
ok   MUTANT read-back equality relaxed to strip(): a whitespace-only difference now reads OK
ok   MUTANT --diff-filter=a dropped: the existing list now holds the added file (the ok-run assertion catches it)
ok   MUTANT two-dot diff: the paths now hold the base's own d.txt (the ok-run assertion catches it)
ok   MUTANT red filter deleted: the body is now asked to answer gate and its own contract (the own-names control catches it)
ok   MUTANT title read-back deleted: a title someone else changed now reads OK
ok   MUTANT title shape check deleted: a multi-line title is now SENT
ok   MUTANT open-PR title contract deleted: a title the contract refuses is now SENT
ok   MUTANT BRIEF_LINT_TREE_REV dropped: policy_lint no longer runs at the head (the ok-run assertion catches it)
ok   a Dependabot pull request is patched
ok   policy_lint gets the PR's commit list as --commits-file (Dependabot arm)
ok   REFUSE: a commit list that cannot be read is no list (never an empty file)
ok   and nothing is sent
ok   null control: a non-Dependabot pull request is given no --commits-file
ok   MUTANT --commits-file dropped: the Dependabot arm no longer passes the list (the dep arm catches it)
ok   MUTANT commit-list read check deleted: an unreadable list now patches
body_patch self-test: 109 checks, 0 failed

=== last 60 lines of selftests/regret-oracle.log
/root/ci-logs/selftests/regret-oracle.sh: line 3: ${{ steps.regret-oracle-python.outputs.python-path }}: command not found

=== last 60 lines of selftests/cloud-dispatcher.log
  ok   --design-requested is refused for a fixer, and for an L group that takes a design anyway
  ok   a part past the split, a part of a group of five or fewer, and a part for another role refuse
  ok   a seat that is not the fixer's dispatches a group of 21 pending carries unrefused (null: the fixer refuses)
  ok   a --part dispatch whose cut-over roster the clone cannot read refuses naming the cut-over, not crashing
  ok   five pending carries (a moved sixth not counted) dispatch unrefused, the brief byte-identical (null control)
  ok   the split folds a remainder of one or two into the last part, and only that
  ok   the CLI forwards --part to the group path, and refuses it without --group
  ok   a reviewer's brief carries neither generated line
  ok   a fixer on a model the roster does not rule for the group refuses, in one line naming both
  ok   a fixer on the ruled family passes, by full id or alias (null control)
  ok   the legacy <role>Model field rules where the model table is absent
  ok   a fixer dispatched with no model runs on the roster's fixer model and prints the model and the field it read
  ok   a string model is the fixer's (R10-REPLAY-OPEN-LOG's "sonnet"), read as review_strength reads it; not the reviewer's
  ok   the legacy <role>Model field is read where the table is absent, and the field named
  ok   a roster ruling opus for the reviewer still resolves opus for a first-round review (null control)
  ok   a carry-only review and a record-PR review resolve sonnet whatever the roster rules
  ok   a role with no ruled model and no --model refuses rather than guessing
  ok   a role the roster rules no model for is not checked (a probe on R10-M runs on any model)
  ok   a group's two carries render numbered by roster index and verbatim, after its brief and `After:`
  ok   a host path inside a carry refuses as one in the brief does, and pushes nothing
  ok   a re-dispatch of the same brief moves no ref
  ok   a changed brief fast-forwards the ref
  ok   a seat fired with the first stub still reads the first brief at its pinned commit after the re-dispatch
  ok   the dispatch ref is on origin only once the render passed (null control for the refusals)
  ok   a host path in a roster brief refuses and pushes nothing
  ok   a group the roster does not name refuses
  ok   an unknown environment refuses
  ok   a reviewer needs its pr, as on the flag path, and records nothing
  ok   a reviewer needs its PR head, and is refused for that reason
  ok   a reviewer dispatch with no nonce mints one through bus.sh dispatch and renders
  ok   the worker registry records the reviewer: pr, head, seat, nonce, time and the model
  ok   a dispatch through dispatch_group closes reviewer-fire at its pr and head in the ledger
  ok   a reviewer is dispatched at the PR head passed, not at a ref's tip
  ok   the reviewer's brief carries the packet render at the dispatched head for the seat's own machine
  ok   a later round's reviewer renders its packet with --reviewed-head and is told its scope is the delta (fix-review.md 12); null: a first round's render names no reviewed head
  ok   the later-round reviewer prompt carries the exception's three qualifiers and no wider trigger
  ok   --reviewed-head is a reviewer's: a fixer given one is refused
  ok   a nonce no dispatch minted is refused by the bus, and records nothing
  ok   a packet the renderer refuses holds the reviewer dispatch, and records nothing
  ok   a packet the seat cannot render dispatches anyway, records, and says why (the #2870 regression)
  ok   a dispatch ref that was not published reopens reviewer-fire: the seat was never fired
  ok   _publish itself refuses a ref that would publish the host, and pushes nothing
  ok   publish_tree_updates refuses host-path leak in ref, and pushes nothing
  ok   publish_tree_updates refuses host-path leak in content, and pushes nothing
  ok   publish_tree_updates refuses host-path leak in message, and pushes nothing
  ok   publish_tree_updates accepts clean ref/content/message (null control for refusal)
  ok   publish_tree_updates atomically merges subsequent updates (null control)
  ok   a handoff-wip push is invisible to cloud_relay.sh's handoff arm and bus.sh orphans; handoff/ is not (null)
  ok   ref_privacy guards a handoff-wip push like any: the pinned identity passes, a .local one refuses (null)
  ok   a reviewer's flag-path --publish publishes to dispatch/reviewer-rev-<PR> and points there
  ok   the verdict ref and its read-back both carry the nonce's first eight characters, not the whole nonce
  ok   by default the brief is the round's roster branch's and the head is main's tip, not that branch's
  ok   an explicit roster ref is read, not the round's roster branch
  ok   the --group CLI passes --head and --roster-ref through
  ok   a relay dispatch at a second pull request mints its nonce
  ok   the --group CLI passes --role, --group, --model, --pr and --nonce through
  ok   a nonce the relay minted is re-recorded by the seat fired with it, with its model, minting none
  ok   a re-dispatch from a second clone fast-forwards the existing ref
  ok   every GitHub read the group path's bus dispatches made went to the stand-in, none to gh
cloud_dispatch self-test: 260 checks, 0 failed

=== last 60 lines of selftests/cloud-relay.log
  ok   ... which is on the level
  ok   a kept REFUSAL with no refusal line (head-stale) folds nothing and prints its line
  ok   ... and ran no fold
  ok   a fold that fails (rc 1) re-runs no body_push.sh and stays owed
  ok   ... with no body_push
  ok   a fold with a concurrent fetch of main before its worktree add still pushes from handoff/cf-e's tip (carry 14)
  ok   ... and never from main's tip
  ok   a fold worktree that lands off the handoff tip is OWED with both heads (carry 14)
  ok   ... runs no body_push.sh
  ok   ... and is on the level
  ok   an unchanged nothing-folded ref is not fetched again (carry 22)
  ok   ... and its OWED level line still stands
  ok   ... as does a failed fold's, inside its retry bound
  ok   ... and a mislanded worktree's
  ok   ... and no judged topic is folded again
  ok   null control: a moved wip ref is judged again
  ok   ... as is a moved body ref
  ok   a body push that fails after the fold is OWED
  ok   ... and not retried before its memo entry is an hour old
  ok   ... while its OWED line stands
  ok   ... and retried once it is
  ok   the production body_push.sh line runs the script on the kept body (carry 14)
  ok   ... inside the worktree at handoff/cf-i's tip, not the relay's own checkout
  ok   ... and never at main's tip
  ok   a CARRY-LANDED topic with no handoff/<topic> is OWED
  ok   ... on the level
  ok   ... with no cloud-folded entry
  ok   ... no FOLDED announcement
  ok   ... and no body_push.sh run
  ok   null control (carry 17): a stop with no record runs body_push.sh as today
  ok   the train-residue shape: the refused body is kept again as a new commit with the same BODY.md blob
  ok   ... and is not pushed again (same stop, blob and handoff tip)
  ok   ... the tick line says OWED, unchanged since the first failure
  ok   ... and its OWED level line still stands
  ok   a changed BODY.md blob runs body_push.sh again
  ok   null control: the edited body kept again as a new commit is skipped
  ok   a moved handoff/<topic> tip with the same blob runs body_push.sh again
  ok   a record an hour old no longer stands over a new kept commit
  ok   a failed carry_fold.py (fold-failed) stands over a re-kept body with the same blob and handoff tip
  ok   ... its tick line says OWED, unchanged
  ok   ... and the standing record keeps its first epoch, so the retry bound runs from the first failure
  ok   a memo record from before the blob and tip fields is judged again, not read with shifted fields
  ok   a stop with a later handoff-body/<topic> leaves the carry-fold level (P642)
  ok   ... and prints no OWED line
  ok   a stop whose fix/<topic>-pr merged into origin/main leaves the level
  ok   ... and folds nothing, though its stop is CARRY-LANDED alone with a kept body
  ok   null control: a handoff-body older than the stop keeps its OWED line
  ok   null control: a stop with no handoff-body and no merge keeps its OWED line
  ok   a PREDICTOR refusal naming an owed red: the carry-fold level line names the owed red text for the seat's next message
  ok   ... which carries the check's name, conclusion and error lines, read at PR #77's head
  ok   null control: a PREDICTOR refusal naming no owed red adds no text and reads no check
  ok   a kept REFUSAL naming CARRY-LANDED alone folds under an indented BLOCKED.md quote (#3481's shape, carry 7)
  ok   ... and under a BLOCKED.md of prose naming no refusal line (the r10-standing-contracts-p2 shape)
  ok   null control: a kept body with no REFUSAL folds nothing, though its BLOCKED.md names CARRY-LANDED at column 0
  ok   ... and is one predates line on the level, folded by hand
  ok   an indented refusal line with no kept body is read for the level line (carry 7)
  ok   ... and folds nothing
  ok   a wip tip with no BLOCKED.md (a step push) folds nothing beside a kept REFUSAL
  ok   ... and is not on the level
cloud_relay self-test: 586 checks, 0 failed

=== last 60 lines of selftests/obligations-ledger.log
  ok   null control: a stale-head merge verdict the predicate refuses, DIRTY, a one-pass UNKNOWN, BEHIND and a draft print no merge level
  ok   the #3479 shape (dispatched 95 min, probe ref at the nonce) prints REVIEW RETURNED unflagged, no REVIEW STALLED
  ok   null control: no probe ref keeps REVIEW STALLED, flagged
  ok   null control: a probe ref at another nonce keeps REVIEW STALLED
  ok   an unreadable probe ref is UNREADABLE, never a stall or a return
  ok   repair discharges APPROVAL-OWED: the approval (state CLEAN) removes the line
  ok   repair discharges BLOCKED-UNFIXED: a handoff tip after the verdict removes the line
  ok   repair discharges DISPATCH: a PR opened for the topic removes the line
  ok   repair discharges MERGE-READY: the PR gone (merged) removes the line
  ok   repair discharges MERGE-READY: a carried verdict's line goes with the PR too
  ok   repair discharges OWNER FLAG: a PR opened for the topic removes the line
  ok   repair discharges RECORD-OWED: the record PR gone (merged or closed) removes the line
  ok   repair discharges REVIEW OWED: a verdict at the head removes the line
  ok   repair discharges REVIEW STALLED: a verdict at the head removes the line
  ok   repair discharges REVIEW STALLED: the returned review's probe ref at the nonce turns it into REVIEW RETURNED
  ok   repair discharges UNLEVELLED: the state settling CLEAN removes the line
  ok   a clean merge of a side branch prints REVIEW OWED
  ok   an approved record PR open 31 or exactly 30 minutes opens an entry; 29, unapproved, off-branch and draft do not
  ok   a merged or closed record PR is absent from the open list, so it closes the entry
  ok   covered: a hunk main carries beside a later change (the ecaf178c shape)
  ok   null control: a hunk adding a line main lacks is not covered
  ok   landed: a patch main holds whose removed line main keeps elsewhere is reverse-apply, not content
  ok   null control: a patch main does not hold lands nowhere
  ok   null control: a patch that applies both ways (an unpatched copy remains) is not landed
  ok   landed: a tip inside main reads ancestor, not merges-only
  ok   landed: the re-applied hunk is content (reverse-apply cannot: forward applies too)
  ok   covered: an added file whose bytes main holds at another path is carried (a moved file)
  ok   null control: the same add with other bytes is not
  ok   null control: a tip deleting a file main still holds is not covered, beside a carried add
  ok   covered: a deletion main already made is carried
  ok   covered: the same bytes at the path are carried, a removed line kept elsewhere notwithstanding
  ok   landed: a merge tip whose parents main and a fix head carry is merges-only
  ok   null control: without that fix head the same tip is not ancestry-carried
  ok   null control: a merge carrying its own resolution is not merges-only
  ok   carry 20: an empty net diff lands as empty; one real line, an unreadable merge-base or diff does not; the reasons driven here are ANCESTRY_WHY + CONTENT_WHY
  ok   the level owes the uncovered topic once, at its code ref, and the body-only ref
  ok   the code ref's line names its body ref, which is no line of its own (one obligation per topic)
  ok   and names each close: state ref, open PR, disposed, carried (ancestry and content), body
  ok   a topic whose PR merged after its tip's commit is closed by the merge (RCA 5.1)
  ok   a merge in the tip's own commit second closes it (at or before, not strictly before)
  ok   the topics reader keeps a topic's latest merge, whatever the listing order
  ok   null control: a tip committed after its topic's merge stays owed
  ok   every owed line, an orphan body ref's included, carries its tip's commit time
  ok   the code ref's topic carries the opener attempt at that tip
  ok   escalate: a code line naming its body is an opener; a body-only line has no code ref
  ok   board: obligations exist is rc 1 with its summary line (a finding, not a failure)
  ok   board: nothing owed is rc 0 with its summary line
  ok   board: an unreadable store is rc 2 and UNREADABLE, never a summary
  ok   level CLI: owed lines on stdout, rc 1, the counts on stderr
  ok   level CLI: a failed fetch is rc 2 and prints no level (unknown is not 'nothing owed')
  ok   open_pr.sh carries both attempt lines
  ok   a TERMed opener records started then unopened on its handoff ref
  ok   null control: an opener that ends records opened,PR=<n>
  ok   probe-refused rows: a stale verdict first, then the critical-path PR ahead within its class, an unclassed reason last, every other row ahead and in place
  ok   null control: one refusal keeps the order and asks no rank
  ok   null control: with every rank equal, a class keeps the level's order (a stable sort)
  ok   every class cloud_relay.sh writes is a REFUSED_CLASSES word, and every word is written
  ok   the census reads both sinks of the relay (ledger_open events, level_line levels)
  ok   every kind cloud_relay.sh writes is a ledger kind (census of level_line and ledger_open)
ledger self-test: 133 checks, 0 failed

=== last 60 lines of selftests/post-merge-record-line.log
tee: /opt/hpo/runner-temp/record-beat-self-test.txt: No such file or directory
record_beat self-test: 30 checks, 0 failed

=== last 60 lines of selftests/post-merge-bookkeeping.log
tee: /opt/hpo/runner-temp/postmerge-self-test.txt: No such file or directory
  ok   mutant null passes whole
  ok   mutant queue_unvalidated killed by: a queued op the editor refuses at the roster tip is owed with its reason, never queued
  ok   mutant no_idempotence_key killed by: (ii) a second postmerge run for that merge queues nothing, the first line marked or not
  ok   mutant marks_by_index killed by: (i) #3470's body yields exactly the two marks batch 236 queued by hand, keyed on text
  ok   mutant two_hits_taken killed by: a key hitting two carries, none, or no key is OWED and queues nothing; a marked carry is skipped
  ok   mutant empty_queue_owed killed by: a clean sync with no roster group owes nothing, queues nothing and opens no ledger event
  ok   mutant stage_not_queued killed by: (i) a refused or raced stage queues exactly one terminated line for the merge, owing nothing
  ok   mutant defer_syncs_per_record killed by: 1 one sync: three records, exactly one roster_sync for the pass, none per record
  ok   mutant defer_fallback_queued killed by: 1 lease: no lease in its wait -> no sync, no set-stage queued, every record pending
  ok   mutant sync_per_record killed by: 1 one sync: three records, exactly one roster_sync for the pass, none per record
  ok   mutant no_relist killed by: 1 re-list: a record spooled between the listing and the unlock is drained in the same run
  ok   mutant no_detector killed by: 1 detector: a Carry: <GROUP> item its destination lacks after the sync is OWED carry, ledger opened
  ok   mutant no_version_check killed by: 1 version: a v2 record is left in place and reported; the v1 beside it drains
  ok   mutant backlog_inverted killed by: 1 board null control: a fresh spool prints no BACKLOG line
  ok   mutant q_ignored killed by: Q is the value given, else $HPO_STATE_DIR (null control: unset reads the env, never a train dir)
postmerge self-test: 70 checks, 0 failed

=== last 60 lines of selftests/roster-queue-runner.log
tee: /opt/hpo/runner-temp/roster-queue-self-test.txt: No such file or directory
SUPERSEDED roster gen=1 held=2
roster: --lint-clone /tmp/tmpsavz5tgx/no-such-clone is not a directory; no op attempted, provision it
roster: `all` needs --mark (a cursor-less run must mark what it applied)
no group NOPE in the roster at d43f1c5829258d00bda7cbe108c6baaee996520b
cannot list dev/programme/rosters/ at nosuchref in /tmp/tmpyftaaend/repo: fatal: Not a valid object name nosuchref
+ H
~ G carry +second carry
~ G resume.stage: null -> done
~ G resume.pr: null -> 7
no difference
EVENT ROSTER-REFUSED c2 set-stage G lint -- lint gate: TOTAL: 1
EVENT ROSTER-REFUSED 1 #hold only-a-path hold only-a-path -- malformed hold line
roster_queue self-test: 114 checks, 0 failed

=== last 60 lines of selftests/topic-grammar.log
tee: /opt/hpo/runner-temp/topic-grammar-self-test.txt: No such file or directory
  ok   pr_topic strips fix/ and one -pr
  ok   handoff_topics: fix/<t>-pr reads <t>-pr then <t>, fix/<t> reads <t>, any other shape none
  ok   handoff-topics CLI: one topic per line over every head, in order, rc 0; no head prints nothing, rc 0
  ok   the base drops one trailing -p<N> only
  ok   a part ref belongs to its base's family
  ok   a part topic reaches the base and its siblings
  ok   a bare -<N> is not a family member
  ok   a sibling topic is not matched by prefix
  ok   only the asked kinds are listed
  ok   a malformed line is skipped
  ok   group_of: exact, part, bare number behind a body check, triage, none
  ok   owner_topic: the longest topic wins, shared topics share, none is empty
  ok   ref_topic: a mixed-case id composes one lower-case spelling; a lower-case id composes itself (null control)
  ok   branch_topic: one handoff/ or fix/ off, so a fix/ resume branch yields no slash
  ok   part_topic: a part suffix is set, never appended twice
  ok   case_twins: the name in another case, and an ancestor in another case, collide; the same or a distinct name does not
  ok   resolve: a held spelling is read in either case, an unheld name is itself, two spellings refuse
  ok   census: each colliding set once, at its shortest prefix; a held set with none lists nothing
  ok   case-twins CLI: rc 1 and each twin on a collision, rc 0 and nothing when the name is free
  ok   TOPIC: letters, digits, . _ - and no slash or leading dash
  ok   MERGE_SUBJECT: number and head (slashes kept) of a GitHub merge subject; a squash subject, an owner-less head and a space in the owner do not match
  ok   ref-topic CLI prints the lower-case topic, rc 0
  ok   census CLI: one line per colliding set and the count, rc 0; a free set counts 0
  ok   a held upper-case ref refuses its lower-case twin, read from a real origin in a case-sensitive directory
topic_grammar self-test: ok

=== last 60 lines of selftests/mutant-driver.log
  ok   forkcap: a command that forks past the cap on the unedited tree is FORKCAP NULL, rc 3, no mutant run
  ok   forkcap: a diff-mode mutant that forks past the cap is FORKCAP file:line OPERATOR, rc 1, never SURVIVED or KILLED
  ok   forkcap: under --report-only the same diff-mode FORKCAP lines print and rc is 0
  ok   subreaper: a Linux host has one, so no case below is skipped there
  ok   forkcap: a chain that leaves its pgrp at every link is FORKCAP, not waited out
  ok   forkcap: no pgrp-leaving descendant outlives the run
  ok   forkcap: a chain that leaves its session at every link is FORKCAP, not waited out
  ok   forkcap: no session-leaving descendant outlives the run
  ok   forkcap: a chain that leaves its cleanenv at every link is FORKCAP, not waited out
  ok   forkcap: no cleanenv-leaving descendant outlives the run
  ok   forkcap: a daemon that left the session and outlived its command is killed at the command's exit
  ok   forkcap: a daemon that left the session, cleared its environment and outlived its command is killed at the command's exit
  ok   STMT_DEL: one mutant per simple statement, a three-line continuation exactly once at its first line, none for an import, a docstring, a print or a compound header
  ok   STMT_DEL: the unpinned assignments SURVIVE and the pinned one is KILLED
  ok   STMT_DEL: a comment- and docstring-only diff lists none (null control)
  ok   STMT_DEL: a statement sharing its line (`a = 1; b = 2`, `if x: y = 1`) is skipped; a statement with a trailing comment is not (the return is RETURN_DEL's)
  ok   operators: no mutant for a comment, an import or a def, and no CALL_DEL for a log call
  ok   LINE_REVERT: the 1:1-modified line is drawn as its base text, and it is listed first
  ok   LINE_REVERT: a revert naming a module attribute the head removed is HAND-OWED, never run, whichever import form binds the module (`from pkg import mod`, `from . import mod as m2`, `import pkg.mod as m3`)
  ok   LINE_REVERT: a revert naming a function, an assignment and an import the head module still defines is drawn, not HAND-OWED
  ok   order: every LINE_REVERT, across files, precedes every other operator's mutant
  ok   diff: each mutant is listed once (a hunk at a file boundary is read once)
  ok   LINE_REVERT: `from .. import mod as m4` in pkg/sub resolves two levels up to pkg/mod.py
  ok   unparsable input: _module_names is None and gone_names names nothing
  ok   LINE_REVERT: the operator set names it, and every drawn operator is in the set
  ok   LINE_REVERT: exactly one per 1:1-modified line, none for pure additions (the twice() lines)
  ok   LINE_REVERT: a comment-only change (LIMIT's note) and a revert that does not compile (hh.py's else) draw none
  ok   order: --max-mutants 1 keeps the fix's revert, not the earlier added line's mutant (cap after the order)
  ok   LINE_REVERT: a test pinning the fix kills its revert
  ok   LINE_REVERT: a test that does not tell 10 from 9 leaves the revert SURVIVED (mutation proof of the operator)
  ok   LINE_REVERT: a run that kills every other pkg/ mutant still exits 1 on the three HAND-OWED lines alone
  ok   probe: the fix reverted, killed by the test the diff added, is a PROOF, rc 0 (null control)
  ok   probe: the fix perturbed (9 to 8), killed by the changed test, is a PROOF with no advisory (null control)
  ok   probe: rule C is advisory: a mutant on an unchanged line is a PROOF and an ADVISORY, rc 0
  ok   probe: the killing check is the files the command names, so naming the changed test too is a PROOF
  ok   probe: rule A: a kill by a test the diff neither added nor changed is VACUOUS, rc 1
  ok   probe: rule B: a changed test that fails on an inert edit kills any change, VACUOUS, rc 1
  ok   probe: a mutant the changed test does not kill is SURVIVED, no proof, rc 1
  ok   probe: a mutant the diff does not draw is refused, rc 2, nothing run
  ok   probe: a HAND-OWED mutant is refused, rc 2, nothing run
  ok   probe: no mutant is refused, rc 2, nothing run
  ok   probe: a diff end spelled other than HEAD, even HEAD's own sha is refused, rc 2, nothing run
  ok   probe: an unresolvable base is refused, rc 2, nothing run
  ok   probe: no --cmd is refused, rc 2
  ok   probe: --in-place guards the named mutant's file, proves the same kill and leaves the tree clean
  ok   probe: no archive copy is left behind
  ok   probe: rule B: with the fix reverted the changed test is red on the head, so every kill is VACUOUS and nothing more runs (null control)
  ok   bound: with nothing recorded the per-mutant timeout is the 60 s floor over this host's baseline
  ok   bound: a script tests/closures.json records 40 s for gets 3 x 40 = 120 s per mutant
  ok   bound: the unedited run's own bound is 600 s, or 3 x the recorded seconds where that is longer
  ok   bound: features_block.py reads tests/features.py's recorded seconds
  ok   bound: an explicit --timeout is used as given
  ok   pin-only: the bot's pin commit over the ledger alone leaves the reviewed diff where it was, rc 0
  ok   LINE_REVERT: a diff with no production line yields no revert mutant (null control)
  ok   pin-only: a pin-subject commit touching production MOVES the diff, rc 1
  ok   pin-only: the same ledger commit by anyone but the bot MOVES the diff, rc 1
  ok   pin-only: an unreadable range is MOVED (git log failed), never PIN-ONLY
  ok   skip: each case this host cannot run is counted, once: four without a child subreaper, one without /proc
mutant_run self-test: 0 skipped (each printed above as a `skip` line with its reason)
mutant_run self-test: 125 checks, 0 failed

=== last 60 lines of selftests/handover-prompt.log
tee: /opt/hpo/runner-temp/handover-prompt-self-test.txt: No such file or directory
handover_prompt self-test: 20 checks, 0 failed

=== last 60 lines of selftests/pr-merger.log
tee: /opt/hpo/runner-temp/merge-pr-self-test.txt: No such file or directory
  ok   app mode on a ready pull request passes the gates (null control)
  ok   owner mode with no --mandate refuses, never a default
  ok   owner mode with a non-id --mandate refuses
  ok   owner mode under a mandate in force now passes
  ok   owner mode under a code-owned mandate in force now passes
  ok   owner mode under a budget-raise mandate refuses: the gate's MANDATE_COVERS_CODE_OWNED excludes it
  ok   owner mode under an expired mandate refuses with the gate's why
  ok   owner mode under a mandate that does not exist refuses
  ok   owner mode on a cross-repository head refuses, naming the fork (decision 0017)
  ok   ... having read the pull request and neither the mandate nor a post
  ok   owner mode refuses a pulls object of another pull request: the real outside.py's pull_facts reads it
  ok   owner mode on a pull request that cannot be read refuses: an unread head is never ours
  ok   owner mode with no outside.py to ask refuses, fail closed
  ok   app mode on a cross-repository head the outside contract refuses refuses with outside.py's reason (decision 0017)
  ok   ... having asked the contract at origin/main
  ok   app mode on a cross-repository head the contract admits at ANOTHER head refuses, naming both
  ok   app mode on a cross-repository head the contract admits at this head passes the gates
  ok   null control: app mode on a head of ours passes and never asks the contract
  ok   ... having read the pull request and asked no contract
  ok   app mode on a pull request that cannot be read refuses: an unread head is never ours
  ok   app mode with a checkout whose outside.py is not origin/main's refuses before executing it, on a head of ours
  ok   ... having read no pull request
  ok   owner mode with a checkout whose outside.py is not origin/main's refuses before executing it, on a head of ours
  ok   ... having read no pull request
  ok   app mode on a fork head refuses when a file the contract reads is not origin/main's, though the contract would admit
  ok   ... having asked no contract
  ok   null control: a head of ours is read whatever the contract's other files say (only outside.py is compared before the read)
  ok   the real outside.py takes every call head_is_ours and outside_contract make, as they make it
  ok   a draft refuses without --ready, naming the flag
  ok   a draft with --ready passes the gates
  ok   ... and owes the ready mark
  ok   a ready pull request with --ready owes no ready mark
  ok   a stale check-run over a completed run is re-run once and logged with its run id
  ok   a check-run whose run is still in progress is not re-run (null control)
  ok   the owner body declares an agent and cites exactly the mandate given
  ok   no mandate date is written into this script
  ok   null control: the merge records the reviewed head
  ok   app mode end to end: a fork head the contract refuses posts nothing and merges nothing
  ok   null control: a fork head the contract admits at the head merges
  ok   a refused merge fails the script (the line's own exit)
  ok   null control: a verdict for the head posts as today
  ok   a verdict the bus already posted for the head is not posted again, and the merge goes on
  ok   null control: a posted verdict that is not verdict/42's tip posts as today
  ok   a verdict for another head refuses CARRIED HEAD, naming the train, and posts nothing
  ok   the merge runs postmerge.py once, for the merged pull request
  ok   an owed post-merge step prints OWED after the merge line and fails the script
  ok   a head the merge stage reads pending, then ready, is waited out and merges
  ok   null control: a not-ready answer refuses NOT READY with its cause and does not merge
  ok   a stage still pending after the last poll exits 3 WAIT-EXHAUSTED, never NOT READY, and does not merge
  ok   the merge stage is asked once, at the head, with --stage merge, and a ready answer merges
  ok   UNSTABLE with every red non-required (the stage ready, the red named with its class) merges
  ok   null control: UNSTABLE with a required introduced red exits 1 and does not merge
  ok   an unreadable stage (REFUSE rc 2) and an owed approval (rc 4) refuse NOT READY, never merge
  ok   null control: a ready stage beside GitHub's BLOCKED still exits 1 not clean
merge_pr self-test: 54 checks, 0 failed

=== last 60 lines of selftests/moved-path-reader.log
tee: /opt/hpo/runner-temp/moved-paths-self-test.txt: No such file or directory
  ok   a retired file no longer tracked is moved
  ok   its emptied parent directory is moved
  ok   a retired entry still tracked is a planned move, not a moved path
  ok   a retired directory with tracked files under it is a planned move
  ok   a lifted prefix is moved
  ok   a moved tree under a ref namespace is moved
  ok   its parent, a ref namespace, is not a moved directory
  ok   a directory reference is found and marked STALE?
  ok   an old-first fallback naming the new path is marked FALLBACK
  ok   a directory argument walks its tracked files, recursively, and skips untracked ones
  ok   a walked directory's files are scanned
  ok   a binary file in a walked directory is skipped, not a crash
moved_paths self-test: 12 checks, 0 failed

=== last 60 lines of selftests/plan-page.log
tee: /opt/hpo/runner-temp/plan-page-self-test.txt: No such file or directory
plan_page: phases /tmp/tmpgknyud67/repo/dev/programme/round9/phases.json: as_of: not ISO-8601 UTC (None)
plan_page: phases /tmp/tmpgknyud67/repo/dev/programme/round9/phases.json: phases[0] x: unknown phase (one of round-start, finders, verify-judge, plan, fix-waves, stamps, instrument-triage, closure)
wrote /tmp/tmpgknyud67/page.html: 8 groups, closure 2026-01-06T22:04:00Z
wrote /tmp/tmpgknyud67/page.html: 8 groups, closure 2026-01-06T22:04:00Z
wrote /tmp/tmpgknyud67/page.html: 8 groups, closure 2026-01-06T22:04:00Z
wrote /tmp/tmpgknyud67/page.html: 8 groups, closure 2026-01-06T22:04:00Z
wrote /tmp/tmpgknyud67/page.html: 8 groups, closure 2026-01-06T22:04:00Z
plan_page self-test: 165 checks, 0 failed

=== last 60 lines of selftests/open-driver.log
tee: /opt/hpo/runner-temp/open-driver-self-test.txt: No such file or directory
open_driver self-test: 116 checks, 0 failed

=== last 60 lines of selftests/ref-pruner.log
  PASS  null: a dispatch/* tip of 25 h is deleted
  PASS  a tip whose age is unreadable is kept, never read as 0-or-old
  PASS  no ages given disables the guard (the offline arm)
  PASS  the open-PR keep dominates the session keep
  PASS  topic 't' matches handoff/t
  PASS  topic 't' matches handoff-body/t
  PASS  topic 't' matches handoff/t-r2
  PASS  topic 't' matches handoff-body/t-r12
  PASS  topic 't' matches dispatch/fixer-t
  PASS  topic 't' matches dispatch/t
  PASS  topic 't' skips handoff/xt
  PASS  topic 't' skips handoff/t-other
  PASS  topic 't' skips fix/t
  PASS  topic 't' skips dispatch/fixer-xt
  PASS  the gh stub has no group/other permission bits
  PASS  null: the same check reads a 0o755 mode as wide (and 0o700 as private)
  PASS  topic on main: plans its handoff, body and dispatch refs, tags first
  PASS  a dry run writes nothing (remote refs unchanged, no push issued)
  PASS  the topic's refs are gone after the push arm
  PASS  every archive tag exists at the ref's own sha
  PASS  chunk of 2: 2 tag pushes then 2 delete pushes, tags before deletes
  PASS  0 gh calls in the push arm (the gh stub fails on any call)
  PASS  a handoff-body ref's own unique content is not a cherry refusal
  PASS  a topic with a '+' cherry line is refused and nothing is touched
  PASS  null: the refusal reads the cherry, not the name (t-ok passed above)
  PASS  a topic with an open PR is refused
  PASS  a topic with no ref is refused
  PASS  a ref to delete lacking its archive tag refuses; nothing deleted
  PASS  null: the same delete listed untagged by the plan proceeds
  PASS  the first refused tag push aborts: no later chunk, no delete
  PASS  a tag held at another sha: the tip is archived under its per-sha name, then deleted
  PASS  ...and the old tag is left at the old sha; the other tag keeps its plain name
  PASS  main is never deletable by the push arm
  PASS  a ref moved after the plan read is not deleted: delete-FAILED, its new tip stays
  PASS  the moved ref's chunk is refused whole (atomic): its unmoved partner stays too
  PASS  a re-plan after a lease refusal archives the moved tip under a per-sha tag and deletes
  PASS  null: the unmoved ref, planned alone at its live tip, archives and deletes
  PASS  gh-api arm: a ref read at another sha than planned is not deleted
  PASS  gh-api arm: a refused tag aborts before any read or delete
  PASS  null control: the gh-api arm makes 2N writes (and N reads) for N unmoved refs
  PASS  receipts: a dry run lists the dead old and the legacy old receipt and writes nothing
  PASS  receipts: a live-tree old receipt (fix/ head) is kept
  PASS  receipts: a live-tree old receipt (open-PR head, two lanes) is kept
  PASS  receipts: a dead-tree old receipt is deleted
  PASS  receipts: a dead-tree young receipt is kept
  PASS  receipts: a legacy two-part name goes by age alone (old deleted)
  PASS  receipts: chunk of 1 deletes both, no FAILED entry
  PASS  receipts: a young legacy name is kept
  PASS  receipts: the 3-part parse anchors on both 40-hex ends
  PASS  receipts null (live-tree test): the same old receipt with no live trees is deleted
  PASS  receipts null (age test): the same dead receipt is deleted old, kept young
  PASS  receipts: an unreadable age is kept, never old
  PASS  receipts: an unreadable head refuses the run, judging no receipt
  PASS  receipts: exactly 24 h old is deleted, a second under is kept
  PASS  receipts: a head's live trees are its 64 nearest commits, not a 65th
  PASS  receipts: a head missing locally is fetched by sha, then read
  PASS  receipts: an unfetched old receipt commit is fetched, its dead tree listed
  PASS  receipts: a refused chunk is delete-FAILED and the later chunks are not tried
  PASS  receipts: an unreadable remote raises, not an empty listing
SELF-TEST PASS (103 checks)

=== last 60 lines of selftests/round-closeout.log
tee: /opt/hpo/runner-temp/closeout-self-test.txt: No such file or directory
closeout: REFUSE: --orch-root is required (it names the state directory this run may collect; there is no default)
  PASS  a run without --orch-root refuses (rc 2) naming it
  PASS  null control: a run naming the root passes that refusal
  PASS  self_group_for names the round's own closeout group
  PASS  a round-11 roster proceeds past its own group and names R10's as a blocker
  PASS  a file that is not a roster names no self group (refuses)
  PASS  no --report-dir reports under the --roster-file's round
  PASS  no --report-dir and a roster file naming no round refuses, rc 2
  PASS  both --report-dir arms ran (deleting either is refused here)
  PASS  a dry run with a group open exits 0 and says --apply would refuse B
  PASS  a dry run prints the plan
  PASS  a dry run writes nothing (remote refs, tree, report dir)
  PASS  a round-11 dry run with only its own closeout group open does not refuse
  PASS  null control: the same round-11 dry run names R10-CLOSEOUT-CLEANUP open
  PASS  --apply with a group open refuses (rc 2) naming it
  PASS  ...and wrote nothing
  PASS  roster_blockers names every other open group and skips this one
  PASS  a fixture roster with only the post-stamp owner step open proceeds
  PASS  a refused group (no open host) is not a blocker
  PASS  a ruled group whose host is still open blocks
  PASS  a refused group whose host is still open blocks (roster_lib.CLOSED_STAGES drops it from open_groups)
  PASS  a deferred group whose host is still open blocks (roster_lib.CLOSED_STAGES drops it from open_groups)
  PASS  a deferred group with no host still blocks, as before CLOSED_STAGES grew
  PASS  null control: an ordinary not-started group still refuses beside the exempt ones
  PASS  a group after the post-stamp step is post-stamp too
  PASS  step 4 does not wait for an issue wired to a post-stamp group
  PASS  null control: step 4 still waits for an unwired issue
  PASS  null: with every other group done, --apply gets past the roster to step 1
  PASS  step 1 blocks on a failing brief_lint and nothing is written after it
  PASS  a blocked run still writes the report, marked BLOCKED
  PASS  a state doc missing from main blocks step 1
  PASS  a policy file still citing a doomed ref blocks step 1, naming the retarget
  PASS  --apply with every other group done runs steps 1-3; step 4 passes with only the successor
  PASS  every tag precedes every delete: the archive tags exist at the old shas
  PASS  the deleted refs are gone from the remote
  PASS  null control: main and the open-PR head are kept
  PASS  a worktree holding an unpushed commit survives
  PASS  null: the clean seat worktree at a pushed head is removed
  PASS  scratch under the orchestrator root goes, the ledger stays
  PASS  the unpushed branch is not deleted, and the final worktree_gc ran once
  PASS  the report states COMPLETE, the left refs with their rule, and the kept worktree
  PASS  an open issue beyond the successor blocks step 4 and the report says BLOCKED
  PASS  unreadable issues block step 4 (never read as zero)
  PASS  a ref to be deleted that lacks its archive tag refuses
  PASS  step 2: a ref moved after the plan read is not deleted; the step reports it
  PASS  step 3: a local branch moved after the read is not deleted
  PASS  null: the same branch at the sha read is deleted
  PASS  step 3: a detached worktree whose HEAD moved after the read is kept
  PASS  null: the same worktree at the HEAD read is removed
closeout self-test: 48 checks, 0 failed

=== last 60 lines of selftests/record-row-generator.log
tee: /opt/hpo/runner-temp/record-row-self-test.txt: No such file or directory
gh_read self-test: 181 checks, 0 failed
record_row self-test: all checks passed

=== last 60 lines of selftests/review-packet.log
  ok   red-unanswered: with the required set read, only the required unit is owed, on a diff touching the reporter's own script
  ok   red-unanswered null: a body naming every red is owed nothing
  ok   red-unanswered unread set: main's nightly-status red is not owed by a diff touching only a test file
  ok   red-unanswered unread set: a diff touching tests/nightly_status.py owes both
  ok   red-unanswered unread set: #2954's workflow diff still owes nightly-status
  ok   red-unanswered null: no concluded red reads nothing
  ok   red-unanswered unread set: main's delivery-status red is not owed by a diff adding only its own row
  ok   red-unanswered unread set: a delivery row the base already had owes delivery-status
  ok   red-unanswered: under the train's set, a delivery row the base had owes delivery-status nothing
  ok   red-unanswered: a path list policy_lint refuses is UNAVAILABLE, not no unanswered red
  ok   independence: a harness the diff edits is refused as the fixer's
  ok   independence: a harness absent at the base is refused
  ok   independence null: a base harness the diff leaves alone is the finder's
  ok   independence: --harness-file inside the checkout is refused
  ok   handoff-not-applied: #2887's shape (old head merged with main, tip outside) refuses
  ok   handoff-not-applied: the `fix/<t>-pr` spelling reads handoff/<t>
  ok   handoff-not-applied null: a head containing the handoff tip renders
  ok   handoff-not-applied null: a pull request with no handoff ref renders
  ok   handoff-not-applied null: a branch not spelled fix/<t> renders
  ok   S14 roster landing: the 3377 shape (head holds the named snapshot, an ancestor of the tip) renders with the advisory
  ok   S14 roster landing: a named snapshot not in the head is refused
  ok   S14 roster landing: a named snapshot that is an ancestor of the tip but not of the head is refused
  ok   S14 roster landing: a snapshot in the head but not an ancestor of the tip is refused
  ok   S14 roster landing null: a fixer topic (not the round's) with the same shape is refused as today (#2887)
  ok   repo(): a git read runs in the checkout the working directory is in, not the tool's install
  ok   diff_paths: an added delivery row is touched, and only a file the base had is existing
  ok   diff_paths -> red-unanswered: the row the diff adds owes main's delivery-status nothing
  ok   scope_facts: a later round's diff is `git diff <rh> <head>` alone -- the round-one row is not in it
  ok   scope_facts null: a first round over the same head reads the three-dot diff, round one's row included
  ok   scope_facts null: a reviewed head that is not the head's ancestor reads the three-dot diff
  ok   UNAVAILABLE: a working directory outside a checkout exits 3, not 1, and writes nothing
  ok   UNAVAILABLE: a failing `gh` is unavailable, never a refusal
  ok   UNAVAILABLE: a git read that cannot resolve is unavailable, never a refusal
  ok   introduced: the head's red the scope reaches is INTRODUCED, the unreached one is not, by 1 job-step read
  ok   an unread scope (git unable to diff): every head red but the push-only drift step counts
  ok   a head whose job did not conclude failure costs one listing and no job read
  ok   fail closed: the head's job unreadable refuses introduced-red, never reads clean
  ok   fail closed: the head's listing unreadable refuses introduced-red, never reads clean
  ok   build: an INTRODUCED step is an introduced-red refusal naming the step
  ok   null: a head red only on unreached steps (inherited) refuses nothing
  ok   one notion of red: merge_train.RED_CONCLUSIONS is this file's RED
  ok   a hang the PR makes (job timed_out, step cancelled) is INTRODUCED: the step and the timeout, refused
  ok   a cancelled step inside a failed job is INTRODUCED
  ok   fail closed: a job-level cancelled at the head, with no unread count, refuses introduced-red
  ok   PC-1113-15: a job still running dispatches, the packet marked `introduced-red: pending`, never read clean
  ok   L3: unread introduced-red read 1 of 3 is an advisory, not a refusal
  ok   L3: unread introduced-red read 2 of 3 is an advisory, not a refusal
  ok   L3: the third consecutive unread introduced-red read escalates, refusing
  ok   unread: results 1 and 2 pass, the third escalates; the lines say not red / fail closed
  ok   l3.tally: one key's consecutive unread count, reset by a read, keys apart; an unreadable state file restarts at this result
  ok   L3: ci_facts counts one pull request's consecutive unread reads; another PR is apart; a read resets
  ok   gather's ci_facts carries the INTRODUCED reading build refuses (M9: its wiring), and asks classify the review stage at every head, a head with no required red included (part C)
  ok   C packet: a head pending at the review stage refuses first, naming what it waits on; one not ready refuses first with its cause and classed reds
  ok   C packet null: a ready answer, and a read with no stage suffix (a facts dict built before the stage was asked), add no head-ready refusal; an unread classifier fails closed
  ok   C packet domain: every (answer, cause, reds, waits) of the stage suffix, 144 lines, names with spaces included, refuses exactly when not ready, naming its waits or its cause and reds
  ok   C carry: a landed citation at an id that is not a commit (deadbee0) is that carry's own `unlanded: <id> is not a commit` line, where the ancestry read raises for the whole packet; null: a real commit beside it is read on, and `R11-CARRY-3` is no commit either
  ok   C carry: a roster ref that is not an object leaves the cite unread, an advisory; null: a commit off a readable roster ref still refuses
  ok   C hot-file: with the train state unset (boarded unread) a shared hot file is an advisory, not a refusal; null: a read train that does not board it refuses
  ok   C wiring: gather and handoff read the landed carries and the hot files through landed_reading and hot_reading, and an unset train state is an unread boarded fact (None), not an empty train
review_packet self-test: 147 checks, 0 failed

=== last 60 lines of selftests/review-carry.log
tee: /opt/hpo/runner-temp/review-carry-self-test.txt: No such file or directory
  ok   a merge-only move answers CARRY
  ok   the merge-only move's branch-only count is 1
  ok   the merge it counted is the merge itself
  ok   a code move answers FRESH-REVIEW
  ok   the code move's branch-only count is 2
  ok   a re-cut merge of the branch's own previous head answers CARRY
  ok   its branch-only count is 2, both merges
  ok   head did not move answers CARRY
  ok   a bot-subject commit after a code move answers FRESH-REVIEW
  ok   a mutation-autofix pin commit adding a ledger row answers CARRY
  ok   a pin commit rewriting a ledger row the reviewed head holds answers FRESH-REVIEW
  ok   the same pin commit under the bot's name and another email answers FRESH-REVIEW
  ok   a revert and its re-apply answers CARRY (L6)
  ok   and counts its two non-merge commits
  ok   the same range on a head that is no branch tip of origin (a fork's) answers FRESH-REVIEW
  ok   it names the head as not ours
  ok   a fork's head carries the automatic merge of main (null control)
  ok   a re-apply one byte away answers FRESH-REVIEW
  ok   a merge of a non-main branch answers FRESH-REVIEW
  ok   a newer main ref does not change the answer
  ok   a force-push answers FRESH-REVIEW
  ok   the force-push names itself
  ok   the hand-resolved fixture really conflicts
  ok   the hand-resolved merge is a merge
  ok   a hand-resolved conflict merge answers FRESH-REVIEW
  ok   it names the merge as not automatic
  ok   a clean merge carrying a line of its own answers FRESH-REVIEW
  ok   the same merge, git's automatic result, answers CARRY
  ok   the claim fixture really conflicts
  ok   a claim file resolved to the union of both sides answers CARRY
  ok   a claim file resolved dropping a line answers FRESH-REVIEW
  ok   it names the claim file
  ok   an automatic merge that rewrote the branch's hunk context answers FRESH-REVIEW
  ok   it names the branch's own diff
  ok   an unknown sha cannot decide
review_carry self-test: 35 checks, 0 failed

=== last 60 lines of selftests/roster-editor.log
pushed wsw-1 at 3ab4ae5b5c420dbea354c1e823b624d22810f097
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed wsw-1 at 57f66fc8a8a4feb0cd5a3c60856e72101baeac05
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed wsw-1 at 917b09fd079793546069a6afd21a752a957d3542
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
WARN carry to R9-A: PR #2836 is open on it
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed wsw-1 at 8c946fbcebb7683204149c1f323076830b55dee8
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed wsw-1 at 98ce544b292da32285fc7f09de8042c56e646c3d
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed wsw-1 at 5ccc45700ad797f71dc8e613f7494a9097dd75b6
roster: dev/programme/rosters/wave-r9-groups.json on wsw-1
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed wsw-1 at 26ef07ffc02847c979040aa46feb3730f0b3ec59
roster: dev/programme/rosters/wave-r9-groups.json on batch-1
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed batch-1 at 1658572647775d554518d9d9fc60c3da2c1e63a3
roster: dev/programme/rosters/wave-r9-groups.json on single-1
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed single-1 at 0dc8e3eb0b8943e88f9ce9e9501f3740f1bf011f
roster: dev/programme/rosters/wave-r9-groups.json on batch-2
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed batch-2 at 758dd2422426054cd0b0fb4d6f14b714a808eec9
roster: dev/programme/rosters/wave-r9-groups.json on batch-3
roster: dev/programme/rosters/wave-r9-groups.json on batch-3
roster: dev/programme/rosters/wave-r9-groups.json on edit-byte
no change: set-resume R9-A wrote the roster's own bytes (byte-identical); nothing to commit or push
roster: dev/programme/rosters/wave-r9-groups.json on edit-byte
no change: set-after R9-A wrote the roster's own bytes (byte-identical); nothing to commit or push
roster: dev/programme/rosters/wave-r9-groups.json on edit-1
roster: dev/programme/rosters/wave-r9-groups.json on edit-2
roster: dev/programme/rosters/wave-r9-groups.json on edit-3
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed edit-3 at b768ab7f511206f81605d8aee0abadbab41fd3fe
roster: dev/programme/rosters/wave-r10-groups.json on handoff/audit-r10-roster
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed handoff/audit-r10-roster at 299de3b05fdc52c4dc4a1214d9df34d70ddf90af
roster: dev/programme/rosters/wave-r9-groups.json on edit-r9
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed edit-r9 at db59db26e93f5c1e6200e9b7a9ef7f8343c04fed
roster: dev/programme/rosters/wave-r9-groups.json on edit-1
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed edit-1 at 83667185ed0ebe34cce8c646dcaaf4549151989a
roster: dev/programme/rosters/wave-r9-groups.json on edit-1
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed edit-1 at 174147d31f42afdb53d203e91e64f48705f5aab9
roster_edit self-test: 327 checks, 0 failed

=== last 60 lines of selftests/roster-library.log
tee: /opt/hpo/runner-temp/roster-lib-self-test.txt: No such file or directory
  scope  18 registered stage(s), 0 absent from web-fix-wave.js KNOWN_STAGES
roster_lib self-test: 135 checks, 0 failed

=== last 60 lines of selftests/roster-sync-reconciler.log
tee: /opt/hpo/runner-temp/roster-sync-self-test.txt: No such file or directory
roster_sync self-test: 98 checks, 0 failed

=== last 60 lines of selftests/seat-venv-recipe.log
tee: /opt/hpo/runner-temp/seat-venv-self-test.txt: No such file or directory
  ok   the shim arms run a real interpreter, not a script
  ok   seat-python exports HPO_TYPING_PYTHON when venv-ha exists and the variable is unset
  ok   seat-python does not override a value the seat set
  ok   seat-python does not override an empty value the seat set
  ok   seat-python3 exports HPO_TYPING_PYTHON when venv-ha exists and the variable is unset
  ok   seat-python3 does not override a value the seat set
  ok   seat-python3 does not override an empty value the seat set
  ok   the shim exports nothing when venv-ha is absent (null control)
  ok   seat-python reaches the default root's venv-ci when the seat's state holds none
  ok   seat-python3 reaches the default root's venv-ci when the seat's state holds none
  ok   seat-python refuses naming the build command when no root holds a pinned interpreter
  ok   seat-python never falls through to an unpinned interpreter (null control)
  ok   seat-python3 refuses naming the build command when no root holds a pinned interpreter
  ok   seat-python3 never falls through to an unpinned interpreter (null control)
  ok   --check reports venv-ha when it is present
  ok   --check refuses a venv-ha whose homeassistant assertion fails
  ok   --check accepts a venv-ha at the typing lock's homeassistant pin (2026.12.2)
  ok   --check refuses a venv-ha off the lock's pin (null control)
  ok   --check refuses a missing venv-ha
  ok   pins() still hash-pins (venv-ci control)
  ok   every pip install in seat_venv.sh and cloud-setup.sh is hash-checked
  ok   a planted pip upgrade by name reads as unhashed (null control)
  ok   cloud-setup.sh's uv lock is the typing lock's uv pin and its hashes alone
  ok   the build calls pins() for venv-ha with --no-deps from the typing lock
  ok   check() carries cloud-setup.sh's homeassistant assertion
  ok   cloud-setup.sh asserts the same homeassistant version
  ok   cloud-setup.sh reads that version from the typing lock
  ok   cloud-setup.sh is still the oracle for that pins call
  ok   the source gh shim carries the gcpy placeholder (null control)
  ok   --install-shims bakes the tree's gh_comment.py path into the installed gh shim
  ok   the source gh shim carries the log-home placeholder (null control)
  ok   --install-shims fixes the host-wide log home, not the caller's HPO_STATE_DIR
seat_venv self-test: 32 checks, 0 failed

=== last 60 lines of selftests/gh-call-log-shim.log
  ok   second tree: null control: an untracked file of the same path and name, outside any checkout
  ok   second tree: null control: a checkout whose script is not tracked
  ok   second tree: null control: the same file with a local edit
  ok   second tree: null control: a clean tracked script in a repository holding no seat-gh
  ok   mutant: the tracked-file predicate dropped lets an untracked script through
  ok   mutant: the unmodified predicate dropped lets a locally edited script through
  ok   mutant: the this-repository predicate dropped lets another repository's script through
  ok   mutant: the guard's issue number changed lets the planted post through
  ok   planted: a raw `gh api` post to the continuation record issue is refused
  ok   planted: a `gh issue comment` on the continuation record issue is refused
  ok   null control: a `gh issue comment` on the issue after it reaches the real gh
  ok   mutant: the continuation dropped from the trackers lets its planted post through
  ok   mutant killed: --body not read as taking a value (a #202 comment with a body word is refused)
  ok   mutant killed: leading zeros kept
  ok   mutant killed: no percent-decoding
  ok   mutant killed: trailing slash kept on the target
  ok   mutant killed: an unreadable target passes
  ok   mutant killed: dot segments kept
  ok   mutant killed: empty path segments kept
  ok   mutant killed: the deny-by-default arm passes an unknown subcommand
  ok   mutant killed: an unknown flag on issue close is let through
  ok   mutant killed: graphql mutations let through
  ok   mutant killed: path segments not lower-cased
  ok   mutant killed: path segments not lower-cased (comments segment)
  ok   --allow-escape-sequences on actions/jobs/7/logs passes
  ok   the flag plus -f body=x on issues/201/comments is still refused as a comment write
  ok   --bogus is refused with the unknown-flag message
  ok   null control: a plain GET of a non-tracker path passes
  ok   mutant killed: --allow-escape-sequences dropped from API_BOOL (case 1 would fail)
  ok   mutant killed: a comment by id let through
  ok   mutant killed: issue close -c value not skipped (target read as the value)
  ok   mutant killed: python -W/-X value read as the script
  ok   mutant killed: the script matched by basename
  ok   the shim's trackers are budget_raise_gate.RECORD_ISSUES
  ok   the hermetic guard: the only gh is the shim, or none, on the arm's PATH
  ok   no real gh: one line, rc 127, no self-exec
  ok   control: with a fake gh on the old-style PATH the old arm is red (the shim execs it)
  ok   control: the same fake gh is invisible to the hermetic PATH, the arm stays green
  ok   mutation: a PATH that includes the fake gh fails the hermetic guard
  ok   mutation: the old-style PATH fails the hermetic guard
  ok   top ranks callers and endpoints by count
  ok   --since drops earlier lines
  ok   a malformed --since is refused
  ok   coverage reads the shim marker, not the name
  ok   a real gh ahead of the shim reads as not logged
  ok   an empty log with a non-shim gh first: rc 3 and the UNATTRIBUTED line naming it
  ok   lines all before --since are no call logged: rc 3
  ok   the shim first and nothing logged still reads rc 3, naming the shim
  ok   no gh on PATH at all is named, and no --since reads from the log's start
  ok   null control: one logged call gives rc 0 and today's tables
  ok   the CLI exits 3 with the line on an empty window
  ok   calls are counted per bucket: REST paths core, graphql and the GraphQL-served commands graphql, search search, rate_limit free
  ok   null control: a target the shim could not log, or an unknown subcommand, is unattributed and never core
  ok   --top prints the bucket table, and --since bounds it like the other two
  ok   a call written with HPO_STATE_DIR unset is counted by --top with it set to another dir
  ok   a call under another HPO_STATE_DIR is counted by --top with HPO_STATE_DIR unset: the host log alone reads 3
  ok   the report labels each source's own count
  ok   null control: one log with one call prints today's tables, no sources table
  ok   --log reads that file alone
gh_calls self-test: 229 checks, 0 failed

=== last 60 lines of selftests/state-doc-writer.log
round state: handoff/audit-r9-plan at handoff/round9/state/
generated handoff/round9/state/FLOW-BOARD.md: 2495 bytes
generated handoff/round9/state/NEXT-SESSION-PROMPT.md: 2395 bytes
generated handoff/round9/state/PLAN-TABLE.md: 1100 bytes
generated handoff/round9/state/RESUME-CURRENT.md: 676 bytes
pushed handoff/audit-r9-plan at 98120832ea62c3adec512a62a7fe66c114d6f751
mirrored handoff/round9/state/FLOW-BOARD.md -> /tmp/tmpls9zdq39/sync-mirror/FLOW-BOARD.md
mirrored handoff/round9/state/NEXT-SESSION-PROMPT.md -> /tmp/tmpls9zdq39/sync-mirror/NEXT-SESSION-PROMPT.md
mirrored handoff/round9/state/PLAN-TABLE.md -> /tmp/tmpls9zdq39/sync-mirror/PLAN-TABLE.md
mirrored handoff/round9/state/RESUME-CURRENT.md -> /tmp/tmpls9zdq39/sync-mirror/RESUME-CURRENT.md
roster_sync: pull requests: 3 read offline from --pr-state
roster_sync: R9-MERGED: stage not-started -> done at ffffffffffff (PR #41 MERGED)
roster_sync: R9-OPEN: stage queued -> in-progress (PR #42 OPEN)
roster_sync: SKIP R9-DEFER: stage deferred is a human disposition (PR #43 MERGED); left alone
roster: dev/programme/rosters/wave-r9-groups.json on handoff/audit-r9-roster
lint gate: TOTAL: 0 error(s) from a fresh origin/main checkout
pushed handoff/audit-r9-roster at f8c856b7994163f3d0971c83a95779f06dbd4fcf
beat: fetched origin/handoff/audit-r9-roster
round state: handoff/audit-r9-plan at handoff/round9/state/
generated handoff/round9/state/FLOW-BOARD.md: 2495 bytes
generated handoff/round9/state/NEXT-SESSION-PROMPT.md: 2389 bytes
generated handoff/round9/state/PLAN-TABLE.md: 1043 bytes
generated handoff/round9/state/RESUME-CURRENT.md: 632 bytes
pushed handoff/audit-r9-plan at b05e44d91024ce5858463f7b1536b71089c335fe
mirrored handoff/round9/state/FLOW-BOARD.md -> /tmp/tmpls9zdq39/sync-mirror/FLOW-BOARD.md
mirrored handoff/round9/state/NEXT-SESSION-PROMPT.md -> /tmp/tmpls9zdq39/sync-mirror/NEXT-SESSION-PROMPT.md
mirrored handoff/round9/state/PLAN-TABLE.md -> /tmp/tmpls9zdq39/sync-mirror/PLAN-TABLE.md
mirrored handoff/round9/state/RESUME-CURRENT.md -> /tmp/tmpls9zdq39/sync-mirror/RESUME-CURRENT.md
roster_sync: pull requests: 3 read offline from --pr-state
roster_sync: RECORD-INVALID R9-MERGED ffffffffffffffffffffffffffffffffffffffff does not resolve to a commit
roster_sync: SKIP R9-DEFER: stage deferred is a human disposition (PR #43 MERGED); left alone
roster_sync: no derived change on handoff/audit-r9-roster; nothing written
beat: fetched origin/handoff/audit-r9-roster
round state: handoff/audit-r9-plan at handoff/round9/state/
generated handoff/round9/state/FLOW-BOARD.md: 2495 bytes
generated handoff/round9/state/NEXT-SESSION-PROMPT.md: 2389 bytes
generated handoff/round9/state/PLAN-TABLE.md: 1043 bytes
generated handoff/round9/state/RESUME-CURRENT.md: 632 bytes
already current: handoff/audit-r9-plan at b05e44d91024 carries these bytes; nothing to commit or push
mirrored handoff/round9/state/FLOW-BOARD.md -> /tmp/tmpls9zdq39/sync-mirror/FLOW-BOARD.md
mirrored handoff/round9/state/NEXT-SESSION-PROMPT.md -> /tmp/tmpls9zdq39/sync-mirror/NEXT-SESSION-PROMPT.md
mirrored handoff/round9/state/PLAN-TABLE.md -> /tmp/tmpls9zdq39/sync-mirror/PLAN-TABLE.md
mirrored handoff/round9/state/RESUME-CURRENT.md -> /tmp/tmpls9zdq39/sync-mirror/RESUME-CURRENT.md
roster_sync: pull requests: 3 read offline from --pr-state
roster_sync: RECORD-INVALID R9-MERGED ffffffffffffffffffffffffffffffffffffffff does not resolve to a commit
roster_sync: SKIP R9-DEFER: stage deferred is a human disposition (PR #43 MERGED); left alone
roster_sync: no derived change on handoff/audit-r9-roster; nothing written
beat: fetched origin/handoff/audit-r9-roster
round state: handoff/audit-r9-plan at handoff/round9/state/
generated handoff/round9/state/FLOW-BOARD.md: 2495 bytes
generated handoff/round9/state/NEXT-SESSION-PROMPT.md: 2389 bytes
generated handoff/round9/state/PLAN-TABLE.md: 1043 bytes
generated handoff/round9/state/RESUME-CURRENT.md: 632 bytes
already current: handoff/audit-r9-plan at b05e44d91024 carries these bytes; nothing to commit or push
mirrored handoff/round9/state/FLOW-BOARD.md -> /tmp/tmpls9zdq39/sync-mirror/FLOW-BOARD.md
mirrored handoff/round9/state/NEXT-SESSION-PROMPT.md -> /tmp/tmpls9zdq39/sync-mirror/NEXT-SESSION-PROMPT.md
mirrored handoff/round9/state/PLAN-TABLE.md -> /tmp/tmpls9zdq39/sync-mirror/PLAN-TABLE.md
mirrored handoff/round9/state/RESUME-CURRENT.md -> /tmp/tmpls9zdq39/sync-mirror/RESUME-CURRENT.md
roster_sync: pull requests: 3 read offline from --pr-state
state_docs self-test: all checks passed

=== last 60 lines of selftests/outside-contract.log
ok   REFUSE: a closed pull request of the head branch on the SECOND page
ok   (null control) a manifest path with no manifest at either end changes no version
ok   REFUSE: a manifest that parses at neither end is not read as an unchanged version
ok   check(): handed no gate, it loads this tree's
ok   check(): by default the pull request's head is fetched from origin, by a refspec holding only the number
ok   REFUSE: the fetched refs/pull head is not the head the API named
ok   admitted with class O: the CLASS O line leads and the closing line counts each class
ok   approve REFUSE: no --mandate, refused as that and before any read
ok   approve(): handed no gate it loads this tree's, and by default fetches the head
ok   approve REFUSE, nothing posted: a role whose words make the body cite a second mandate
ok   approve leaves no body file behind
ok   approve REFUSE: the reviews API refused the post, named as that
ok   approve reads its own review back from the LAST page of the review list
ok   approve REFUSE, nothing posted: the owner's own CHANGES_REQUESTED on the SECOND page
ok   approve REFUSE: the mandate gone between the post and the read-back, so the landed review is not reported as approved
ok   approve REFUSE: the pull request unreadable
ok   cli cross: a fork's head prints its line and exits 0
ok   cli cross: a head of ours exits 3
ok   cli classify: one line per path, the delivery row free for the --pr named, exit 0
ok   cli classify REFUSE: CODEOWNERS unreadable exits 1
ok   cli classify reads origin/main when no --ref is given
ok   cli classify: --ref names the ref the rules are read at
ok   cli check: admitted at origin/main by default, and --no-fetch fetches nothing
ok   cli check: --ref names the ref the contract is read at
ok   cli check: without --no-fetch the head is fetched
ok   cli check: --comment hands the verdict comment to the contract
ok   cli check: --early turns an owed class-O read from a refusal into PENDING
ok   cli check: --pull-json judges the file and makes no gh call
ok   cli check REFUSE: --pull-json pull.json.absent exits 1, never falling back to the API
ok   cli check REFUSE: --pull-json bad.json exits 1, never falling back to the API
ok   cli approve REFUSE: a --head that is no 40-hex commit, before any read
ok   cli approve: posts the default role's body at --head under --mandate, fetching the head
ok   cli approve: --role is the role written, and --no-fetch fetches nothing
ok   cli approve REFUSE: no --mandate is no mandate
ok   cli approve: --ref names the ref, origin/main by default
ok   cli: no subcommand exits 2: a required argument is never defaulted
ok   cli: check --pr 7 exits 2: a required argument is never defaulted
ok   cli: check --repo tvofi/heatpump_optimizer exits 2: a required argument is never defaulted
ok   cli: classify README.md exits 2: a required argument is never defaulted
ok   cli: cross --pr 7 exits 2: a required argument is never defaulted
ok   cli: cross --repo tvofi/heatpump_optimizer exits 2: a required argument is never defaulted
ok   cli: approve --pr 7 --head aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa exits 2: a required argument is never defaulted
ok   cli: approve --repo tvofi/heatpump_optimizer --head aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa exits 2: a required argument is never defaulted
ok   cli: approve --repo tvofi/heatpump_optimizer --pr 7 exits 2: a required argument is never defaulted
ok   git(): a command's stdout comes back
ok   git(): a failing command raises, never an empty answer
ok   show(): a path at a ref comes back
ok   show(): a path the ref does not hold is None, never empty text
ok   changed(): the merge base and the three-dot path list
ok   carries(): app_approve.sh --carry says yes for a head onto itself
ok   carries(): and no for a commit that is no ancestor of the head
ok   now_utc(): the instant a mandate is judged at is the clock's, with a zone
ok   REFUSE: policy_lint.mjs with empty policy arrays
ok   REFUSE: a closure.py whose GATE_FILES is no literal
ok   REFUSE: a closure.py that assigns no GATE_FILES at all
ok   the workflow scan finds a contributor-named value inside a run: block and on a run: line, and not under env:
ok   the workflows were listed
ok   no workflow expands a contributor-named value (head ref, title, body) inside a run: block
ok   tests.yml's laneskip step carries the same-repository conjunct: a fork head restores no lane proof and always runs
outside self-test: 266 checks, 0 failed

=== last 60 lines of selftests/tick-loop.log
tee: /opt/hpo/runner-temp/tick-loop-self-test.txt: No such file or directory
tools/audit/seat/tick_loop.sh: line 263: printf: write error: Broken pipe
  ok   a row's verdict is its reader's: a grep -q that leaves at its match, its writer killed mid-write, still reads the match
  ok   the rows run under pr_args.sh's self-test bound: PR_BOUND set, a session of their own
  ok   the tick's child PATH starts with the seat bin dir, whose gh shim it finds; no TICK-GH line
  ok   a PATH already led by the seat bin dir (a restart's exec) is not prepended twice
  ok   a seat bin dir with no gh shim: one TICK-GH flag line naming the gh found, beside the banner
  ok   --once: one pass, cloud_relay.sh pass --confirm first, then the tick with its args; one banner
  ok   null control: no cloud_relay.sh in the tree (before #2419) skips the relay and still ticks
  ok   a failing relay pass is reported and the tick still runs; the tick's status is reported
  ok   a relay slower than the interval does not delay the board; the banner says relay=running
  ok   a pass that finds the relay in flight starts none (no overlap) and still ticks
  ok   the in-flight relay was left to finish after its loop exited, never killed
  ok   null control: the late relay is reaped with its log next pass, and a fast relay reports ok
  ok   a TERM to the loop's process group leaves the in-flight relay to write its rc
  ok   a relay that ends during the sleep is followed by another after the gap, with no tick pass between
  ok   null control: a relay still in flight at the gap starts none
  ok   a non-numeric --interval refuses
  ok   each pass calls the heartbeat once, with the pass line (no --out path)
  ok   a failing heartbeat is printed, never silent, and the loop still exits cleanly
  ok   --sweep: one sweep after the tick, its last line after the banner, its whole output in <out>.sweep.log
  ok   --sweep: the next pass inside the interval sweeps nothing (the slow backstop)
  ok   null control: a pass once the interval has passed sweeps again
  ok   null control: without --sweep no sweep runs (the default loop adds nothing and starts no train)
  ok   a refused sweep is reported with its rc and the pass still completes
  ok   a real pass moves heartbeat/orchestrator on the remote
  ok   null control: a refused push is printed with its reason and the pass still completes
  ok   freshness null control: behind 0 is silent (code=<sha7> behind=0 on the banner) and does not exec
  ok   freshness: a commit outside the loop's code paths is not counted (the path filter)
  ok   freshness: behind within the bound and no change to the loop's own files relays, restarts nothing; the heartbeat says behind=1
  ok   freshness: a held relay lock does not restart, skips the relay and still writes the board under TICK-STALE
  ok   freshness: a dirty tree prints the banner, skips the relay and is never moved
  ok   freshness null control: one stale pass writes no OWED line on the board
  ok   freshness: a second consecutive stale pass ends the board with one '-> OWED relay-skipped' line: why, code and behind
  ok   freshness: a fresh pass clears the count, and its board carries no OWED line
  ok   freshness: a branch holding a commit origin/main lacks is never moved, and says why
  ok   freshness: a pass already restarted does not exec again (at most once per pass)
  ok   freshness: origin/main's tick_loop.sh failing bash -n is never checked out or exec'd
  ok   freshness: a loop-file change with a free lock and a clean detached tree checks out origin/main and execs it with the same args
  ok   freshness: a clean branch-backed checkout behind origin/main with no commit of its own restarts on its branch at origin/main
  ok   the self-test run from a branch checkout behind origin/main passes and does not move its HEAD
  ok   the self-test run from a detached checkout behind origin/main passes and does not move its HEAD
  ok   the self-test run with GIT_DIR naming a detached checkout behind origin/main passes and does not move its HEAD
  ok   the poison row: the 104 names the script and its helpers read, each a sentinel in the caller's environment, reach no row's environment, arguments or output, and the run passes under offline_spy.py with no network or remote git call
  ok   fail closed (func): a caller function named exec that skips the env -i re-exec ends in a refusal, no row run, the HPO_HEARTBEAT_REMOTE repository holding no ref
  ok   fail closed (bashenv): a caller function named exec that skips the env -i re-exec ends in a refusal, no row run, the HPO_HEARTBEAT_REMOTE repository holding no ref
  ok   null control: the same caller with no function named exec runs every row under env -i, passes, and touches no repository it names
  ok   the self-test's rows pass under offline_spy.py: no network call, no remote git call, their git calls seen
  ok   null control: offline_spy.py counts one git call at that URL as a remote git call
  ok   null control: a branch checkout at origin/main (behind 0) passes and stays put
tick_loop self-test: 48 checks, 0 failed

=== last 60 lines of selftests/selftest-absorb.log
  ok   land: no open pull request and a red run: the table pushed as the standing ref and the pull request opened from it into main as the author App, its body naming the pushed head
  ok   land: an open the API refuses (POST) is red, open-refused, and claims nothing opened
  ok   land: a re-body the API refuses (PATCH) is red, open-refused, and claims nothing updated
  ok   land null (green run 44379511133): nothing open, nothing owed: no push, no write, clean, rc 0
  ok   land: a refusal absorb cannot repair is RECORD-OWED, rc 4, and opens nothing
  ok   land: a refused push opens nothing and is red
  ok   land: an unreadable API is UNREADABLE, rc 2, and writes nothing
  ok   the body names the head, the runs and the review's command, and closes nothing
  ok   the body passes policy_lint.mjs's own body contract at its head, the table its one path
  ok   CODEOWNERS (D1): the table alone is unowned, the rest of /tools/ci/ stays owned; null: without the exemption line the table is owned
  ok   .github/workflows/selftest-absorb.yml: main's copy on CI's completion, record-writer's Apps through app_mint.sh, a read-only GITHUB_TOKEN, the land call's exit the job's; each plant reads as a defect
  ok   mutant failure_not_red killed by: defect (run 44922703115 at a8efe1d1c2): OWED 738 read(s), 7 step(s), rc 1, from that run alone
  ok   mutant absorbed_ignored killed by: a green drift step with a selftest-absorbed artifact (rung 1's ABSORB OWED note) is owed, not clean
  ok   mutant window_past_clean killed by: the window: every red or owed run back to the last clean one; a cancelled run is no measurement
  ok   mutant window_uncapped killed by: the window stops at --max-runs
  ok   mutant absorb_at_run_head killed by: the runs are absorbed by origin/main's tip, never the runs' head
  ok   mutant remain_ignored killed by: absorb adds nothing and refusals remain: RECORD-OWED, rc 4
  ok   mutant red_at_tip_ignored killed by: absorb adds nothing at the red run's own head (UNMEASURED, EXTRA, a gap): RECORD-OWED, rc 4
  ok   mutant no_remain_is_clean killed by: an absorb that prints no remain line (a tip before it) is UNREADABLE, never clean
  ok   mutant unchanged_any_tip killed by: --push: a standing ref on an older tip is re-cut and pushed (null control of the one above)
  ok   mutant unchanged_never killed by: --push: a standing ref holding this table on this tip is unchanged, and nothing is pushed
  ok   mutant push_refusal_silent killed by: --push: a refused push is PUSH-REFUSED with its reason, still rc 1
  ok   mutant verify_no_cmp killed by: verify: a head table that differs from the regeneration is refused
  ok   mutant verify_any_paths killed by: verify: a head that changes any other path is refused
  ok   mutant verify_any_at killed by: verify: a message whose --at is not the head's parent is refused
  ok   mutant verify_no_grows killed by: verify: a head table that drops a read of its parent's is refused
  ok   mutant jobs_page_unguarded killed by: a run whose instrument-self-tests job is past the jobs API's first page is UNREADABLE, never walked past
  ok   mutant absorb_rc_ignored killed by: an absorb that exits non-zero is UNREADABLE even when it printed a summary line, and nothing is owed
  ok   mutant verify_only_unreadable killed by: verify: a regeneration that reads CLEAN (absorbs nothing) is VERIFY-REFUSED, naming it
  ok   mutant clean_absorbs killed by: null (green run 44379511133): CLEAN, rc 0; no download, clone, absorb or push
  ok   mutant guard_any_author killed by: the guard refuses another author (a bot of another id)
  ok   mutant guard_any_branch killed by: the guard refuses a fork's branch of the same name
  ok   mutant guard_open_any killed by: the guard refuses a closed pull request
  ok   mutant guard_conflict_ok killed by: the guard refuses a conflict with main
  ok   mutant guard_any_files killed by: the guard refuses a second file beside the table
  ok   mutant guard_any_status killed by: the guard refuses the table deleted
  ok   mutant land_unguarded killed by: land: a head the guard refuses is not verified, approved or merged
  ok   mutant land_unverified killed by: land: a head verify refuses is never approved or merged: the approver App's approvals are dismissed, the table re-absorbed and pushed, the pull request re-bodied at the new head
  ok   mutant land_no_hold killed by: land: an open table pull request the guard and verify pass is approved by the approver App at its head and merged by the author App pinned to it; nothing is re-absorbed or pushed
  ok   mutant review_every_pass killed by: land: one approving review per head: a head the approver App already approved is not reviewed again
  ok   mutant review_as_author killed by: land: an open table pull request the guard and verify pass is approved by the approver App at its head and merged by the author App pinned to it; nothing is re-absorbed or pushed
  ok   mutant review_refusal_ignored killed by: land: a refused review is red and nothing is merged
  ok   mutant merge_unpinned killed by: land: an open table pull request the guard and verify pass is approved by the approver App at its head and merged by the author App pinned to it; nothing is re-absorbed or pushed
  ok   mutant pending_is_red killed by: land: a merge the ruleset refuses (required checks still running) is PENDING, green, and the head held
  ok   mutant any_refusal_pending killed by: land: any other merge refusal is red
  ok   mutant no_approver_merges killed by: land: no approver identity: no review, no merge attempt, the pull request keeps the manual review
  ok   mutant no_dismissal killed by: land: a head verify refuses is never approved or merged: the approver App's approvals are dismissed, the table re-absorbed and pushed, the pull request re-bodied at the new head
  ok   mutant foreign_written killed by: land: a pull request on the standing ref by another author is refused before any write: no dismissal, no re-absorb, no push to its branch, no re-body, no merge (red)
  ok   mutant approve_any_head killed by: land: an approval at an older head is not one at this head: the approver App reviews the live head, then the merge
  ok   mutant write_tempdir_leaked killed by: land: each write's payload directory is removed once the write returns
  ok   mutant standing_unfetched killed by: land: the standing ref is fetched before verify reads the head (else verify cannot resolve it)
  ok   mutant push_refusal_opens killed by: land: a refused push opens nothing and is red
  ok   mutant land_open_refusal_ok killed by: land: an open the API refuses (POST) is red, open-refused, and claims nothing opened
  ok   mutant patch_refusal_ok killed by: land: a re-body the API refuses (PATCH) is red, open-refused, and claims nothing updated
  ok   mutant dismiss_as_approver killed by: land: the dismissal of a refused head's approvals is written as the author App, never the approver
  ok   mutant record_owed_opens killed by: land: a refusal absorb cannot repair is RECORD-OWED, rc 4, and opens nothing
  ok   a TERM to the pass TERMs the tool `sh` runs, and none of it survives
  ok     null control: without stop_on_signal the TERM ends the pass and its tool survives
  ok     mutant stop_orphans_tool (sh reaps on the timeout only): the stopped pass leaves its tool running
selftest_absorb self-test: 112 checks, 0 failed

=== last 60 lines of selftests/hooks-setup.log
tee: /opt/hpo/runner-temp/hooks-setup-self-test.txt: No such file or directory
hooks_setup: backed up to settings.json.bak-1797408002501473863
hooks_setup: added liveness SessionStart
hooks_setup: added liveness PostCompact
hooks_setup: added liveness UserPromptSubmit
hooks_setup: added seat-interpreter SessionStart
hooks_setup: added git-identity SessionStart
hooks_setup: nothing to change
hooks_setup: backed up to settings.json.bak-1797408002503445656
hooks_setup: corrected liveness SessionStart
hooks_setup: added liveness SessionStart
hooks_setup: added liveness PostCompact
hooks_setup: added liveness UserPromptSubmit
hooks_setup: added seat-interpreter SessionStart
hooks_setup: added git-identity SessionStart
hooks_setup: nothing to change
hooks_setup self-test: 74 checks, 0 failed

=== last 60 lines of selftests/agy-local-ports.log
tee: /opt/hpo/runner-temp/agy-cloud-dispatch-self-test.txt: No such file or directory
=== agy_cloud_dispatch.py --self-test ===
  ok   call_service builds POST JSON request with csrf header cleanly
  ok   expected_return_refs maps designer and design-reviewer roles cleanly
  ok   status refuses fail-closed when HPO_STATE_DIR unset
  ok   require_cloud_config refuses fail-closed when config env/flag unset
  ok   build_service_request refuses fail-closed when LS tokens unset
  ok   refuses fire without cloud_config
  ok   refuses empty environmentId
  ok   discover --save writes cloud config
  ok   saved env-cloud-99
  ok   fire succeeds
  ok   CreateConversation passed pro + environmentId
  ok   ledger updated
  ok   status reads seat state
  ok   archive marks archived=true
  ok   init-queue creates dispatch/agy-cloud-queue
  ok   enqueue refuses host path leak
  ok   enqueue refuses hidden config dir leak
  ok   same-role prompt cache prefix byte-identical up to SEAT_MARKER
  ok   enqueue pushes manifest+prompt
  ok   ledger logs via=agy-cloud-queue
  ok   queue-status lists pending job-rev-4240
  ok   ci-runner enqueue succeeds with probe/ci-4271 ref
  ok   load_prompt_or_payload extracts cloud_dispatch.render nested content and inline Bus nonce
  ok   enqueue --payload --dry-run succeeds with probe/rev-4299-<nonce8>
  ok   load_prompt_or_payload preserves flat content + bus-nonce line fallback
  ok   load_prompt_or_payload preserves messages.text fallback
  ok   enqueue --payload refuses empty nested content
  ok   enqueue --payload refuses non-dict event/data/message
  ok   enqueue --payload refuses empty json object
  ok   enqueue --payload refuses non-dict ccr
  ok   enqueue --payload refuses non-list events/messages
agy_cloud_dispatch self-test: 31 checks, 0 failed

=== last 60 lines of selftests/merge-train.log
  ok   fail closed: the head's job unreadable is a Stop (rc 2), never an empty list
  ok   a hang the PR makes (job timed_out, its reached step cancelled) is RED under classify --pr, step and timeout INTRODUCED
  ok   a cancelled step inside a failed job is INTRODUCED
  ok   null: a timeout on a step the diff cannot reach is inherited (GREEN, introduced rc 0)
  ok   a timeout under an unread scope counts: the timeout and the step INTRODUCED
  ok   a re-run at one head that went red: the latest run (highest id) is read, its red INTRODUCED
  ok   a re-run at one head that went green reads clean at no job read
  ok   a head job still running (a hang before its timeout) is WAIT under classify --pr (rc 3), never GREEN
  ok   null: a head with no instrument-self-tests run (the prelude skipped it) is GREEN
  ok   fail closed: the head's job concluded cancelled is a Stop (rc 2), never a clean read
  ok   fail closed: the head's job concluded startup_failure is a Stop (rc 2), never a clean read
  ok   fail closed: a red head job with no red step is a Stop (rc 2), never a clean read
  ok   P690: a skip at verdict v whose head has since moved (the #3386 shape) is admitted at v
  ok   P690 null: the same skip with the head unchanged stays ALREADY
  ok   P690 null: an unreadable live head holds as before (a failed read is never a moved head)
  ok   P690 null: a record with no head keeps today's hold, and the live head is not read
  ok   P690 null: a new verdict is admitted, and a pending entry still held, whatever the head
  ok   P690: the skipped head is a HeadRed's own, else the entry's recarry head, else none
  ok   P690: Train.skip records the stopped head in the live train's QUEUE_SEEN record
  ok   P690 null: add at v with the head unchanged is ALREADY, rc 0, nothing spooled
  ok   P690: add at v after the head moved passes the hold to admit_add, whose carry says yes: ADDED
  ok   P690: a content-changing move is refused by admit_add's carry rule (ADD REFUSED carry)
  ok   P690: Train.live_head is None when the head read is not a sha (a failed read is never a head)
  ok   P690 null: Train.live_head returns a sha head as read
  ok   P690: a seen_mark carrying no head drops the record's earlier head (no stale head outlives its skip)
  ok   P690 null: a seen_mark carrying a head records it
  ok   dd8248c8: the #3661 shape -- one side removes a module name, the other adds a read -- is a collision
  ok   dd8248c8 null: the hotfix's text (the read through the owner module) is no collision
  ok   dd8248c8 null: an undefined name already in a parent is that parent's, not the merge's
  ok   dd8248c8: builtins, module dunders, a `global` assigned in a function, a class or def name, an import and a later module assignment are bound; a name only read is not
  ok   dd8248c8: a star import reads as nothing undefined; a text that does not compile is None
  ok   dd8248c8: a merge that stops compiling while both sides compile is `<syntax>`
  ok   dd8248c8: Train.undefined_collisions reads only .py files both sides changed, at the merge and each side
  ok   dd8248c8: the merge-tree grade runs the detector and reads its finding red, beside a green policy_lint
  ok   dd8248c8 null: the same grade over a merge text with no collision is green
  ok   BLAST: #1 (lines 2 and 8) breaks #2 and #3, each breaks #1, #4 none; the ledgermerge driver resolves #5 x #6, so that pair is soft, never hard
  ok   BLAST order: inside one tier #4 (blast 0), #2, #3 (1 each, arrival), #1 (2) last
  ok   BLAST tier fence: a priority #1 and a critical-path #1 drain first, whatever their blast
  ok   BLAST batch tip: #1 conflicts with the tip #4+#2+#3 and is the next batch; a priority #1 first leaves #2 and #3 out instead
  ok   BLAST queue_take: a spool drained between batches lands as the blast batches, after the batch still to run (null: no blast read is the one batch of arrival order)
  ok   BLAST null: heads sharing no file drain in the order and the one batch of no blast read
  ok   BLAST unread: a failed read is None and logged, arrival order inside each tier
  ok   BLAST states: #1's first key term counts #2/#3 ready or near (`merge` at the live head), never open or `blocked` (0, 1, 2 over three verdict sets)
  ok   BLAST near carry: a `merge` verdict at an older head is near only when review_carry.classify answers CARRY; REVIEW, a raise or no verdict ref is open
  ok   BLAST base: a head conflicting with the base is no candidate and soft to #7, never hard; a record PR is no candidate; both keep (inf,)
  ok   BLAST base batch: a priority entry conflicting with the base stays first in the first batch
  ok   BLAST key: hard over ready/near, then hard, then soft, then more dependents first
  ok   BLAST onto: a failing merge-tree exit raises, whatever it prints; exit 1 is the conflict
roster_lib: WARNING: origin/main carries roster changes origin/handoff/audit-r11-roster has not merged; merge main into it
roster_lib: WARNING: origin/main carries roster changes origin/handoff/audit-r11-roster has not merged; merge main into it
roster_lib: WARNING: origin/main carries roster changes origin/handoff/audit-r11-roster has not merged; merge main into it
  ok   BLAST replay: #1 re-merges the watched #3 once, its verdict lost, in either order; the blast order lands #2 first
  ok   BLAST replay null: no PR shares a file, so the blast order is the realized one, counts equal
  ok   BLAST replay subject: blast_replay reads topic_grammar's merge-subject grammar, shared with round_metrics; a variant owner pattern matching no subject leaves no PR move (null: the replay cases)
  ok     mutant blast-fence (fence): the fence case goes red
  ok     mutant blast-fence (drop): the order case goes red
  ok     mutant blast-base (walk_all): the base-batch case goes red
  ok     mutant blast-hard (put): the blast case goes red
  ok     mutant blast-tip (put): the batch case goes red
merge_train self-test: 952 checks, 0 failed

=== last 60 lines of selftests/carry-check-and-the.log
tee: /opt/hpo/runner-temp/ca-self-test.txt: No such file or directory
carry_audit: --pr 'PR3425' is not a pull request number: spell it #<N>
carry_audit: --pr 'pr#3425' is not a pull request number: spell it #<N>
carry_audit self-test: 462 checks, 0 failed

=== last 60 lines of selftests/ci-prelude.log
tee: /opt/hpo/runner-temp/prelude-self-test.txt: No such file or directory
prelude self-test: 168 checks, 0 failed

=== last 60 lines of selftests/ci-shards.log
tee: /opt/hpo/runner-temp/shards-self-test.txt: No such file or directory
  ok   run.sh's run lines, a comment and `$@` named by none
  ok   the tree's run.sh names features.py, stress.py and the setup render
  ok   the tree's run_always lines include harness_headers.py
  ok   timings drop a failed run, a stub, a NaN and a zero; span sums stand for their script
  ok   an untimed script is priced at the upper quartile, never dropped
  ok   count: clamped below
  ok   count: ceil(seconds / target)
  ok   count: clamped above
  ok   a full plan is a partition of every script
  ok   a full plan's count is the estimate's
  ok   the two longest scripts land in different shards
  ok   every payload reader shares the writer's shard
  ok   a scoped plan still assigns every script, sized by the selection
  ok   route: the plan's lines for a shard of it
  ok   route refuses a shard of another count
  ok   route refuses a shard past n
  ok   route refuses a malformed shard
  ok   route refuses no plan
  ok   route refuses a script mapped past n
  ok   route refuses an empty shard
  ok   route refuses a non-test key
  ok   #3902: every file naming the fast job is routed in READERS, and every READERS file names it
  ok   #3902: is_fast reads the unsharded job, a shard and their caller-prefixed names, and nothing else
  ok   #3902: owed_fast owes every shard of the one listed count, else the unsharded name
  ok   #3902: run.sh's routing over a 2-shard plan runs every script once across the shards, an unnamed one in shard 1
  ok   #3902: ... and over a 3-shard plan, each shard exactly its own
  ok   #3902: run.sh with no shard runs every script (the unsharded job; null control)
  ok   #3902: run.sh refuses a shard its plan does not hold, and runs nothing
shards self-test: 28 checks, 0 failed

=== last 60 lines of selftests/gantt-and-verdict-audit.log
tee: /opt/hpo/runner-temp/sweep-gantt-self-test.txt: No such file or directory
sweep_gantt self-test: 25 checks, 0 failed

=== last 60 lines of selftests/survivor-list.log
tee: /opt/hpo/runner-temp/survivor-list-self-test.txt: No such file or directory
ok   two diff-mode survivors are both read
ok   a verdict naming one of two is refused, naming the other
ok   a verdict naming both passes
ok   null control: another blocked class with the same evidence passes
ok   null control: a merge verdict passes
ok   a key is a whole token: :12 does not list :120
ok   a key is a whole token: tools/setup.py:3 does not list setup.py:3
ok   spec mode: a named survivor is read, NULL is not
ok   mutation_table: LIVES read, a triaged-equivalent site and a kill are not
ok   --pin-killed: an UNPINNED ... -- lives line is read
ok   evidence with no driver output counts nothing
UNLISTED custom_components/x/a.py:40
a mutation-vacuous verdict names 1 of the 2 survivor(s) its evidence reports; list every one (fix-review.md step 1)
ok   check reads nested evidence and returns rc 1
ok   check returns rc 0 once every survivor is listed
survivor_list: unreadable: no evidence directory /tmp/tmpv9lurwlq/none
ok   check returns rc 2 for a missing evidence directory
ok   tools/audit/seat/mutant_run.py still prints 'print(f"SURVIVED {rel}:{n} {op}  {new}"'
ok   tools/audit/seat/mutant_run.py still prints '("SURVIVED " if rc == 0 else "KILLED ") + m["name"]'
ok   tests/mutation_table.py still prints 'mark = "LIVES" if verdict == "LIVES"'
ok   tests/mutation_table.py still prints 'print(f"  {mark} {mut[\'file\']}:{mut[\'line\']} {mut[\'kind\']}{note}")'
ok   tests/mutation_table.py still prints '"  [triaged equivalent]"'
ok   tests/mutation_table.py still prints 'def survivor_sites(run: str | None) -> list[str]:'
survivor_list self-test: 20 checks, 0 failed

=== last 60 lines of selftests/ci-probe-instrument.log
tee: /opt/hpo/runner-temp/ci-probe-self-test.txt: No such file or directory
ci_probe self-test: 55 checks, 0 failed

=== last 60 lines of selftests/ci-predictor.log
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
ci_predict self-test: 0 failed

=== last 60 lines of selftests/prepr.log
/root/ci-logs/selftests/prepr.sh: line 1: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory

=== last 60 lines of selftests/open-pr.log
/root/ci-logs/selftests/open-pr.sh: line 2: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory

=== last 60 lines of selftests/pr-args.log
/root/ci-logs/selftests/pr-args.sh: line 2: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory

=== last 60 lines of selftests/beatd.log
/root/ci-logs/selftests/beatd.sh: line 2: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory

=== last 60 lines of selftests/update-pr.log
/root/ci-logs/selftests/update-pr.sh: line 2: /opt/hpo/runner-temp/bg/lib.sh: No such file or directory

=== last 60 lines of selftests/selftest-scope.log
  ok   settle_gaps: a settle whose failure is swallowed is refused
  ok   settle_gaps: a settle only in a traced (gated) step is refused
  ok   settle_gaps: a settle only in launch, which starts traced steps, is refused
  ok   union_record: recording one step over an entry holding reads the trace lacks keeps them
  ok   union_record: a step not re-measured is kept, a step the workflow no longer gates is not
  ok   union_record: with no committed table the measurement is the entry
  ok   prune_entries: a named read leaves, nothing else does
  ok   prune_entries: a read the entry does not hold is reported, not ignored
  ok   prune: an unknown drop or step is refused (rc 1), naming it, the table byte-identical
  ok   prune: a root with no readable table is refused (rc 1), naming it, and writes none
  ok   prune: a held drop writes the table, less exactly that read
  ok   scratch clone: a modified file is laid over, a deleted one gone, a new one staged (one the seat staged already too), an ignored one left behind
  ok   scratch clone: a link replaced by a file is that file, not a write through the link; a new link stays a link; origin's URL is the seat's
  ok   scratch clone: the seat's merge driver is not configured there (set in the seat's: the control)
  ok   scratch clone: HEAD and origin/main are the seat's, in a repository of its own
  ok   scratch clone at a commit: that commit's tree, nothing of the working tree laid over it
  ok   trace_events: a path the trace does not decorate resolves against the tree the steps ran in
  ok   absorb: a read main measured and the table lacks is added, and named
  ok   absorb: a read that names nothing at this head is not carried (a deleted file, an untracked directory, an ignored probe)
  ok   absorb: a step recorded under another run text is not this step's measurement
  ok   absorb: a gated step the table has no entry for takes main's; an id no step gates takes none
  ok   absorb: a table that holds every read adds nothing (null control)
  ok   grows: the absorbed table covers the live one, its run_sha moves included (null control)
  ok   grows: a file collapsed into its directory's `D/**` is still covered
  ok   grows: a dropped file, a dropped flag and a dropped step are each named
  ok   absorb: a committed read stays, whatever it names (only `prune` drops one)
  ok   absorb: a read the written table compacts away (a probe its listed directory answers for, a file its `D/**` covers) is not added (the 47301135812 phantom)
  ok   touched_steps: a changed script a step's command names is that step's, a waiter's through its launcher line; a file a step only recorded, and a path that merely ends or starts like one, is none's
  ok   touched_steps: a step with no entry, or recorded under another run text, is touched by any diff
  ok   drift over a part of the job: the traced step's miss is refused, the untraced steps are neither UNMEASURED nor EXTRA (whole-job drift over the same measurement names both: the control)
  ok   precheck: a diff changing no gated step's own script traces nothing (rc 0, null control)
  ok   precheck: with no strace the touched step is named and the check skips (rc 3)
  ok   precheck: a base git cannot diff is a usage error (rc 2)
  ok   precheck: a step whose script gained a read the table lacks is refused, naming the read and the record command (rc=1); the table is left as it was
  ok   precheck: a table that lost a read the step still makes is refused (the base's table held it)
  ok   precheck: a read the merge base's own trace makes too is main's drift, a note and no refusal (rc 0); with the branch's own read beside it the line is the branch's (rc 1)
  ok   precheck: the merge base is traced once for all the head's refusals, not once for each of them
  ok   precheck: a read a step made before it exited non-zero is still refused (rc 1)
  ok   precheck: a trace strace left empty measured less than the step read: refused, naming it (the merge base's empty trace excuses nothing)
  ok   precheck: after `record --step a` the same diff passes
  ok   precheck: a touched step that exits non-zero under the tracer with no read refused is unmeasured, a skip (rc 3) naming it, never a pass (the working tree's uncommitted script ran)
  ok   precheck: the merge base's trace runs beside the head's, both trees' steps meeting at a rendezvous (met ['rendezvous.met.0c372ed55caaa2d02f2309d6476d55783bed3c76', 'rendezvous.met.184cf07be572a83dad49fe37f2f48e8110d11315']; null control: the head's step traced alone meets nobody, [])
  ok   precheck: a head trace that raises ("the head's trace stops") leaves the merge base's trace ended, never running on past precheck (ended: True)
  ok   precheck: under the real tracer the step's new read is refused the same
  ok   the bot: main's drift step is red on an unrecorded read, `absorb` of that run's artifact adds exactly it, and the drift step is green after
  ok   the bot: a green run's artifact writes nothing (the table is not rewritten)
  ok   absorb: a STALE step a source measured, with no new read, remains and is named; nothing written
  ok   the bot: an artifact that does not parse is refused (rc 1), the table left as it was
  ok   absorb --out writes another file and leaves the table
  ok   the bot's step: drift over a run with an unrecorded read is a note, not a red: it passes with ABSORB OWED, keeps the absorbed table for the commit and in the job summary, and leaves the checkout's table as it was
  ok   the bot's step: drift over a table that already holds every read passes with no ABSORB OWED and keeps no table (null control)
  ok   the bot's step: drift stays red on a planted STALE step absorb adds no read to, and keeps no table
  ok   the bot's step: drift stays red on an EMPTY trace beside an absorbable read: absorb is not tried, no ABSORB OWED, no table kept
  ok   the bot's step: drift stays red on a wiring gap beside an absorbable read: absorb is not tried, no ABSORB OWED, no table kept
  ok   the bot's step: drift stays red on an UNMEASURED step beside an absorbable read: the absorbed table is kept, the refusal it still makes is named
  ok   the bot's step: drift is the only absorber, and the absorbed table is kept on a push wherever the drift step wrote one
  ok   the committed table names no landed retired path (160 retired; named: [])
  ok   the live job parses (144 steps) and its gating is consistent
  ok   the live job settles the index in an untraced step before its first traced one
selftest_scope self-test: 185 checks, 0 failed

=== last 60 lines of selftests/selftest-scope-mutants.log
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7fa3d589ca90>: it's not found as __main__._fold_worker
== touched_steps passes over a changed script: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f8a1d7a8b40>: it's not found as __main__._fold_worker
== touched_steps takes any path a script name contains or ends: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7fbf16520a90>: it's not found as __main__._fold_worker
== touched_steps forgets what a waiter launcher starts: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f47e8720b40>: it's not found as __main__._fold_worker
== touched_steps passes over a step recorded under another run text: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f2da1d44b40>: it's not found as __main__._fold_worker
== precheck grades no drift: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f4d03224a90>: it's not found as __main__._fold_worker
== precheck charges the branch main's own drift: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f4ad809c9e0>: it's not found as __main__._fold_worker
== precheck traces the merge base once for each refusal: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f459d0f0a90>: it's not found as __main__._fold_worker
== base_drift excuses a refusal the base does not draw: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f3084310a90>: it's not found as __main__._fold_worker
== base_trace traces the head again: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f5555b10a90>: it's not found as __main__._fold_worker
== base_trace grades the base against the head's table: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f4bf1a14a90>: it's not found as __main__._fold_worker
== precheck leaves the merge base's trace running when the head's raises: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f3d6cb68a90>: it's not found as __main__._fold_worker
== the scratch clone lays the working tree over a named commit: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f92a2f44a90>: it's not found as __main__._fold_worker
== precheck passes a step that failed under the tracer: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7fab59224a90>: it's not found as __main__._fold_worker
== precheck skips over a refusal when a step failed: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f4f46cd0a90>: it's not found as __main__._fold_worker
== precheck drops a broken trace: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f42e2170a90>: it's not found as __main__._fold_worker
== precheck runs on with no strace: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7fd3d0570a90>: it's not found as __main__._fold_worker
== precheck traces when nothing is touched: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7fc90e82ca90>: it's not found as __main__._fold_worker
== a partial drift names the untraced steps: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f0a2149ca90>: it's not found as __main__._fold_worker
== a partial drift names an extra entry: self-test rc 1
   AttributeError: module '__main__' has no attribute '_fold_worker'
   _pickle.PicklingError: Can't pickle <function _fold_worker at 0x7f5ee11d4a90>: it's not found as __main__._fold_worker
SELFTEST-SCOPE MUTANTS: every mutant refused

=== last 60 lines of runsh.log (gate, rc=0)
ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only b07ba1e0a4ec9f2f5f6b398eb8a05caa9e338e85
       6s  python3 tests/closure.py selftest
    1197s  python3 tests/features.py
     591s  python3 tests/features_plan.py
      52s  python3 tests/features_surface.py
      29s  python3 tests/features_inputs.py
      16s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1204s  python3 tests/entities.py
      16s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     231s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      37s  python3 tests/config_flow_steps.py
      72s  python3 tests/cycle_lane.py
      26s  python3 tests/structure.py
      26s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      10s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     120s  python3 tests/finite_boundary.py
       9s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     418s  python3 tests/env_drift.py --all b07ba1e0a4ec9f2f5f6b398eb8a05caa9e338e85
      74s  python3 tests/arch_score_head.py
      57s  python3 tests/validate.py
      82s  python3 tests/edge.py
     100s  python3 tests/backtest.py
     292s  python3 tests/boost_drift_replay.py
     269s  python3 tests/optimality.py
       2s  python3 tests/plan_view.py
     130s  node tests/card.mjs
       7s  node tests/card_drift.mjs b07ba1e0a4ec9f2f5f6b398eb8a05caa9e338e85
     637s  python3 tests/stress.py
     164s  python3 tests/harness_headers.py
    4464s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

38 TEST SCRIPT(S) PASSED; 4 SCOPED OUT AND NOT RUN
(see the NOT RUN block above -- this is not a full gate)
rc=0
TOKENS input_tokens=204 output_tokens=33335 cache_creation_input_tokens=120940 cache_read_input_tokens=5647006 turns=101
METER started=2026-12-16T07:23:55Z finished=2026-12-16T08:41:15Z wall_s=4640 logs_bytes=22960729 model=claude-haiku-5-5
