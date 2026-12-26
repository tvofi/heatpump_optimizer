Fix review: merge 680ef8f6c0bbf4230edd09c480e871df2fccbee1
pending-ci: gate

This head is 86d9a8499b08efb7b3cfc73dfe4ddc58f277fd16 plus one commit that changes two register rows in tests/entities.py, the two the verdict `probe/pre-batch-g-86d9a849-local` blocked on. Nothing else differs.

- The `_probe_waits` row is gone from `_R10_COVERING_ALLOWED`; the function has no such lookup any more.
- The `_record_accuracy` row's second token is now the fold's own condition, `pending is not None and pending.get('split') is not None`. It stands once in the function. The window is still guarded by the third token, `pairs_interval(elapsed, `, which drops the pairing before the fold.

What the verdicts on 03d37f3a and 86d9a849 say about the code and the joins carries: both joins equal the automatic merge, and no production line changed after 03d37f3a. The table batch F changed is dev/audit/config/scopes.json; the last verdict named its folder wrongly. `check_scopes.py --ref` passed at 86d9a849, and this commit cannot move it.

## Findings

None.

## Still owed before the merge

- tests/entities.py in full at this head, on a box. By reading, all four failures are repaired; I did not run it.
  Carry: dismissed: a condition of the merge, not of the code
- The scripts the box at 03d37f3a had not reached: features_plan, features_surface, golden, optimality and those after them. The closures check and the `replay` comparison.
  Carry: dismissed: a condition of the merge, not of the code
