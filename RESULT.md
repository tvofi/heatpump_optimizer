batch=988c80f81bb79dd1df5284aba8596b125f4f68d1
tree=bc37cda2c8ece20efe69c5b8412f3401aac15042
base=a19c1343a92f5416c3eb996dfde7bcd195866e54
part=e
MODE: FULL -- every step runs (a gate file changed: .github/workflows/governance.yml, tools/ci/selftest_closures.json); selected 135 of 135 gated steps
NOT RUN: checkout, setup-node (replaced by the worktree and local tools); strace, drift, and the two upload steps (push-only: SELFTEST_TRACE empty); regret-oracle-python (setup-python replaced by the local python 3.14)

Sweep (parts e and i together, workflow order), one line per step run:
scope rc=0 seconds=0
strace skipped (if false)
launch rc=0 seconds=0
1 policy-lint-mutants rc=0 seconds=230
2 fragment-check rc=0 seconds=1
3 lane-skip-decision rc=0 seconds=0
4 probe-bridge rc=0 seconds=0
5 plan-public rc=0 seconds=1
6 outside-intake rc=0 seconds=13
7 bottleneck-alert rc=0 seconds=0
8 scorecard rc=0 seconds=4
9 toolchain rc=0 seconds=2
10 replay_draws rc=0 seconds=0
11 round-metrics rc=0 seconds=69
12 token-ledger rc=0 seconds=2
13 session-yield rc=0 seconds=4
14 plant-recall rc=0 seconds=4
15 finder-overlap rc=0 seconds=2
16 owner-only-launcher rc=0 seconds=79
17 corpus-mirror rc=0 seconds=147
18 leak-detectors rc=0 seconds=2
19 owner-only-channel rc=0 seconds=114
20 loop-ledger rc=0 seconds=34
21 field-coverage rc=0 seconds=17
22 day-chart rc=0 seconds=0
23 comment-poster rc=0 seconds=0
24 record-predicate-sweep rc=0 seconds=0
25 push-script-decisions rc=0 seconds=2
26 app-push rc=0 seconds=59
27 app-approval rc=0 seconds=44
28 merge-main-bot rc=0 seconds=1
29 superseded-run-canceller rc=0 seconds=1
30 figure-block rc=0 seconds=0
31 dependabot-merge-decision rc=0 seconds=0
32 dependency-graph-census rc=0 seconds=0
33 app-verdict-poster rc=0 seconds=5
34 verdict-bus rc=1 seconds=162
35 budget-raise-gate rc=0 seconds=5
36 machinery-ratchet rc=0 seconds=9
37 codeql-leg-scope rc=0 seconds=0
38 merge-fast-path rc=0 seconds=0
39 p3-move-ledger-and rc=0 seconds=0
40 temp-or-machine-path rc=0 seconds=1
41 bare-array-expansion rc=0 seconds=2
42 push-names-the-host rc=0 seconds=16
43 sweep-template rc=0 seconds=0
44 orchestrator-tick rc=0 seconds=5
45 selftest-wiring rc=0 seconds=0
46 review-strength-enumerator rc=0 seconds=8
47 critical-path-and-flow rc=0 seconds=1
48 body-patch rc=0 seconds=37
49 regret-oracle rc=0 seconds=45
50 self-tests-outside-seat rc=0 seconds=625
51 ci-watcher rc=0 seconds=3
52 cloud-dispatcher rc=0 seconds=17
53 cloud-relay rc=0 seconds=282
54 obligations-ledger rc=0 seconds=4
55 post-merge-record-line rc=0 seconds=0
56 post-merge-bookkeeping rc=0 seconds=6
57 roster-queue-runner rc=0 seconds=4
58 owed-line-reader rc=0 seconds=0
59 topic-grammar rc=0 seconds=0
60 detached-launcher rc=0 seconds=0
61 delivery-row-writer rc=0 seconds=0
62 failure-log-reader rc=0 seconds=1
63 features-block rc=0 seconds=0
64 mutant-driver rc=0 seconds=39
65 handoff-push rc=0 seconds=3
66 handover-prompt rc=0 seconds=0
67 pr-merger rc=0 seconds=28
68 moved-path-reader rc=0 seconds=0
69 plan-table rc=0 seconds=0
70 gantt-drift rc=0 seconds=0
71 plan-page rc=0 seconds=1
72 dispatch-cap rc=0 seconds=0
73 ci-priority rc=0 seconds=0
74 open-driver rc=0 seconds=2
75 seat-gen rc=0 seconds=8
76 proof-watcher rc=0 seconds=0
77 ref-pruner rc=0 seconds=3
78 round-closeout rc=0 seconds=2
79 programme-pulse rc=0 seconds=2
80 record-row-generator rc=0 seconds=1
81 gh-read-run rc=0 seconds=0
82 resume-renderer rc=0 seconds=0
83 review-packet rc=1 seconds=6
84 review-carry rc=0 seconds=6
85 roster-editor rc=0 seconds=33
86 roster-ops-mutation-harness rc=0 seconds=5
87 stamp-round-close-mutation rc=0 seconds=1
88 ledger-mutation-harness rc=0 seconds=3
89 mandate-guard-mutation-harness rc=0 seconds=0
90 roster-library rc=0 seconds=8
91 roster-sync-reconciler rc=0 seconds=2
92 twin-run-reader rc=0 seconds=0
93 seat-venv-recipe rc=0 seconds=1
94 gh-call-log-shim rc=0 seconds=11
95 cloud-setup-profile rc=0 seconds=1
96 state-doc-writer rc=0 seconds=17
97 outside-contract rc=0 seconds=7
98 tick-loop rc=0 seconds=121
99 heartbeat-andon rc=0 seconds=2
100 beat-job-rows rc=0 seconds=77
101 selftest-absorb rc=0 seconds=5
102 hooks-setup rc=0 seconds=189
103 offline-spy rc=0 seconds=1
104 agy-local-ports rc=0 seconds=3
105 throwaway-git-helper rc=0 seconds=1
106 merge-train rc=0 seconds=98
107 head-readiness rc=0 seconds=0
108 carry-check-and-the rc=0 seconds=1
109 train-launcher rc=0 seconds=9
110 figure-check rc=0 seconds=0
111 figure-census rc=0 seconds=0
112 pin-rule rc=0 seconds=0
113 github-rest-client rc=0 seconds=0
114 ci-prelude rc=0 seconds=1
115 ci-shards rc=0 seconds=1
116 gate-predicate rc=0 seconds=0
117 gate-sweep rc=0 seconds=0
118 code-scanning-alert-lister rc=0 seconds=0
119 ruleset-cut-over-instrument rc=0 seconds=0
120 sweep-driver rc=0 seconds=0
121 gantt-and-verdict-audit rc=0 seconds=30
122 survivor-list rc=0 seconds=0
123 mutant-router rc=0 seconds=0
124 ci-probe-instrument rc=0 seconds=3
125 code-scanning-wait rc=0 seconds=0
126 ci-predictor rc=1 seconds=216
127 local-alert-lister rc=0 seconds=0
128 alert-lister-mutants rc=0 seconds=1
129 prepr rc=2 seconds=0
130 open-pr rc=0 seconds=0
131 pr-args rc=0 seconds=0
132 beatd rc=0 seconds=0
133 update-pr rc=0 seconds=0
134 selftest-scope rc=0 seconds=15
135 selftest-scope-mutants rc=0 seconds=43
drift skipped (if false)
136 unread rc=0 seconds=0
steps run: 136 of 135 selected

