# RESULT: ciproxy-brc-820242c6-rest

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

python3 -I tools/audit/fold_ledger.py check rc=0 (1 s, logs/000.log)
wave-script: Restore the check source from the base commit rc=0 (0 s, logs/001.log)
wave-script: Drive the wave script's branching rc=0 (6 s, logs/002.log)
wave-script: Refuse two readers of one concept that disagree rc=0 (45 s, logs/003.log)
wave-script: Show the agreement lane refusing each shape it exists to refuse rc=0 (1 s, logs/004.log)
wave-script: Check the bug-class register against the rounds in the tree rc=0 (2 s, logs/005.log)
node tools/policy/policy_lint.mjs rc=0 (103 s, logs/006.log)
node tools/policy/brief_lint.mjs rc=0 (151 s, logs/007.log)
python3 tests/closure.py no-copies rc=0 (17 s, logs/008.log)
python3 tests/env_drift.py --claims-only rc=0 (0 s, logs/009.log)
python3 tests/structure.py rc=1 (68 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (159 s, logs/011.log)
self-test launch rc=0 (0 s, logs/012.log)
self-test policy-lint-mutants rc=0 (523 s, logs/013.log)
self-test fragment-check rc=0 (1 s, logs/014.log)
self-test lane-skip-decision rc=0 (0 s, logs/015.log)
self-test probe-bridge rc=0 (0 s, logs/016.log)
self-test plan-public rc=0 (1 s, logs/017.log)
self-test toolchain rc=0 (1 s, logs/018.log)
self-test round-metrics rc=0 (128 s, logs/019.log)
self-test token-ledger rc=0 (42 s, logs/020.log)
self-test session-yield rc=0 (13 s, logs/021.log)
self-test plant-recall rc=0 (4 s, logs/022.log)
self-test owner-only-launcher rc=0 (83 s, logs/023.log)
self-test corpus-mirror rc=0 (185 s, logs/024.log)
self-test owner-only-channel rc=0 (185 s, logs/025.log)
self-test early-red-replay rc=0 (1 s, logs/026.log)
self-test loop-ledger rc=0 (68 s, logs/027.log)
self-test field-coverage rc=0 (41 s, logs/028.log)
self-test comment-poster rc=0 (0 s, logs/029.log)
self-test push-script-decisions rc=0 (3 s, logs/030.log)
self-test app-push rc=0 (75 s, logs/031.log)
self-test app-approval rc=0 (56 s, logs/032.log)
self-test merge-main-bot rc=0 (1 s, logs/033.log)
self-test figure-block rc=0 (0 s, logs/034.log)
self-test dependency-graph-census rc=0 (0 s, logs/035.log)
self-test app-verdict-poster rc=0 (17 s, logs/036.log)
self-test verdict-bus rc=0 (272 s, logs/037.log)
self-test budget-raise-gate rc=0 (14 s, logs/038.log)
self-test machinery-ratchet rc=0 (12 s, logs/039.log)
self-test codeql-leg-scope rc=0 (0 s, logs/040.log)
self-test merge-fast-path rc=0 (0 s, logs/041.log)
self-test p3-move-ledger-and rc=0 (0 s, logs/042.log)
self-test temp-or-machine-path rc=1 (2 s, logs/043.log)
self-test bare-array-expansion rc=0 (3 s, logs/044.log)
self-test push-names-the-host rc=0 (63 s, logs/045.log)
self-test orchestrator-tick rc=0 (7 s, logs/046.log)
self-test selftest-wiring rc=0 (96 s, logs/047.log)
self-test review-strength-enumerator rc=0 (12 s, logs/048.log)
self-test critical-path-and-flow rc=0 (3 s, logs/049.log)
self-test dora-keys rc=0 (4 s, logs/050.log)
self-test governance-cost rc=0 (6 s, logs/051.log)
self-test body-patch rc=0 (62 s, logs/052.log)
self-test regret-oracle rc=0 (86 s, logs/053.log)
self-test self-tests-outside-seat rc=0 (936 s, logs/054.log)
self-test cloud-dispatcher rc=0 (26 s, logs/055.log)
self-test cloud-relay rc=0 (316 s, logs/056.log)
self-test obligations-ledger rc=0 (5 s, logs/057.log)
self-test post-merge-record-line rc=0 (0 s, logs/058.log)
self-test post-merge-bookkeeping rc=0 (8 s, logs/059.log)
self-test roster-queue-runner rc=0 (5 s, logs/060.log)
self-test topic-grammar rc=0 (0 s, logs/061.log)
self-test mutant-driver rc=0 (48 s, logs/062.log)
self-test handover-prompt rc=0 (0 s, logs/063.log)
self-test pr-merger rc=0 (44 s, logs/064.log)
self-test moved-path-reader rc=0 (0 s, logs/065.log)
self-test plan-page rc=0 (1 s, logs/066.log)
self-test open-driver rc=0 (2 s, logs/067.log)
self-test ref-pruner rc=0 (2 s, logs/068.log)
self-test round-closeout rc=0 (2 s, logs/069.log)
self-test record-row-generator rc=0 (1 s, logs/070.log)
self-test review-packet rc=0 (7 s, logs/071.log)
self-test review-carry rc=0 (7 s, logs/072.log)
self-test roster-editor rc=0 (42 s, logs/073.log)
self-test roster-library rc=0 (5 s, logs/074.log)
self-test roster-sync-reconciler rc=0 (3 s, logs/075.log)
self-test seat-venv-recipe rc=0 (1 s, logs/076.log)
self-test gh-call-log-shim rc=0 (10 s, logs/077.log)
self-test state-doc-writer rc=0 (19 s, logs/078.log)
self-test outside-contract rc=0 (7 s, logs/079.log)
self-test tick-loop rc=0 (123 s, logs/080.log)
self-test beat-job-rows rc=0 (119 s, logs/081.log)
self-test selftest-absorb rc=0 (6 s, logs/082.log)
self-test hooks-setup rc=0 (233 s, logs/083.log)
self-test agy-local-ports rc=0 (5 s, logs/084.log)
self-test throwaway-git-helper rc=0 (1 s, logs/085.log)
self-test merge-train rc=0 (134 s, logs/086.log)
self-test batch-build rc=0 (16 s, logs/087.log)
self-test carry-check-and-the rc=0 (1 s, logs/088.log)
self-test pin-rule rc=0 (0 s, logs/089.log)
self-test ci-prelude rc=0 (1 s, logs/090.log)
self-test ci-shards rc=1 (0 s, logs/091.log)
self-test gantt-and-verdict-audit rc=0 (48 s, logs/092.log)
self-test survivor-list rc=0 (0 s, logs/093.log)
self-test mutant-router rc=0 (0 s, logs/094.log)
self-test ci-probe-instrument rc=0 (4 s, logs/095.log)
self-test ci-predictor rc=0 (588 s, logs/096.log)
self-test prepr rc=0 (500 s, logs/097.log)
self-test open-pr rc=0 (0 s, logs/098.log)
self-test pr-args rc=0 (0 s, logs/099.log)
self-test beatd rc=0 (0 s, logs/100.log)
self-test update-pr rc=0 (0 s, logs/101.log)
self-test dev-controls rc=0 (0 s, logs/102.log)
self-test seat-controls rc=0 (5 s, logs/103.log)
self-test mutant-driver-anchors rc=0 (3 s, logs/104.log)
self-test selftest-scope rc=0 (18 s, logs/105.log)
self-test selftest-scope-mutants rc=0 (174 s, logs/106.log)
self-test unread rc=0 (0 s, logs/107.log)
wave-script rc=0 (5 of 5 steps)
instrument self-tests rc=1 (96 of 96 steps)

    FAIL recorded_at 1c4141bbcb26 is not an ancestor of origin/main;
    the numbers cannot be traced to a tree anyone can check out.
    Re-record with tests/structure.py --record, which stamps the
    merge base -- a branch SHA is not on main yet (#361).
    the last lines:
    |   ok   class_excess_loc 14041 <= 14041
    |   ok   const_modules_over_50 4 <= 4
    |   ok   coordinator_attrs 101 <= 101
    |   ok   coordinator_module_reach 9 <= 9
    |   ok   coordinator_multiassigned_attrs 70 <= 70
    |   ok   coordinator_private_reach 0 <= 0
    |   ok   dead_class_constants 4 <= 4
    |   ok   dead_methods 0 <= 0
    |   ok   dead_nested_functions 0 <= 0
    |   ok   dead_top_level_symbols 0 <= 0
    |   ok   duplication_copies 0 <= 0
    |   ok   functions_cc_over_15 23 <= 23
    |   ok   functions_cc_over_25 5 <= 5
    |   ok   import_cycle_modules 0 <= 0
    |   ok   in_function_copies 0 <= 0
    |   ok   inherited_excess_loc 747 <= 747
    |   ok   max_cc 44 <= 44
    |   ok   max_class_loc 5458 <= 5458
    |   ok   max_method_loc 333 <= 333
    |   ok   methods_over_150 8 <= 8
    |   ok   methods_over_200 4 <= 4
    |   ok   module_excess_loc 16700 <= 16700
    |   ok   name_kept_members 33 <= 33
    |   ok   seam_cut_total 306 <= 306
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | 1 STRUCTURE BUDGET(S) BREACHED
    | Three responses, all of them deliberate: pay for the lines
    | elsewhere; re-record because the tree genuinely improved; or, for
    | a genuine new production FEATURE, RAISE the budget because the
    | capability is worth the structure it costs. Paying is the first
    | question; a raise is for when the honest answer is that you
    | cannot. A raise needs the repository OWNER'S EXPLICIT CONFIRMATION
    | before the branch is pushed -- stop and ask, do not push and
    | explain.
    | A budget may only be re-recorded deliberately, on a clean tree,
    | with the reason in the COMMIT -- never to make a failure go away.
    | --record refuses any row that moves the wrong way unless you pass
    | --allow-regression="<reason>", and that reason belongs in the commit
    | message: main's history keeps it and never a pull-request body.
    the last lines:
    |   ok   --check passes a clean commit, rc 0 (null control)
    |   ok   --check refuses a machine path a commit adds to the ledger, rc 1
    |   ok   --check refuses a stale allow entry, rc 1
    |   ok   an allow entry excuses only its own file
    |   ok   an allow entry that matches nothing is reported stale
    |   ok   refused: an env default to /tmp with a fixed name
    |   ok   refused: $TMPDIR with a fixed name
    |   ok   refused: a variable holding /private/tmp
    |   ok   refused: os.path.join over /tmp
    |   ok   refused: tempfile.gettempdir() plus a fixed name
    |   ok   refused: os.path.join over gettempdir()
    |   ok   refused: a concatenation
    |   ok   refused: $$ elsewhere on the line
    |   ok   refused: $$ in a comment
    |   ok   refused: the lease name with a suffix concatenated
    |   ok   refused: ~ outside the cloud checkout
    |   ok   refused: pathlib's / over Path("/tmp")
    |   ok   refused: an f-string under /tmp
    |   ok   refused: os.environ["TMPDIR"] plus a fixed name
    |   ok   refused: pathlib's / over gettempdir()
    |   ok   refused: a hook command in settings.json
    |   ok   an env default with a per-process name passes
    |   ok   a bare $TMPDIR handed to mktemp passes
    |   ok   a list of temp roots passes
    |   ok   prose naming /tmp passes
    |   ok   a TMPDIR fallback to the bare root passes
    |   ok   refused: a fixed name after a `?? '/tmp'` fallback
    |   ok   the cloud worktree root passes
    |   ok   a ledger reason citing a seat scratch driver is refused
    |   ok   a ledger reason citing a /private/tmp probe is refused
    |   ok   a ledger reason citing a fixed /tmp name is refused
    |   ok   a ledger reason citing a seat dir without a root is refused
    |   ok   a ledger reason citing a tracked path passes (null control)
    |   ok   a ledger line main already carries is not charged to the diff (stock)
    |   ok   the same line under another ledger file is still stock (a re-key moves it)
    | tmp_paths self-test: 65 checks, 0 failed
    | REFUSE tests/guard_pins.py:13900: [tmp] fake_pp = os.pathsep.join(["/tmp/fake_tests", "/tmp/fake_tests/hastub"])
    | REFUSE tests/guard_pins.py:13906: [tmp] and "/tmp/fake_tests" in parts_set
    | REFUSE tests/guard_pins.py:13907: [tmp] and "/tmp/fake_tests/hastub" in parts_set
    | tmp_paths: 3 refused, 0 stale allow entries at HEAD, ledger lines added since 5f85c2f1743f
    FAIL #3902: every file naming the fast job is routed in READERS, and every READERS file names it: got ([], ['tests/features.py']), want ([], [])
    ok   #3902: is_fast reads the unsharded job, a shard and their caller-prefixed names, and nothing else
    ok   #3902: owed_fast owes every shard of the one listed count, else the unsharded name
    ok   #3902: run.sh's routing over a 2-shard plan runs every script once across the shards, an unnamed one in shard 1
    the last lines:
    |   ok   run.sh's run lines, a comment and `$@` named by none
    |   ok   the tree's run.sh names features.py, stress.py and the setup render
    |   ok   the tree's run_always lines include harness_headers.py
    |   ok   timings drop a failed run, a stub, a NaN and a zero; span sums stand for their script
    |   ok   an untimed script is priced at the upper quartile, never dropped
    |   ok   count: clamped below
    |   ok   count: ceil(seconds / target)
    |   ok   count: clamped above
    |   ok   a full plan is a partition of every script
    |   ok   a full plan's count is the estimate's
    |   ok   the two longest scripts land in different shards
    |   ok   every payload reader shares the writer's shard
    |   ok   a scoped plan still assigns every script, sized by the selection
    |   ok   route: the plan's lines for a shard of it
    |   ok   route refuses a shard of another count
    |   ok   route refuses a shard past n
    |   ok   route refuses a malformed shard
    |   ok   route refuses no plan
    |   ok   route refuses a script mapped past n
    |   ok   route refuses an empty shard
    |   ok   route refuses a non-test key
    |   FAIL #3902: every file naming the fast job is routed in READERS, and every READERS file names it: got ([], ['tests/features.py']), want ([], [])
    |   ok   #3902: is_fast reads the unsharded job, a shard and their caller-prefixed names, and nothing else
    |   ok   #3902: owed_fast owes every shard of the one listed count, else the unsharded name
    |   ok   #3902: run.sh's routing over a 2-shard plan runs every script once across the shards, an unnamed one in shard 1
    |   ok   #3902: ... and over a 3-shard plan, each shard exactly its own
    |   ok   #3902: run.sh with no shard runs every script (the unsharded job; null control)
    |   ok   #3902: run.sh refuses a shard its plan does not hold, and runs nothing
    | shards self-test: 28 checks, 1 failed
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: python3 tests/structure.py rc=1: FAIL recorded_at 1c4141bbcb26 is not an ancestor of origin/main;
REASON: self-test temp-or-machine-path rc=1: tmp_paths: 3 refused, 0 stale allow entries at HEAD, ledger lines added since 5f85c2f1743f
REASON: self-test ci-shards rc=1: FAIL #3902: every file naming the fast job is routed in READERS, and every READERS file names it: got ([], ['tests/features.py']), want ([], [])
VERDICT: INCOMPLETE
