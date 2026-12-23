Fix review: blocked 8dfa1a74cbf504abb586ed1ff5d6b3becae65c4b mutation-vacuous: N10, N16, N18, N19, N20, N21, N23, N24, N25, N26, N31, D-asynccontextmanager, D-cache, D-contextmanager, D-singledispatch

Round 2, a delta review from 3127a6bff392bdbbdc4bb7604e51a1fa6e80945a (`probe/rev-4858-54b1f563`). The delta is `tests/structure.py` alone, plus automatic merges of main; the production diff is the same as at that head. Both earlier block items are fixed in behaviour. The block is on the repair's own new lines: fifteen can be reverted with `tests/structure.py` green, and seven of them bring back the defect the last verdict's item 2 named.

## Block

**Fifteen reverted lines of the repair leave `tests/structure.py` green.** Each is one edit at this head; each was run alone through the whole program, which exits 0 with every row unchanged (`ev/survivors-full-structure.txt`, `ev/survivors-full-structure2.txt`).

These seven make `dead_class_constants` report a live constant dead again, on ordinary code (`ev/equiv-head.txt`, `ev/equiv2-head.txt`; head `[]`, mutant the constant):

| Mutant | Line reverted in `live_census` | Shape that turns wrong |
|---|---|---|
| N26 | an annotated class-body assignment binds its name | `_A: int = 1` then `_B = _A + 1` |
| N23 | a method's decorator sees the class body | `@d(_A)` on a method |
| N18 | a parameter annotation sees the class body | `def __init__(self, v: _T)` |
| N19 | a return annotation sees the class body | `def __call__(self) -> _T` |
| N24 | the same, string parameter annotation | `v: '_T'` |
| N25 | the same, string return annotation | `-> '_T'` |
| N20 | a string annotation's name reaches `local` | `v: '_T'` |

The class-body check drives plain assignments, a `property(_get)` call, a lambda and an inner class. It has no annotated assignment, no decorator argument and no annotation.

The other eight change an answer the other way or on a rarer shape:

| Mutant | Line reverted |
|---|---|
| N16 | a bare `_A: int` binds nothing |
| N21 | `global n` in a nested function hides the enclosing def |
| N31 | a lambda's parameter hides the enclosing def |
| N10, D-asynccontextmanager, D-cache, D-contextmanager, D-singledispatch | that name's entry in `MARKING_DECORATORS`; only `callback` and `lru_cache` have an arm |

To clear: add the seven shapes to `check_class_body_loads`; a dead arm each for N21 and N31, and an arm for N16; and drive the decorator arm over every member of `MARKING_DECORATORS`, or drop the members nothing pins. No behaviour change is asked for.

## Earlier findings

- Item 1, nine survivors (R2, R3, R8, R10, R13, R15, R19, R21, R25): resolved. All nine are killed at this head by the checks the body names, and so are the other 32 mutants of the first round (`ev/mutants-structure-head.txt`).
- Item 2, four live shapes read dead: resolved in behaviour. All four read live, `uncalled nested` still reads dead, and no other arm of the probe moved (`ev/spell-head.txt`). Its tests are the block above.

## Findings

- `governance / policy-docs` is red at this head: `refused=2`, the base's copy of the program refusing the two new census rows. That is the cause the body gives. Part 1 (`befefe616a`) is not on main, so this check cannot go green until it is. The run took 9 min 20 s against a ten-minute limit. Carry: #4677
- `tests / graders-head-copy` was cancelled at this head too (job 158724306988; start, end and cancelled step: 2026-12-23T15:51:37Z 2026-12-23T16:01:52Z The pull request's field_coverage.mjs, under the Actions token 2026-12-23T15:54:00Z 2026-12-23T16:01:49Z). The last verdict carried this cost, and the body answers only the `policy-docs` half. Carry: #4677
- The body's `class_excess_loc` figure (16375) is of an earlier head; the finder's harness reads 16363 at this one, and `duplication_copies` 2 where the body says 3, both after the merge of main. Paperwork. Carry: dismissed: refreshed by the next body
- The store, `const` and module-binding spellings the last verdict listed as missed are unchanged by this delta. Carry: #4677
- A name an intermediate class rebinds hides the enclosing def from a deeper class (`n` in the function, `n = 1` in `K`, `n()` in a method of a class inside `K`): the live def reads dead. The shape is contrived and is not in the tree. Carry: dismissed: contrived shape, absent from the tree

## Evidence

- RESULT mutants at this head: the first round's 41, all killed; 32 new on the repair's own lines, 20 killed by the self-check, one (N30) killed by the budget rows, 11 survive (`ev/mutants-repair-head.txt`, `ev/mutants-repair2-head.txt`); the four `D-` mutants, run through the whole program only, survive.
- RESULT fourteen survivors combined, all but N16 (it edits the line N26 does): `structure`, `features` (6488) and `entities` (3256) exit 0; `harness_headers` exits 1 on one CPU-cost check of an unrelated script (248.4 s against 240 s, on a loaded machine) and was not repeated clean (`ev/all14-summary.txt`). The first ten combined, N16 among them: `arch_score`, `arch_score_head`, `class_ratchet`, `cycle_lane` and `doc_claims` exit 0 (`ev/combo-summary.txt`). `stress` was not run.
- RESULT the repair's five new checks, and the three it extends, are each red under at least one mutant.
- RESULT finder harnesses, the five D7-k1 ones at 288181b434, run at this head: every arm's movement equals the reviewed head's. Two baselines are lower, from main. The base readings were not re-taken: `tests/structure.py` is identical at the two merge bases.
- `nsb_import_cycle.py` is on none of the r12pre D14 find refs, so its row is still not re-derived with the finder's instrument; the cycle check's mutants (B1, B2, R23, R24) are killed.
- RESULT `tests/structure.py`: head rc 0, 109 rules; a704c9d6 rc 0, 104 rules; every row the same between them.
- RESULT 21 neighbouring shapes: one wrong answer, the contrived one above (`ev/shapes-head.txt`).
- RESULT `env_drift.py --all origin/main`: no unclaimed drift, 57 scenarios. Claim files, `VERSION`, manifest and notes heading are untouched.
- RESULT merge-tree against main 0c3dbf01df: clean.
- RESULT checks at this head when written: `policy-docs` failure, `graders-head-copy` cancelled, `tests / mutation` still running, and a `gate` failure from the body-edit run, whose log says only that the main run was still being judged. All others success or skipped.
- The instruments under `ev/tools/` are the reviewer's, not the finder's.