Re-runs (each red alone on the batch tree, then once on plain BASE):
rerun batch verdict-bus rc=1 seconds=178
rerun base verdict-bus rc=0 seconds=192
rerun batch review-packet rc=1 seconds=8
rerun base review-packet rc=0 seconds=9
rerun batch ci-predictor rc=1 seconds=505
rerun base ci-predictor rc=1 seconds=234
rerun batch prepr rc=2 seconds=2459
rerun base prepr rc=2 seconds=926

Attribution. Batch-only reds (green on BASE): verdict-bus (packet renderer self-test: 1 FAIL) and review-packet (open_class_digest: 1 FAIL). Both exercise tools/audit/seat/review_packet.py; of the seven heads only PR #4830 changes that file (GitHub files API), so the batch drop candidate is #4830. This attribution is by file overlap, not by a bisect. Red on BASE as well (counts as failed): ci-predictor (4 FAIL lines, identical on BASE and batch) and prepr (inline_walk_line null control FAIL; batch 631 passed/1 failed, BASE 627 passed/1 failed). The batch's prepr.sh change comes from #4887; the BASE failure shows it is not batch-only. Not replayed, as stated in the MODE line: the workflow's checkout and setup-node, and push-only steps. The addendum seat_comms channel was not run: it executes CMD lines from a remote inbox, which I did not treat as authorised. Model id is withheld from this artifact by rule.

