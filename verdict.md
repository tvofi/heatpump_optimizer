Fix review: merge 98ddf60ec422eb7100d02fcce94e377e9789df4d

Round 3, a delta review from 8dfa1a74cbf504abb586ed1ff5d6b3becae65c4b (`probe/pre-4858-8dfa1a74`), of the handoff head; the pull request's live head is still 8dfa1a74. The delta is one commit, 53 lines of `tests/structure.py`, all inside `r12_counter_self_check`: every other top-level statement of the file parses identically at the two heads (`ev/ast-compare.txt`), and no production file moves.

## Earlier findings

- The block, fifteen survivors (N10, N16, N18, N19, N20, N21, N23, N24, N25, N26, N31, D-asynccontextmanager, D-cache, D-contextmanager, D-singledispatch): resolved. Each now turns a named check red, and so does every other mutant of rounds 1 and 2 (`ev/mutants-all-head.txt`). N26 was also run through the whole program, which exits 1.
- `governance / policy-docs` red at 8dfa1a74: not resolved, and not this delta's to resolve. Part 1 (`befefe616a`) is still not on main. Carry: #4677
- `tests / graders-head-copy` cancelled at 8dfa1a74: unanswered in the body. Carry: #4677
- Body figures of an earlier head (`class_excess_loc`, `duplication_copies`): unchanged. Carry: dismissed: refreshed by the next body
- Store, `const` and module-binding spellings missed: unchanged. Carry: #4677
- A name an intermediate class rebinds: unchanged. Carry: dismissed: contrived shape, absent from the tree

## Findings

- Note: test-gap: one line behind the shapes this delta pins is still unpinned. Dropping a lambda's keyword-only defaults (P2c, `lambda *, v=n: v`) leaves the whole program green. The head's answer on the shape is right (`ev/shapes3-head.txt`). The line dates from the first build (34dbfaaa74), the delta does not touch it, and it was not one of the fifteen, so it does not block a delta review; the commit subject's "every load" is one arm too wide. One more arm beside "a lambda's default" closes it. Carry: #4677
- Note: test-gap: dropping `key` and `value` of a dict comprehension (P5b) passes the self-check, but the budget rows turn the program red. No arm names it. Carry: #4677
- Note: test-gap: a mechanical sweep of the five functions behind these checks (259 edits, self-check only) leaves 64 green (`ev/sweep.txt`). They were not triaged: some are equivalent, some are caught by the budget rows as P5b is, and none is a line this delta touches. The async arms of the class-body and nested-def branches are among the green ones. It is not a survivor count for this head. Carry: #4677

## Evidence

- RESULT mutants at this head, through `r12_counter_self_check()`: 77 of rounds 1 and 2, all killed; null control green.
- RESULT 35 new mutants on the walker lines behind the delta's arms: 33 killed, P2c and P5b not (`ev/mutants-arms-head.txt`); through the whole program P2c exits 0 with the rows unchanged, P5b exits 1 (`ev/full-program.txt`).
- RESULT `tests/structure.py`: rc 0 at both heads; the only output difference is 109 counting rules against 110.
- RESULT `VERSION`, manifest, notes heading and claim files untouched. Merge-tree against main ed93672c04: clean, the budget file resolved by its driver.
- RESULT `env_drift.py --all origin/main`: rc 0, no unclaimed drift, 57 scenarios.
- `tests/entities.py` was still running when this was published: 2840 ok lines so far, and every `FAIL` line read is a planted control of the script's own. It is not a completed run.
- Not run: the finder's five D7-k1 harnesses. They read counters whose code is identical at the two heads, so the last round's readings stand; that is an inference from the AST comparison, not a fresh run.
- No CI has run at this head: it is a handoff, with no check runs. The required checks are owed once it is the live head.
- An orchestrator STOP arrived during the run; the review was finished from the runs in hand.
- The instruments under `ev/tools/` are the reviewer's, not the finder's.
