Fix review: merge 1ddb1da33f2b6f308417bd1cb553607bc7cea85b
pending-ci: gate

# Fix review, R12-ONE-ENGINE part 1, round 1

Read against its base 9e7ba119bd0eb19b2b76ecc0c2dbc0693f69d901 (R12-SIMPLIFY-P08), its own seven commits only. It cannot merge before that base. The body's head is the head measured here. The instruments below are the reviewer's own unless a repository script is named; none is a finder's harness, because the change claims a null.

## No plan moves

| What was compared, base to head | Result |
|---|---|
| `tests/env_drift.py --capture . <out> --all`: 57 captures (six `coord_*`), 100,949 values | equal to the bit |
| 16,000 random houses, 4,000 each of one zone, two floors, and one to six groups over either: house loss, envelope mass, group losses, split zones with the temperature each reads, every row of the card's learner view, with random stores, snapshots, freezes, missing probes, non-finite counts and groups called `lower`, `upper` and `house` | equal by `repr` |
| 8 golden houses (one zone, two floors, valve store, valve with direct slab, two tanks with wood, direct flow, 6 h horizon) with 0, 1 and 3 groups stored: 24 plans | equal by `repr` |
| `tests/generality_matrix.py`: output and the level and pair ledger (27,665 lines) | equal |
| `check_scopes.py --population` | equal: 236 levels, 27,477 pairs, no axis without a read |

## Combination matrix and the no-setup-worse rule

Zones, emitter kinds, valves, stores, heat sources, hot water and optional sensors are covered by the rows above. Actuators and cooling are read by none of the changed functions, and their matrix rows are equal. The independent plant was not run: it would play the same plan twice, so the one number per row is the same on both sides. No row is worse. The null control is the whole change.

## Mutation proof

23 hand mutants of the added production lines, run against the section R12-ONE-ENGINE-P1 cut out with its helpers: 22 turn it red, and the unmutated tree is green before and after. The 23rd, `envelope_thermal_mass` returning nothing, survives the section and stops `tests/features_inputs.py` with a TypeError, as the body says. With the base's four production files under the new checks, the loss, zone temperature and split zone checks fail and the split key, rate and two-floor store checks stop.

Whole scripts on the head: `features_model.py` (692 checks), `features_surface.py`, `features_inputs.py` and `structure.py` pass.

## Simple, general, no special case

- The change adds one rule and no constant, threshold or gate: a house without groups states its zones' own losses, and only stored groups divide a total. The reason is general: the shares are weights. The body states what happens without it, and the check's control reproduces it.
- `LOWER` is still named in `split_keys`, `inputs_set`, `split_zones` and `_split_row`. The reason holds: the store key is the persisted one, and a group may itself be called `lower`; that house is checked.
- Architecture score: 24 rows of the vector re-measured on both trees, none moves. `hub_solve_writes` is the one not measured (below).
- `class_excess_loc` 15519 to 15515 and `module_excess_loc` 19951 to 19947 re-derived. Shorter docstrings and expressions pay for it; nothing is hidden from the counter.
- The design review's conditions are met: its four coordinator rows stay for part 4, and the coordinator goldens are in the null.
- `VERSION`, the manifest, the notes, the goldens and the claim files are untouched.

## The scorer that runs out of memory: confirmed, and not this change

`hub_solve_writes` alone, with the head's scorer, on the package of each tree:

| Tree | Result |
|---|---|
| main 959b258f, merge base ab7f45c2 | 14 s, 0.4 GB |
| ba32251a, first parent of the merge 3db5c27d | 16 s, 0.4 GB |
| 2c42c7841f (same package as 2b88e9cc25) | 17 s, 0.4 GB |
| f9266e2482, the child of 2b88e9cc25 | not finished in 100 s |
| f988e0f2, second parent of 3db5c27d | MemoryError at a 5 GB cap |
| base 9e7ba119 | MemoryError at a 5 GB cap, 312 s |
| head 1ddb1da3 | MemoryError at a 5 GB cap, 302 s |

The cause is f9266e2482, "one re-anchoring for the lower floor and the zone groups, and a replay takes its interval" (R12-NZONE-LEARNER). The body names the merge 3db5c27d that brought it in. It ends both scripts on the base alone: `tests/arch_score_head.py` in `vector.measure`, and `tests/entities.py` at its line 44418, through `ci_ratchet.derive` and `archscore_metrics`.

`tests/entities.py` was then run to its end on both trees with that one metric answering 0, by the reviewer's import hook. Both trees read 4 of 3,357 checks failed, the same four: the unpinned total (989 on the base, 1001 here) and three checks of the R11 N-confounded-learner barrier, which hold four stale rows for functions of `optimizer.py` that the base no longer has. The memory failure hid those three, so the body does not name them. This change adds no failed check.

## Findings

1. Note: scorer-memory: `hub_solve_writes` does not finish on any tree that holds f9266e2482, so `tests/entities.py`, `tests/arch_score_head.py` and the architecture gate cannot complete there. This has to be repaired below this change before the stack can go green.
   Carry: R12-NZONE-LEARNER
2. Note: inherited-red: `tests/generality_matrix.py` reports 30 failures on the base and on the head, with the same output, and none on the merge base. The cause was not looked for here.
   Carry: R12-SIMPLIFY-P08
3. Note: inherited-conflict: `tests/features_cycle.py` and `tests/features_frozen_budgets.json` conflict with main, on the base in the same two files. This change touches neither.
   Carry: R12-SIMPLIFY-P08
4. Note: unpinned-sites: 989 unpinned mutation sites on the base, 1001 here, cap 779. The 12 added are the 12 the body lists. The 20 dropped records name sites the head's inventory does not draw; 9 of them were already undrawn on the base.
   Carry: dismissed: mutation-autofix pins the twelve, and the rest is the base's
5. Note: property-cost: `house_heat_loss_base` builds the zone list at each read, 2.5 to 5.5 microseconds against 0.1. The most reads seen in one solve were 3,344, under 20 ms.
   Carry: dismissed: too small to matter in a solve
6. Note: hidden-red: three N-confounded-learner barrier checks of `tests/entities.py` fail on the base and the head alike, on stale rows for `_co_optimize`, `_optimize_with_dhw.arm_through`, `_combi_flux_exchange` and `_combi_flux_exchange.build` in `optimizer.py`. They come after the point where the scorer runs out of memory, so no earlier run showed them.
   Carry: R12-SIMPLIFY-P08

## Not run here

The gate, the mutation table and `tests/stress.py` are left to CI. The red history of the earlier heads was not read. The full-horizon matrix (`--all`) was not run. No review packet was given, so its closing self-audit was not run.
