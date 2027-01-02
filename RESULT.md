Fix review: merge bf6174c322caed347adb53ae2b6be7e3712b3f13
Seat: eabb8ac389c6

# review-r13-ci-time-all (base 496db1b2b4; merges cleanly into main 307d9a2dff; nothing ran on GitHub)

**The blocking question: no.** I found no change that reaches main with a test left out that ran before, or with a red read as green. The block of the last review (a failed fetch read as "no such file") is closed.
- **Failed fetch:** 13 git commands with the host silent, a fetch killed by signal 9 and a torn record: the job ends red each time a file was needed. The raised cap the last review got past `pr-contract` (rc 0) now gives rc 2; `closure-scope`'s own step text gives rc 128 and no key. Null controls green.
- **Product, test, deleted, renamed, unnamed file:** the same scripts selected at base and head; the last three give the full run.
- **Two self-test jobs:** 6000 random selections, half of them with planted times (NaN, negative, infinite, missing): no step lost or doubled. Cancelled, missing or running half: never clean. An unknown step name runs every step. A rerun of one half is read by its latest job (read in the code, not run).
- **Bot commit on an older branch:** its table has no times, so one job runs every step.
- **Self-tests:** merge_train 1019, review_packet 176, selftest_scope 207, gate 183, prelude 185, budget_raise_gate 365, closure 192: 0 failed. Scope mutants all refused; 7 of my 8 guard mutants red.
- **`prepr.sh --self-test`, whole:** 637 passed, 0 failed. **`entities.py`:** 1 of 3538 red, the template row, red on the base too (1 of 3533). Cause: `D16.md` over its token cap; main fixed it in 7ed87f5640, and the lint that row runs gives rc 0 on this head joined with main. The row itself was not rerun there.

**The median: fair.** My replay of 27 long pull-request runs: 72.9 to 54.4 min; 57.4 with weaker savings; resampled saving 12 to 30 %. The split self-tests carry most (66.0 without them), then the five lighter checkouts (60.5), then coverage (58.7). All three savings are assumed, not measured on GitHub.

**Owner approval needed:** `.github/workflows/` ci, governance, pr-contract, tests (.yml); `tools/ci/` gate.py, prelude.py, selftest_scope.py, selftest_scope_mutants.sh, selftest_step.sh; `tests/` closure.py, derive_closures.sh, mutation_table.py; `tools/policy/budget_raise_gate.py`.

- Note: harness: a guard that missed only killed fetches would pass its check in `entities.py`; the guard itself catches them. Carry: dismissed: the live step was shown red
- Note: harness: `halves` does not ask whether the workflow has the second job; a branch with the timed table and the old workflow would lose half its self-tests. Carry: dismissed: table and workflow land together, and `entities.py` refuses a missing second job
- Note: harness: a fetch that fails once and then succeeds still reddens the job. Carry: dismissed: errs to red, a rerun clears it
Docs: none: CI and developer tools only | none | none
