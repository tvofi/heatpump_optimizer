Fix review: merge a530d0e78b485db15222da7dd40caa6dfe5dd862

bus-nonce: a0ca71f5f05a02af596fcfc4fe16c6ee
pending-ci: gate

## Round

This is the fourth round on #4030 (fda332325547, cf04917378, af4d03326d, a530d0e78b), so by fix-review.md a re-cut is owed from this round on. This is a delta review under the owner ruling of 11-09. Scope: `git diff af4d03326d a530d0e78b` (`ev/delta_af4d03_a530d0.diff`). It holds commits 9ce387db1c and f3ef3ea4cf, which change only dev/audit/harnesses/features_freeze.py and tests/entities.py. It has no main merge and no `custom_components/` change, so nothing widens the scope.

## Prior finding

The af4d03326d block (class-open: a class body's read of a name the class binds, read before the binding, is the module's) is resolved at this head. The prior reviewer's scripts were re-run unchanged at a530d0e78b (`ev/attack.py`, `ev/attack2.py`, `ev/attacks.log`). Results:
- The four class-body rows that differed at af4d03326d now match.
- attack2 prints `cases=5 differing=0`.
- attack prints `cases=9 differing=1`. The one remaining difference is the try/except row, which the prior verdict already recorded as its own wrong expectation.

## Evidence

- RESULT delta attacks on the new `_class_read` ordering rule (`ev/attack3.py`): `cases=16 differing=0`. The cases are:
  - Read before binding through a decorator, a default, a nested class base, a tuple target and an AnnAssign value.
  - `del` then read.
  - Bare annotation.
  - Lambda after binding.
  - Read after binding: not a copy, in the false-positive direction.
  - Import in the class.
  - A conditional or looped binding left as written.
  - Undecided reads aliased to another origin: not a copy, which checks that `written` forces the origin check.
  - The runtime truth of each case was checked with `exec` (`ev/attacks.log`).
- RESULT the freeze section of tests/entities.py at this head (lines 45667-46165, run by `ev/mut.py`): `checks=12 fail=0`. This includes the two new checks, `null control (copy, a class body's order)` and `census (a class body's order against CPython)` (7918 class-body reads).
- RESULT my mutants of the delta, each run through that section (`ev/mutants_key.txt`, `ev/mutants.log`): `mutants=10 survivors=0`. Each one reddens one or two of the two new checks. The mutants are:
  - `_class_read` bypassed.
  - `del` reset dropped.
  - Walrus ignored.
  - Annotations decided.
  - Defaults dropped from `_before_binding`.
  - `written` emptied.
  - A conditional binding counted as the class's.
  - `nonlocal` ignored.
  - The annotation-scope None dropped.
  - A bare annotation counted as a binding.
- RESULT merge-tree: `git merge-tree --write-tree origin/main a530d0e78b` exits 0, and the `LEDGER-MERGE: resolved tests/closures.json` driver ran (`ev/merge_tree.txt`).
- RESULT VERSION, the manifest version and RELEASE_NOTES.md are untouched in the three-dot name list.
- The class rule is decided by statement order. A residue class (a conditional or looped binding, a walrus, an annotation) is left undecided and compared as written. The docstring states this, and the census asserts how precisely each form is decided. The census also runs against CPython, so it covers the gap the prior verdict raised about symtable.
- CI: `merge_train.py classify ... --pr 4030` printed `WAIT a530d0e78b... pending: gate red: none` at every poll from 15:55 to 16:26 UTC (`ev/classify.log`), so the wait stopped after about 30 minutes. `gate` read failure in the packet's render-time digest, but classify reads it as pending and classify decides. The packet's `tests / nightly-status` red is not in the owed-reds set.
- Not re-derived: the body's figures quoted at earlier heads, and the fixer's mutant counts.

## Findings

- Note: record-label: dev/programme/delivery/4030.md labels this PR `R11-CARRY-TICK-OWED: carries`, though it is group R11-ARBITER-PLANT phase 2. Carried from the earlier verdicts and unchanged at this head. Carry: dismissed: the delivery record row is the orchestrator's to write at merge (delivery-status-tracking.md)
