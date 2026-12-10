Fix review: merge efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f

bus-nonce: 82ad654d1f1497c87d0f823bf0956f6c
pending-ci: gate

## Review

Round 5, a delta review over the reviewed head c101e2d4d4b564a2e4f3a6e4df0ebeb7fee2e562 (the review packet's `## Review scope: delta`). From the fourth round a re-cut is owed (fix-review.md); the orchestrator's dispatch note weighs it and sizes this round narrowly. I found no reason to widen it.

The delta is abebc0dd5c (`ci: merge main`), 67a42787fb (the fixer's repair) and efe8d7f5cc (a merge of 67a42787fb into its own parent). The head's tree is identical to 67a42787fb's. Compared with the diff at c101e2d4d4, the PR's own three-dot diff gains only six lines, `owner` and `due` on each of the three rows. The `tests/structure_budgets.json` rows shift only on main's side of the merge. The deltas stay the same (class_excess_loc -99, max_class_loc +2, module_excess_loc +35), so the main merge resolved without changing them. The delta writes no `custom_components/` line, so nothing widens the review.

## Evidence

- Previous block (red-check: `tests / mutation`, MUTATION TABLE REFUSED, three `dhw_learning.py` gap rows with no owner and no due): resolved. At the head, `python3 tests/mutation_table.py --routing` exits 0 with `MUTATION ROUTING @2026-12-10: 217 open, 217 routed, 0 unrouted (0 past 3 d), 69 gap, 0 gap unowned, 0 gap past due` (ev/routing.txt). At c101e2d4d4 the previous verdict read `3 gap unowned`.
- Owner check: `debt_seat_covers` in tests/mutation_table.py, given the anchor's module path `custom_components/heatpump_optimizer/dhw_learning.py`, is true for s3 and false for s1, s2 and s4 to s8. `suggest_owner` therefore proposes `debt:D3-s3`, which matches the owner on all three rows. The due date `2027-01-11` parses as YYYY-MM-DD and is not past due (the routing line above).
- No verdict changed: 67a42787fb adds exactly two keys to each row. The `anchor`, `old`, `reason` and `verdict` (`gap`) lines appear only as unchanged context in `git show 67a42787fb`.
- Vacuous probe (round note) at the head against the merge base: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0 (37 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- Merge with main: `git merge-tree --write-tree origin/main efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f` exits 0, and its driver reports `LEDGER-MERGE: resolved tests/closures.json`.
- `VERSION`, the manifest version and the notes heading are untouched by the delta.
- Red checks: the body's `## Red checks` answers `tests / mutation` (cheaper detector `mutation_table.py --routing`, seconds) and `budget-raise-gate` (the expected red: an approval is owed under the mandate).
- CI: from 22:10Z to 22:39Z, `merge_train.py classify efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f --pr 4206` printed only `WAIT efe8d7f5cc2b331f0f04234cc35be4e1b77ca78f pending: gate red: none` (ev/classify.txt), with the ciproxy run for efe8d7f5 still heart-beating. Hence the `pending-ci: gate` line.
- The review packet's `head-ready` refusal comes from its internal classify using GraphQL, which this session cannot reach (ev/review-packet.md). classify run directly over REST worked, as above.
- I did not re-run the gate or the mutation table: CI is cited, and the delta writes no production line and draws no mutant.
