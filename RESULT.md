# RESULT: ciproxy-g2g1-a5b49561-rest

head=a5b4956115a9a399e00bf0a157b2f22779569653
target=a5b4956115a9a399e00bf0a157b2f22779569653
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=b811721390a188de171cc045ac4ceb5e776e0a92

python3 -I tools/audit/fold_ledger.py check rc=0 (1 s, logs/000.log)
wave-script: Restore the check source from the base commit rc=0 (0 s, logs/001.log)
wave-script: Drive the wave script's branching rc=0 (5 s, logs/002.log)
wave-script: Refuse two readers of one concept that disagree rc=0 (37 s, logs/003.log)
wave-script: Show the agreement lane refusing each shape it exists to refuse rc=0 (1 s, logs/004.log)
wave-script: Check the bug-class register against the rounds in the tree rc=0 (2 s, logs/005.log)
node tools/policy/policy_lint.mjs rc=0 (92 s, logs/006.log)
node tools/policy/brief_lint.mjs rc=0 (164 s, logs/007.log)
python3 tests/closure.py no-copies rc=0 (17 s, logs/008.log)
python3 tests/env_drift.py --claims-only rc=0 (0 s, logs/009.log)
python3 tests/structure.py rc=2 (63 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (117 s, logs/011.log)
self-test launch rc=0 (0 s, logs/012.log)
self-test policy-lint-mutants rc=0 (410 s, logs/013.log)
self-test fragment-check rc=0 (0 s, logs/014.log)
self-test lane-skip-decision rc=0 (0 s, logs/015.log)
self-test probe-bridge rc=0 (0 s, logs/016.log)
self-test plan-public rc=0 (1 s, logs/017.log)
self-test toolchain rc=0 (1 s, logs/018.log)
self-test round-metrics rc=0 (95 s, logs/019.log)
self-test token-ledger rc=0 (38 s, logs/020.log)
self-test session-yield rc=0 (11 s, logs/021.log)
self-test plant-recall rc=0 (4 s, logs/022.log)
self-test owner-only-launcher rc=0 (79 s, logs/023.log)
self-test corpus-mirror rc=0 (137 s, logs/024.log)
self-test owner-only-channel rc=0 (138 s, logs/025.log)
self-test early-red-replay rc=0 (1 s, logs/026.log)
self-test loop-ledger rc=0 (50 s, logs/027.log)
self-test field-coverage rc=0 (24 s, logs/028.log)
self-test comment-poster rc=0 (0 s, logs/029.log)
self-test push-script-decisions rc=0 (2 s, logs/030.log)
self-test app-push rc=0 (67 s, logs/031.log)
self-test app-approval rc=0 (48 s, logs/032.log)
self-test merge-main-bot rc=0 (1 s, logs/033.log)
self-test figure-block rc=0 (0 s, logs/034.log)
self-test dependency-graph-census rc=0 (0 s, logs/035.log)
self-test app-verdict-poster rc=0 (15 s, logs/036.log)
self-test verdict-bus rc=0 (220 s, logs/037.log)
self-test budget-raise-gate rc=0 (11 s, logs/038.log)
self-test machinery-ratchet rc=0 (9 s, logs/039.log)
self-test codeql-leg-scope rc=0 (0 s, logs/040.log)
self-test merge-fast-path rc=0 (0 s, logs/041.log)
self-test p3-move-ledger-and rc=0 (0 s, logs/042.log)
self-test temp-or-machine-path rc=0 (1 s, logs/043.log)
self-test bare-array-expansion rc=0 (2 s, logs/044.log)
self-test push-names-the-host rc=0 (25 s, logs/045.log)
self-test orchestrator-tick rc=0 (5 s, logs/046.log)
self-test selftest-wiring rc=0 (80 s, logs/047.log)
self-test review-strength-enumerator rc=0 (8 s, logs/048.log)
self-test critical-path-and-flow rc=0 (2 s, logs/049.log)
self-test dora-keys rc=0 (3 s, logs/050.log)
self-test governance-cost rc=0 (4 s, logs/051.log)
self-test body-patch rc=0 (46 s, logs/052.log)
self-test regret-oracle rc=0 (45 s, logs/053.log)
self-test self-tests-outside-seat rc=0 (708 s, logs/054.log)
self-test cloud-dispatcher rc=0 (21 s, logs/055.log)
self-test cloud-relay rc=0 (269 s, logs/056.log)
self-test obligations-ledger rc=0 (4 s, logs/057.log)
self-test post-merge-record-line rc=0 (0 s, logs/058.log)
self-test post-merge-bookkeeping rc=0 (6 s, logs/059.log)
self-test roster-queue-runner rc=0 (3 s, logs/060.log)
self-test topic-grammar rc=0 (0 s, logs/061.log)
self-test mutant-driver rc=0 (39 s, logs/062.log)
self-test handover-prompt rc=0 (0 s, logs/063.log)
self-test pr-merger rc=0 (29 s, logs/064.log)
self-test moved-path-reader rc=0 (0 s, logs/065.log)
self-test plan-page rc=0 (1 s, logs/066.log)
self-test open-driver rc=0 (2 s, logs/067.log)
self-test ref-pruner rc=0 (2 s, logs/068.log)
self-test round-closeout rc=0 (1 s, logs/069.log)
self-test record-row-generator rc=0 (0 s, logs/070.log)
self-test review-packet rc=0 (5 s, logs/071.log)
self-test review-carry rc=0 (5 s, logs/072.log)
self-test roster-editor rc=0 (33 s, logs/073.log)
self-test roster-library rc=0 (4 s, logs/074.log)
self-test roster-sync-reconciler rc=0 (2 s, logs/075.log)
self-test seat-venv-recipe rc=0 (1 s, logs/076.log)
self-test gh-call-log-shim rc=0 (10 s, logs/077.log)
self-test state-doc-writer rc=0 (17 s, logs/078.log)
self-test outside-contract rc=0 (7 s, logs/079.log)
self-test tick-loop rc=0 (120 s, logs/080.log)
self-test beat-job-rows rc=0 (81 s, logs/081.log)
self-test selftest-absorb rc=0 (4 s, logs/082.log)
self-test hooks-setup rc=0 (167 s, logs/083.log)
self-test agy-local-ports rc=0 (3 s, logs/084.log)
self-test throwaway-git-helper rc=0 (0 s, logs/085.log)
self-test merge-train rc=0 (102 s, logs/086.log)
self-test batch-build rc=0 (12 s, logs/087.log)
self-test carry-check-and-the rc=0 (1 s, logs/088.log)
self-test pin-rule rc=0 (0 s, logs/089.log)
self-test ci-prelude rc=0 (0 s, logs/090.log)
self-test ci-shards rc=0 (0 s, logs/091.log)
self-test gantt-and-verdict-audit rc=0 (35 s, logs/092.log)
self-test survivor-list rc=0 (0 s, logs/093.log)
self-test mutant-router rc=0 (0 s, logs/094.log)
self-test ci-probe-instrument rc=0 (3 s, logs/095.log)
self-test ci-predictor rc=0 (449 s, logs/096.log)
self-test prepr rc=0 (825 s, logs/097.log)
self-test open-pr rc=0 (0 s, logs/098.log)
self-test pr-args rc=0 (0 s, logs/099.log)
self-test beatd rc=0 (0 s, logs/100.log)
self-test update-pr rc=0 (0 s, logs/101.log)
self-test dev-controls rc=0 (0 s, logs/102.log)
self-test seat-controls rc=0 (4 s, logs/103.log)
self-test mutant-driver-anchors rc=0 (2 s, logs/104.log)
self-test selftest-scope rc=0 (15 s, logs/105.log)
self-test selftest-scope-mutants rc=0 (139 s, logs/106.log)
self-test unread rc=0 (0 s, logs/107.log)
wave-script rc=0 (5 of 5 steps)
instrument self-tests rc=0 (96 of 96 steps)

    the last lines:
    |   ok   dead_nested_functions 0 <= 0
    |   ok   dead_top_level_symbols 0 <= 0
    |   ok   duplication_copies 0 <= 0
    |   ok   functions_cc_over_15 23 <= 23
    |   ok   functions_cc_over_25 6 <= 6
    |   ok   import_cycle_modules 0 <= 0
    |   ok   in_function_copies 0 <= 0
    |   ok   inherited_excess_loc 756 <= 756
    |   ok   max_cc 44 <= 44
    |   ok   max_class_loc 5460 <= 5460
    |   ok   max_method_loc 333 <= 333
    |   ok   methods_over_150 9 <= 9
    |   ok   methods_over_200 4 <= 4
    |   gain module_excess_loc 17903 (budget 17904, -1; not yet recorded -- see below)
    |   ok   name_kept_members 33 <= 33
    |   ok   seam_cut_total 306 <= 306
    |   ok   unloaded_package_imports 0 <= 0
    | 
    | ########## 2 metric(s) IMPROVED and not yet recorded ##########
    |   metric                                 budget     measured      delta
    |   class_excess_loc                        14728        14725         -3  BETTER (lower is better)
    |   module_excess_loc                       17904        17903         -1  BETTER (lower is better)
    | 
    |   You made the tree better here, so write it down. The ratchet only
    |   guards numbers that are recorded: for everything in the gap between
    |   a budget and a better tree the gate is not loose, it is ABSENT, and
    |   the improvement can be given back without anything failing (#350).
    |   This belongs in the PR that earned it -- that is the only PR that can
    |   say what moved and why.
    | 
    |   Run this, and commit the result with this change:
    | 
    |       python3 tests/structure.py --record
    | 
    |   Then say in the COMMIT message which rows moved and why -- the
    |   history of main keeps a commit message, never a PR body.
    | 
    | 2 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED
    | Nothing here is a violation. Run the command above, commit the
    | table with this change, and say in the commit which rows moved.
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: python3 tests/structure.py rc=2: table with this change, and say in the commit which rows moved.
VERDICT: INCOMPLETE
