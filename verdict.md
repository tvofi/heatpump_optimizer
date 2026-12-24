Fix review: merge 2d2ca932db863a4ad218389e55808f2145f02cb9

pending-ci: gate

A delta from 5a7fd4e22427956b6a614df0ef65f7a1a32e993c (merge, `probe/pre-4809-5a7fd4e2`). I re-ran none of that verdict's checks.

This head conflicts with main 9e8d9ab5f87b in `tests/features_surface.py`, so it cannot merge as it stands. The merge of main that resolves it makes a new head, which needs its own delta.

## What changed

One commit, one line: `tests/features_frozen_budgets.json` lists the span `R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on` again. No production file and no test changes.

## No raise, so no justification is owed

- The span list is now the same as main's, 254 entries. The line cap falls from main's 106190 to 106186, which is the length of `tests/features.py` at this head.
- `budget_raise_gate.py`'s own comparison, run on the merge base 957fc661c1da: no raise at this head in any of the 11 budget files. At 5a7fd4e22427 it reports one, the `spans` list, so the comparison does see the case this commit repairs.
- The handed-off body has no `## Raise justification` section. With no raise, the gate asks for none.
- The listed section lives in `tests/features_surface.py`, on main as here. `features_freeze.py --check` holds with it listed: 0 refusals, exit 0.

Not run: `tests/entities.py`, `tests/features.py`, `tests/features_surface.py`, `tests/stress.py`, the closure derivation, the full gate.

## Notes

- Note: merge-order: this head contains #4878's earlier head 5bcf50b61eac, not its new one feae23286e69. Merge #4878 first; the merge of main that follows brings the new one in, and `class_ratchet.json` needs a look in that delta. Carry: dismissed: the next merge of main makes a new head, and its delta checks this
- Note: stale-body: the handed-off body should name the final head and figures when it is posted. Carry: dismissed: paperwork, refreshed by the push that adopts the final head
