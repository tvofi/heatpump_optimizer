Fix review: merge 32ae616ba0b6417f140332b352d3b14cf1afbd12
pending-ci: gate
bus-nonce: 7357e8eb9cf3f31b84376a1992b93e18

This replaces the block at d4a8445a. The finding is cured, and the head has since taken in v11.1.1 (#4922) at 95d258172f. Main 381da76e has that tree and, on top, the eight files of the release stamp; the two sides join without a conflict, and the seven claims then stand under 11.1.1.

## The finding is cured

`separability` in `custom_components/heatpump_optimizer/room_history.py` reads the mask of known steps once and no longer calls numpy once per step. The commit changes those two lines only. The room history's report, measured by the reviewer with the test's own function, the fastest of ten calls in turn on one machine: main 16.6 ms, d4a8445a 29.9 ms, 2a8916ad 15.2 ms. In the box at 2a8916ad `tests/stress.py` passes the check that failed, "its report costs less than one reference solve".

## The merge with v11.1.1

Repeated by the reviewer: no conflict. One figure was set by hand, `inherited_excess_loc` at 768, where the sum of both sides gives 767 and v11.1.1 has 810. Over v11.1.1 no structure budget rises.

- The publish path (`solve_gate.py`, the end of the cycle in `coordinator.py`) is v11.1.1's, unaltered. Over v11.1.1, this batch leaves `solve_gate.py` as it is, and in `optimizer.py` it only renames two helpers.
- v11.1.1's one change in the solver: the all-off arm no longer wins where every descended arm failed.

## Which runs carry

`stress`, `optimality` and `edge` carry to this head. A solve in which a descent succeeds takes the same path as before the merge, and v11.1.1's solver file was run by itself at c298fec7: `optimality` and `edge` rc 0, and `stress` with the same three winter scenarios red as here and nothing else.

Those three, `winter/tariff+cycle`, `winter/tariff+pv+cycle` and `light_new/winter`, go over their recorded cost in the boxes. They are not this batch's. Two of them are red in the box for ff89bc11 as well, which does not hold this batch, and `light_new/winter` is red at c298fec7. At 2a8916ad no scenario was planned anew, and the whole solve cost 1.007 times main's, both run beside each other.

## The device rule's harness

One commit, in `dev/audit/rounds/round4/D10/qs_rules.py`. The rule for devices searched for the text `DeviceInfo(` and missed the call through a local name. It reads the call now. Run by the reviewer at d4a8445a: the new harness gives no mismatch, the old one gives 1, and with the build replaced by `dict` the new one gives 1 again.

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

## What ran at this head

In boxes, read by the reviewer: `entities` 3357 checks, the nightly script on Home Assistant 2026.12.3 67 of 67, `finite_boundary` 164, twelve block scripts, `doc_claims`, `structure`, `harness_headers`, `env_drift`, `golden`, the two card scripts, `arch_score_head`, `features.py` and `features_plan.py` in the closure recording, and nineteen more scripts there. All rc 0.

Two scripts are red in the recording. `nightly_ha.py` had no container service in that box; the 67 of 67 are from another. `replay.py` is red on `cycle_cost` in both recorded houses, which v11.1.1 has too. The reviewer ran the synthetic house on one machine, both trees in turn, three runs each (range and median):

| tree | loop_cpu_ratio | cpu_ratio |
|---|---|---|
| v11.1.1 | 0.174 to 0.214, 0.186 | 2.62 to 3.12, 3.03 |
| this head | 0.159 to 0.187, 0.178 | 2.84 to 3.37, 2.95 |

So no added cost of this batch shows in that house. The box's higher figures were taken under a system-call tracer. The red has its owner in #4922, R12-CLASS-CLOSE-PRODUCT; no limit is raised here.

## Not run by the reviewer

The other house of `replay.py` beside main, the coverage measurement and the mutation lane; GitHub's jobs decide.

## Notes

- Note: "a source counts where its state is held and known" in `tests/features_surface.py` has one row, the empty one, so its name says more than it shows. Carry: dismissed: the reader has checks of its own in the member's review, and a name alone is off
- Note: the claim file says "as listed above" for the setup pages, and the list stands below. Carry: dismissed: paperwork in a comment, no claim is wrong
