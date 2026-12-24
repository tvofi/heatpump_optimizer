Fix review: merge afc15947a3a627595f56b2f4f3eedeec9cd107f1

bus-nonce: faded83c73af0a35543ccedfa23847ed
pending-ci: gate

Carried from 238dd63f (`probe/pre-plant-shape-f-238dd63f-local`) to the live head of #4905: one automatic merge of main c9c5b96f with no hand resolution, and one commit that adds the delivery row. The card and its test are unchanged. It merges with main 9f4fa043 without a conflict. Below, "this head" means 238dd63f.

First review of handoff/r12-fix-plant-shape-f, one commit on main 7e94959a: 17 changed lines in the card, 38 in `tests/card.mjs`. It merges with main c9c5b96f without a conflict, and none of #4809, #4845, #4849, #4855, #4859, #4871 or the #4854 rebuild touches either file.

## What was checked

- The claim holds. `LayoutEditor.evaluate` ranked every catalog entry; it now ranks only entries with `valid`. That field is `selectable` and `topology_layout_valid`, and `apply_topology` refuses by the same predicate, so the editor and Save agree.
- An install always has a layout left to name: `no_valve` without a throttling valve, `single_tank_valve` with one. The "no catalog" sentence cannot appear for a catalog that has entries.
- The exact match, "needs ..." and "not selectable" answers keep their order and wording.
- My own probe (`ev/probe.mjs`, `ev/cats.py`, result in `ev/out.txt`) runs `evaluate` lifted from both card sources over 60 catalogs built from the production edges and predicate for every flag combination, with random drawings one to four pipes away from a layout:

| source | answered with a closest layout | not storable |
|---|---|---|
| base | 11581 | 7934 |
| this head | 11581 | 0 |
| mutant A, skips only `selectable: false` | 11581 | 6930 |
| mutant B, ranks the unstorable entry again | 11581 | 7934 |

- Null control: of the 779 answers of any other kind, 0 differ between base and head. The rejected pipes agree with the named layout in every case.
- The added plant-cell check cannot pass on nothing: it requires a named layout, more than one catalog, and drawings near an unstorable layout.

## Not run

- `tests/card.mjs` and the other nine selected scripts at this head; the fixer's mutation counts (781 and 925 of 1313) are the body's, not mine. pending-ci: gate

## Findings

- Note: six-findings-open: the pull request builds none of the group's six findings and says so. Its merge must not close the group: D2-s1-02, D2-s1-03, D2-s1-04, D2-s2-03, D2-s2-04 and D17-s1-03 stay open until their text is on origin. I did not repeat the search the body reports. Carry: R12-SEAM-plant-shape-F
