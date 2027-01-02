Fix done: 122b46b233708db28ce200bb08a9b6e0fd4799f4

R13-QUICK-SOLVE, the fix of the review of c01280a396. Code on handoff-wip/r13-quick-solve-d. BODY.md and TITLE.txt beside this file.
Decision: ready for the delta review; for the join, after what is named below.

## Done
- Blocking 1: a failed or cut quick solve is never `sure`, asked or not. Two checks in features_plan.py (failed search, a budget that drops two parts), both red before.
- Blocking 2: the help text of `price_tiles_enabled` (14 sentences, seven files) and the comment in const.py say a degree tile costs no solve.
- Mutants: checks now kill all four (hot water every start, hold schedule, both arms, first search only), each applied by hand and seen red.
- The degree tiles no longer store an empty `min_room_temperature`; the power-cap tile keeps its own. No document names it.
- The "At 5 %" sentence had no house or command on record: removed.

## Checks
- Green: entities.py, doc_claims.py (whole, at the last head), features.py, features_plan.py, guard_pins.py, structure.py, class_ratchet.py, mutation_table `--scope changed --max 0`. No budget raised.
- features.py, features_plan.py and class_ratchet.py ran one commit set earlier; only tests/mutation_ledger moved after them.
- The commits were re-authored after the checks (author name only, same trees): the checks read the tree of this head.
- Not run: the scoped gate, prepr, stress.py, the times, the golden drift. No PR, so no red history.

## What the join must keep (tried with merge-tree on handoff-wip/r13-batch-chain at fefa0e21ea; not merged)
- `valve_store.py`: this group changes nothing in it against its base 9bcb92555c; the chain's stands. It did not conflict here.
- optimizer.py merges alone. Keep `result.sure = self._sure(..., inputs.asked)` and the failed/dropped test in `_sure`.
- strings.json and six translations conflict: take the chain's file, then put the two new sentences of `price_tiles_enabled` back.
- guard_pins.py, closures.json (tests/assistant.py differs), work_budgets.json conflict: keep both sides' pins, re-add plan_in_hand.py to the closures, re-record the times.

## Notes
- The 0.75 % condition and the 5 % limit are not built; their figures are in BODY.md. Carry: R13-WHAT-IF-PAGE
- The roster entries lack the quick-solve carries (`asked`, plan uncut; quick against whole). Carry: R13-SEAM-OBJECTIVE
