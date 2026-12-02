Fix review: merge 35a56468b779ec2a5a7aba8b562080bfd96488a5

bus-nonce: 53b7c1bff1366aec2281d59594ffe4d5

## Round

First round (review scope full; no --reviewed-head).

## Evidence

- RESULT head=35a56468b779ec2a5a7aba8b562080bfd96488a5, matches the PR's live head; merge base 95e30c6d40eca1cbfee7b30fc9dc1cf6340cc5fc. Role contracts unchanged between that base and origin/main.
- RESULT classify: `GREEN 35a56468b779ec2a5a7aba8b562080bfd96488a5 pending: none red: none` (exit 0), read again just before the verdict. The packet's `tests / nightly-status` failure is not one of the `owed-reds` set, so it needs no answer.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 with no conflict (ev/merge-tree.txt).
- RESULT mutation: I ran 9 mutants on tests/finite_boundary.py with my own driver (ev/mutant_driver.py), and all 9 were KILLED (ev/mutants.txt). Six are from the PR's table (clause-c, clause-d-back, multiplicity, repair-allowance, multiset-exclusion, zipped-tuple). Three are my own: own-cell-not-excluded, paired-own-only (clause c drops the sibling-marker pairing) and clause-a-weak (clause a reduced to a terminal-# test). Each failed on the check that its clause or rule names.
- RESULT production mutant: I deleted `order_free: str = ""` from store.Domain. finite_boundary.py then exits 1 with `AttributeError: 'Domain' object has no attribute 'order_free'`, as the body says.
- RESULT figures: I re-ran `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` at the base and the head (ev/finite_boundary-*.log). Base: ALL 123 checks passed. Head: ALL 127 passed. domain_cell_spent is 86/86, domain_cell_fields 208/208, domain_whole_fields 78/78, domain_whole_unused 0/0, domain_cell_refused 0/0 and domain_refused 0/0. At the head, domain_order_free_flat=15 and domain_order_free_refused=0. The ORDER_FREE_COST lines (ring 0, dropped whole 2, copy 1, repair 0, unmarked 2, peaks 0, mispaired 1, unzipped 2) and the 15 ORDER_FREE_ALONE verdicts (7 by (c), 8 admitted) match the body exactly.
- RESULT null control: no order_free marker is in store.DOMAINS at the head (refused=0), and every RESULT domain_* line present at the base is unchanged at the head.
- RESULT class: the body names its enumeration rule: every non-alias, non-whole declaration ending `/#` with one `#`. The arm prints that enumeration (15 lists), and each one carries its own admission verdict. This part writes no marker, so no seam is left undispositioned.
- RESULT versions/claims: the three-dot diff leaves VERSION, the manifest, RELEASE_NOTES.md, tests/golden and both claim files untouched.
- RESULT architecture: the production delta is one defaulted NamedTuple field plus its docstring, and only the test sweep reads it. CI arch-score is green, and the body states dS +0.0000 NULL. Step 16 does not apply, because no actuator write path is touched.
- RESULT forward-carry: the body's three carries are routed, and carry_audit at the head reports 4 routed, 0 unrouted.
- RESULT finder's harness: the packet names no finder's harness. The instrument is the design's committed tests/finite_boundary.py Arm 6, and I ran it at both ends.
