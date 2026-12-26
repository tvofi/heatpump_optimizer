Fix review: merge bee65f63dc89236c981610813abc9e9b350405c3
pending-ci: gate

P05 may enter a batch. Round 1. Measured at that head against its merge base ab7f45c2ad693af71ac60614e56cfc76a5e91581; the head merges into main fa4cebec without a conflict.

## What was measured

RESULT judge's harness, `logs/stored_data/c_store.py` arm `in` (the judge's, unchanged): the valid file loads, cycles and saves the same at both ends (receipt total 6.0, score 77.0, one tile). At the head all six damaged files finish setup, run a cycle and save again. The receipt stays for a line without `sek` and for an empty line (at the base it was dropped). A line that is a bare number still drops its receipt, at both ends, because the field is undeclared.

RESULT reviewer's own shape sweep (not the finder's): 365 damaged shapes of receipts, lines, reasons and tile days through the product's loaders. 0 raise at either end. 25 differ, all receipts with a line lacking `sek`, the one change the body names. Tile days: no difference.

RESULT mutants, `tests/features_surface.py`: 7 of 7 killed; the unmutated head passes, all 1322 checks.

| mutant | failing check |
|---|---|
| `draw_range._stored_map`: `<=` to `<` | #4482, the draw record's load |
| `draw_range._stored_map`: filter off | both #4482 checks |
| `coordinator`: clock not passed to the load | #4482, the accuracy load |
| `ledger.billed_total`: old condition | #4480, `KeyError('sek')` |
| `price_tiles.restore`: key test gone | #4480, tile day row |
| `price_tiles.restore`: `>=` to `>` | #4480, tile day row |
| `store.admitted`: returns nothing | stored-record round trip |

RESULT other scripts at the head: `features_surface`, `features`, `entities`, `worker_deadlines`, `finite_boundary`, `structure` and `check_scopes` pass. `replay`: 231 of 233 pass, among them every behaviour check of both fixtures. The two that fail are both `cycle_cost`, a processor-time budget: `install-away.json` (`cpu_ratio` 1432 over 1065, `loop_cpu_ratio` 0.6307 over 0.2503) and `synthetic-dhw-only.json` (`loop_cpu_ratio` 0.3943 over 0.1838).

RESULT is that cost the change's? The diff rewrites the replay's in-process worker, so it was asked. The synthetic fixture ran at both ends side by side, three rounds: the base fails the same check 3 of 3, the head 3 of 3. First `loop_cpu_ratio` of each round: base 0.292, 0.219, 0.365; head 0.385, 0.199, 0.328. The spread covers both, so it is this shared box, not the diff. `install-away.json` was not run at the base (over half an hour a run); the gate on its own runner decides both.

RESULT the body's figures: 7 product files, 30 lines in, 84 out, 4 ledger entries added, 12 removed; architecture score dS +0.0000 NULL. All re-derived and right.

## Read in the code

- **Removed as ordered.** Every P05 row of the judge's `decisions.tsv` is carried out, none beyond it. `zone_loss_*` is untouched.
- **Reply cap.** A corrupt length now fails in the read or in the unpickler. Both reach the transport's `except Exception` in `coordinator.py`, which ends the worker and reports it unavailable. The 60 s frame deadline stays.
- **Kept receipts.** No reader indexes a stored receipt's line. The card draws only lines named in `basis`, so a receipt without a priced line shows its total and no row; it cannot throw.
- **Rows ahead of the clock.** The one tracker whose map gets rows is given the clock. The hot-water tracker's map is never written, and the debug report's copy shows no map.
- **Learner sensors.** The derived tuple has the same eight keys in the same order.
- **Special cases added:** none. The three filters stand where the rows are read, and no constant, gate or threshold comes with them.
- `VERSION`, the manifest version, release notes, goldens, claim files, budgets and closures are untouched.

## Combination matrix

The body's matrix holds. The change touches the loading of stored records and the worker's pipe; neither path reads zones, emitters, valves, stores, heat sources, actuators, mode or an optional sensor. No solver, plan input or plant file changes, so no row's bill or comfort can move and the before-and-after cost per row does not apply. The null control is the valid stored file above, equal at both ends.

## Notes

- Note: understated-receipt: a kept receipt whose only priced line lost its `sek` reads a total of 0.00, and the card shows that as the month's bill. The judge ordered that the receipt stays, and only a damaged file reaches it.
  Carry: dismissed: ordered by judge
- Note: body-wording: the body speaks of "the four damaged files"; the judge's harness holds six damaged cases. All six were run here.
  Carry: dismissed: wording only
- Note: stress-red: the body reports `tests/stress.py` 1 of 136 red on its own box, from the budget factor. It was not re-run here; the gate decides it.
  Carry: dismissed: gate decides it

- Note: replay-cost: the two `cycle_cost` reds above. If the gate's replay job is red on either, they need an answer before the merge.
  Carry: dismissed: gate decides it

Not read here: the red history of earlier heads (UNCHECKED in a box), the full gate and the full mutation table.
