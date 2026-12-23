Fix review: merge 6d9c9e71511efcb65b234f193fb652fd23cd5af4

First review, full scope, at the handoff (no pull request yet). Base a8912b4682. pending-ci: gate (no check run exists at this head; `tests/entities.py`, the one script the scoped gate selects, was not run here, and the body says the fixer's local run timed out).

## Checked

- Mutation proof, re-run (step 1): head exits 0 with 288 pins. Skip line deleted: rc 1, "a stamp commit ending in (#N) ... refused the window". `!rows.length` removed: rc 1, "did not trust the API row". A third mutant of mine, the stamp predicate removed: rc 1, three pins fail. No survivor. The diff adds no `.py` line.
- Finder's harness at both ends (step 2): `policy_lint.mjs --stats` over v10.4.9..62a4f29c3d. Base prints "Printing no histogram" and names #4291; head prints a histogram, 4 of 4 pull requests with a parsable verdict.
- The RCA's own window: production `fetchPullsBySha` over all 778 first-parent commits v10.0.0..a8912b4682 with live API answers (`ev/enum_window.mjs`, built by this reviewer). Base refuses at 62a4f29; head completes with 674 mapped. The full `--stats --since v10.0.0` run was not made.
- Class (step 6): of 57 stamp commits in that window, one ends in `(#N)` and none has an API row, so the skip drops no pull request there. `fetchPullsBySha` is the only caller of `confirmGapMerge` in `tools/`. One-seam class. No production path, so the D12 matrix is not reached.
- Null control (step 3): the three controls the body names are pinned and pass. The grammar registration is live: entry removed reads UNREGISTERED, regex drifted from `stamp.py`'s reads DEAD, both rc 1.
- Claims and versions (steps 4, 5): claims hygiene ok; no claim file, fixture, `VERSION`, manifest or notes heading touched. The drift comparison was not run: the diff reaches no fixture.
- P840: the deletion matches the ruling, the invariant sentence stays, and both mirrors are in sync (`rules_sync --check`). Its P843 precondition is in the tree: `mutation` in `prelude.py` UNITS, `require_mutation` in `merge_train.py` and `head_ready.py`. Policy: it merges only on the approving review of tvofi.
- Figures (steps 8, 14): re-derived 88/96 lines and 1437/1469 tokens, dS +0.0000, 10 non-merge `(#N)` subjects with 1 stamp, 1 script selected. The verdict-class counts I compared for windows A and B match the RCA files. No budget raised.
- Merged with main e24da1b7f0 (step 13): no conflict; policy_lint, agreement and the structure ratchet pass on the merged tree.

## Residuals

- Note: body: the status record and the body call P839 and P841 "in flight, not yet merged"; `handoff/r12-instr-prepr-simplify` (c65cadeeae) has since merged as #4825. The record is dated and pinned to a8912b4682, so it was right when measured. Carry: dismissed: snapshot dated at its own baseline, the merge is on the PR list
- Note: carry-missing: the P835 shadow watcher is recorded as absent and owed only in the new status file, while `RULINGS.md` says it was implemented in PR 2. Carry: #3656

RESULT mutants=3 killed=3 survivors=0
RESULT both-ends base=refused head=histogram
RESULT window commits=778 base=refused head=ok mapped=674
