Fix review: merge 7c53716945ef53c7890884c7c23a3cd0be02fdff
pending-ci: gate

This head is two commits over d0608f6a78aa0d12cc005fe601b4fa17eeb3a5b7, which the earlier verdict cleared. One moves the pattern `tests/fi*` from audit seat s8 to s6 in `dev/audit/config/scopes.json`; no file leaves the audit. The other puts one section's name back on the list in `tests/features_frozen_budgets.json`. Against main that file now differs only in its line cap, which falls by nine. The earlier verdict had read the name's absence as no raise; it counts as one, and it is gone. Neither commit touches a program, a test or a ledger row, so all below carries from the shas it names.

The first part of batch D: ten changes, each reviewed at its own sha before (the table in the body). This verdict is about what the join adds to them: the joined program, the merge with main 638ef80f (v11.1.0), the checks added beside the merges, the records and the figures.

## No plan moves

Measured by the reviewer's own harness at 4b13bf22 against main 88b4b398, every published figure compared but the processor time.

| set | solves | differ | errors |
|---|---|---|---|
| 52 rows without a combi plan | 208 | 0 | 0 |
| 51 rows with one | 204 | 0 | 0 |
| 18 table rows without an outlet limit | 72 | 0 | 0 |
| 12 cold houses, a due cycle, replanned over a day | 12 houses | 0 | 0 |

These rows cover the kinds of store, one zone and two, and the valves of the combination matrix, so for the planner the answer to "does it make any house worse" is no: the plans are the same. From 4b13bf22 to this head the program changes in two places by hand. `from_config` sets the two charge offsets through `replace` with the same values, and docstrings change. The rest came from main, and v11.1.0 does not touch the solver.

## The merge with main

Read against a repeated merge. Four files had conflicts: the card, its page, `tests/card.mjs` and `tests/features_surface.py`.

- The card's two notes on a hot-water minimum over the slider's limit now stand on their own conditions. The stored minimum is named while the slider is untouched, and the text says that it is saved only when the slider moves, which is what this batch does. The user's own, lowered minimum has #4920's note. All six languages carry both.
- No reader of the replaced sentence is left in the tree.
- `tests/features_surface.py` keeps both sides' sections.

## Checks and records

- The new sections call the production functions and state their answers as rows with controls beside them. The peak charge's checks moved between two scripts unchanged.
- Every moved budget row falls; none rises.
- The seven claimed fixtures move as their claims say: `schedule` and `dhw_schedule` leave, `horizon` enters, and the setup pages change. No solver fixture is claimed.
- The deleted ledger rows name lines that the batch rewrote.

## Not run by the reviewer

The full gate at this head. The suites named in the body ran at the shas it names, before the last merge or the records. `tests/card_browser.mjs` passes whole on the joined tree, with `tests/card.mjs` and fifteen more scripts, in a box at d0608f6a. The card was merged by hand, and nothing after that commit touches it.

## Notes

- Note: `entities` and `features.py` ran before #4920 came in, and the architecture score of +4.0807 was read against main 88b4b398 at c2353cc2; the gate and the score check at this head decide. Carry: dismissed: answered by the required checks at this head
- Note: "a source counts where its state is held and known" in `tests/features_surface.py` has one row, the empty one, so its name says more than it shows. Carry: dismissed: the reader has checks of its own in the member's review, and a name alone is off
- Note: the claim file says "as listed above" for the setup pages, and the list stands below. Carry: dismissed: paperwork
