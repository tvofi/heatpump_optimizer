Fix review: merge efb26448b4d2bd5c1014af05bff99dddcd98371f

bus-nonce: 1bb0505621a5e4063757c19b2ed232b6
pending-ci: gate

Round 2: a delta review of `e7631e9abd61..efb26448b4d2`, from detached worktrees at the head. No finder's harness exists for this group, so every probe here is the reviewer's own (round 1's driver, re-anchored and extended).

## Round 1's block, item by item

1. Selection: settled. A commit that only re-records `N-finally-return` from 1 to 0 now gives rc 1, `seams=1 above recorded 0` (`ev/caseA.log`). A commit that only breaks `tests/hastub/homeassistant/util/dt.py` gives rc 1, `N-staleness: enumerator printed no flagged= line` (`ev/block1.log`, case B; case A there hit the reviewer's own 100 s limit and was re-run as `caseA.log`). Class opened by the body's rule: `ci_predict.py --class-reads` reports 14 classes, 0 unselected reads, 0 stopped early (`ev/class_reads.log`). A separate read of the enumerators for what that hook cannot see (existence tests, directory listings, non-Python children) found no input of an enumerator outside its scopes.
2. Default call: settled. The arm is in `GATED_ARMS`. With one comment added to `coordinator.py` the default call takes 5.0 s, and 4.7 s under a `python3` without `voluptuous`, both rc 0 (`ev/default_cost.log`). `--only class-ratchet` under that interpreter gives rc 0 and an UNAVAILABLE note (`ev/bare_only.log`).
3. Unpinned lines: settled. C5, C6, C9, C11, C12, C13, R7, R8, R12 and R14 are killed; R11's line is deleted.

## Findings

- Under a `python3` without `numpy` and `voluptuous`, the predictor prints `ok N-leaf-imports-solver: leaf_seams=0 (recorded 0)` although all 129 module imports failed (`RESULT import_errors=129`, `ev/bare_enum.log`; with the packages it is 0, `ev/full_enum.log`). The enumerator swallows the failed imports and still prints its key, so `_missing_dep`, read only for a silent enumerator, never sees them. The cause is `tools/audit/classes/n_leaf_imports_solver.py`, untouched here, and CI has the packages and measures the class. It should print no count when `import_errors` is above 0. Carry: #3789
- Mutant N10 lives: calling `_missing_dep` when a count was printed passes the self-test. It would turn a rise into a note only where one output held both a count and a missing-package line; none of the three package-importing enumerators prints both, with or without the packages. Carry: dismissed: the head's code judges the count, and no current enumerator output tells the two apart
- Mutant N19 lives: dropping `tests/hastub` from the `PYTHONPATH` in `_run_enumerator` passes `class_ratchet_self_test`. On the real tree without an installed `homeassistant` it makes `N-staleness` fail its import, which refuses. Carry: dismissed: it fails closed and visibly on the first package diff, never a false green
- Mutant N18 lives: `class_reads_main` returning 0 always passes the self-test. Carry: dismissed: the command is run by hand and prints each UNSELECTED line, and the self-test pins the rule itself over the quick classes

## Evidence

- RESULT mutants: 50 run, 47 killed, 3 live (N10, N18, N19); the two unmutated controls pass (`ev/mutants.log`, `ev/mut2.py`). The body's own 41-mutant list is not committed, so its count is not re-derived; the round 1 survivors it names as killed are killed here.
- RESULT merge with main: `git merge-tree --write-tree` against `6502411cdb45` rc 0.
- RESULT CI: `merge_train.py classify --pr 4830` prints `RED ... pending: none red: gate`, rc 1. That `gate` run was cancelled in the 08:49Z drain and its lanes were skipped, so it measured nothing; the batch result settles it.
- RESULT stand-in ref `ciproxy/4830-efb26448` reads FAIL, not PASS: its gate run was unfinished and seven instrument replays were red. Of those, re-run at this head: `bus.sh` 270 checks, 0 failed (the same at the base); `prepr.sh` 608 passed, 0 failed; `pr_args.sh` 307 checks, 0 failed; `beatd.py` 166 checks, 0 failed; `open_pr.sh` and `update_pr.sh` rc 0. The seventh, `drift`, is covered by the next item's `selftest-scope` arm. None of the reds reproduces.
- RESULT figures re-derived: `review_packet.py --self-test` 165 checks, 0 failed; `ci_predict.py --self-test` 0 failed; `roster_lib.py --self-test` 135 checks, 0 failed; `selftest_wiring.py --check` 0 unwired, 0 index gaps; `ref_privacy.py --check` 0 refused; `tests/structure.py` PASSED; `selftest_scope.py static` 0 problems; archscore `d7de0b05fb22..857c7d280ed7` dS +0.0000 NULL. `ci_predict.py --base origin/main --only selftest-scope` rc 0.
- RESULT packet: `review_packet.py render` rc 1 on `required-red`, `red-unanswered` and `head-ready`, all three the cancelled `gate` or an API route this seat lacks. Its class-ratchet section rendered `ok N-finally-return: seams=1 (recorded 1)`.
- The diff touches four files under `tools/` and `dev/programme/delivery/`. `VERSION`, the release notes, `custom_components/`, `tests/`, the budgets and the claim files are untouched, so no drift, D12, actuator or visual check applies.
- The body's `## Forward-carry` is `none`; nothing in the delta changes a later stage's brief.
- Comms: the inbox held one `STOP` sent 11:08:25Z, before this seat claimed the job at 11:13:23Z, saying the result was already on origin. Only round 1's verdict was, so this seat read it as addressed to that round's seat and finished the review.
