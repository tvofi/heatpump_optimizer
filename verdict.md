Fix review: blocked d4a8445a9feced9a9fb5ccdc482656e0c870fa61 code: the room history's report takes twice main's time, so tests/stress.py fails
pending-ci: gate

This replaces the merge verdicts at d0608f6a, 29a60acb and 7c537169, which had missed the finding below. It holds at all of them. One line cures it.

## The finding

`tests/stress.py` fails in the box at d0608f6a on "its report costs less than one reference solve": 53.8 ms against 50.5 ms. The reference solve took 27.7 ms as the median of that run, so the report was lucky to come so near.

The cause is in this batch. `separability` in `custom_components/heatpump_optimizer/room_history.py` drops the steps without a calling share with `not np.isnan(share[i])`, one numpy call per step and room. Main asks `columns["call"][i] is not None`. The rows chosen are the same; the time is not.

Measured by the reviewer with the test's own function, three runs of five in turn on one loaded machine, the fastest of 15:

| tree | report, ms |
|---|---|
| main 638ef80f | 24.8 |
| this head | 47.6 |
| this head, the mask read once: `known = (~np.isnan(share)).tolist()`, then `if known[i]` | 21.1 |

- Finding: `separability` calls numpy once per step, and the report's cost doubles; take the mask once, outside the loop, and run `tests/stress.py` at the new head. Carry: #3616

## The other red in that box is not this batch's

"no scenario exceeds its own recorded cost by the budget factor" fails for `winter/tariff+cycle` and `winter/tariff+pv+cycle`. The same two are red in the box for ff89bc11, which does not hold this batch. In this box no scenario was planned anew, and the whole solve cost 1.012 times main's, both run beside each other.

## Since 7c537169

One commit, in `dev/audit/rounds/round4/D10/qs_rules.py`. The rule for devices searched for the text `DeviceInfo(` and missed the call through a local name. It reads the call now. Run by the reviewer on this head: the new harness gives no mismatch, the old one gives 1, and with the build replaced by `dict` the new one gives 1 again.

From d0608f6a to 7c537169 one audit pattern moved between seats in `dev/audit/config/scopes.json`, and one section name came back in `tests/features_frozen_budgets.json`. What follows was cleared at the shas it names and still holds.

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