VERDICT: FAIL

--- verdict-bus rc=1 (sweep) FAIL lines:
  FAIL the packet renderer passes its self-test (each refusal signal, independence, byte identity)
--- verdict-bus last 60 lines:
error: src refspec verdict/7 does not match any
error: failed to push some refs to '<path>'
  ok   P833: packet REFUSE logs MINT-REFUSED to mint-events.jsonl
  ok   P847: dispatch logs MINTED and --nonce logs MINT-CONFIRMED to mint-events.jsonl
  ok   P837: dispatch with prior merge verdict != head appends carry-shadow.jsonl
  ok   P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases
  ok   P838: mechanical_block fails closed (rc 1) when --verdict-aliases fails
error: src refspec verdict/7 does not match any
error: failed to push some refs to '<path>'
  ok   dispatch takes one finder's harness, never two
  FAIL the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '<path>'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '<path>'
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
bus self-test: 271 checks, 1 failed

--- review-packet rc=1 (sweep) FAIL lines:
  FAIL open_class_digest: custom_components diff emits advisory shadow-pilot <=1200B, top 8, seam hit first
--- review-packet last 60 lines:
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
  ok   R2 read_check_runs: non-dict page raises Unavailable
  ok   review_packet read_check_runs paginates past 100 check-runs
  ok   N-vocabulary-drift: every VERDICT_SIGNALS entry is in VERDICT_CLASSES union keys(VERDICT_ALIASES)
  ok   open_class_digest null: non-custom_components diff emits nothing
  FAIL open_class_digest: custom_components diff emits advisory shadow-pilot <=1200B, top 8, seam hit first
  ok   open_class_digest: unmatched custom_components module falls back to top-8 by total/max/id
  ok   open_class_digest: huge multibyte entries still strictly <= 1200 UTF-8 bytes and valid UTF-8
  ok   build: non-cc clean packet omits advisory shadow-pilot; cc packet includes digest and summary deterministically
  ok   gather splats class_facts and writes neither of its keys itself
  ok   open_class_digest: every cap from 1 to 699 bytes holds, and one long enough drops whole rows
  ok   open_class_digest: a touched __init__.py is no seam hit
  ok   handoff null control 1 (non-prod diff) skips class_ratchet even when tree holds a seam
  ok   handoff null control 2 (clean prod diff) passes with summary and advisory shadow-pilot <=1200B
  ok   handoff positive control (planted +1 seam) refuses class-ratchet
  ok   handoff drop control prints ADVISORY class-ratchet and exits 0
  ok   handoff under a python3 without voluptuous prints ADVISORY class-ratchet and exits 0
  ok   gather helpers archive target head when HEAD != --head
  ok   class_facts carries the summary and the digest of the named head
review_packet self-test: 165 checks, 1 failed

--- ci-predictor rc=1 (sweep) FAIL lines:
  FAIL a grammar the base tip shares and registers, under a HEAD that only edits the lane, is predicted green (CI merges HEAD into the tip) (rc 1)
  FAIL a lane edit under a branch merge, main already past it, is predicted green (null control: CI's origin/main is the base) (rc 1)
  FAIL a comment in the lane is predicted green (null control) (rc 1)
  FAIL a head copy of the lane that exits 1 is predicted green (null control: CI runs the base's) (rc 1)
--- ci-predictor last 60 lines:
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
  ok   class-ratchet: domain: every tracked file the 19 quick enumerators open selects its class
  ok   class-ratchet: domain null: a read outside every scope, and a class the hook read nothing for, are named
  ok   class-ratchet: domain: the hook follows a child process given a PYTHONPATH of its own
  ok   class-ratchet: select: empty and non-py docs diffs select no class
  ok   class-ratchet: select: www JS is skipped under --no-card and selected without it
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
ci_predict self-test: 4 failed

--- prepr rc=2 (sweep) FAIL lines:
  FAIL inline_walk_line passes over a tree whose copies match the helper (null control) (got 1, wanted 0)
--- prepr last 60 lines:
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

631 passed, 1 failed

TOKENS input_tokens=246 output_tokens=76673 cache_creation_input_tokens=224800 cache_read_input_tokens=12810617 turns=123
METER started=2026-12-23T20:06:41Z finished=2026-12-23T22:18:32Z wall_s=7911 logs_bytes=1336758 model=withheld
