refactor: one continuation moves the starts of every house with several zones, and six solver special cases go

Group R12-SIMPLIFY-P08, from the special-case audit's judge (`audit/r12-special-cases-judge` b752a0e03207). Built on batch D2's candidate `ca2af75a9dacc7068d1746f81383be35eba31db9`, which is not merged. Four production files lose 138 lines net (46 in, 184 out), 12 branches and 5 functions. No gate, option or per-house rule is added.

## Release condition: NOT MET

The condition has two halves. The shared continuation for floors and groups is in. The slowest zone-group house does not solve within 30 s on the box.

| house, hot water on, alone on the box (4 cores) | base | head |
|---|---|---|
| three groups, valve, 30 L tank | 74.3 s | 85.8 s |
| four groups, valve, 30 L tank | 89.0 s | 69.7 s |
| four groups, valve, 500 L | 8.9 s | 10.0 s |
| four groups, valve written, 750 L | 11.3 s | 11.9 s |

I did not find which house the brief's 39 s names (no searched ref holds the figure), so I took the slowest I could build. Groups on a normal tank solve in 3 to 20 s with three solves side by side. The rest is the small tank: one call of the batched plant takes about 1,060 inner steps there. That is the engine's CPU and is left to its group.

## What goes, and what decided it

- `_with_group_continuation` and its price scale `_floor_l1_scale` (S2): groups take the floors' rule. In-model it is better on every group row, by up to 1.0 %.
- The gate that gave the continuation to groups only beside hot water (S2): two floors with hot water had none. They gain up to 1.2 %.
- `_start_anchor` (S5): the starts open on the reference the plan books. Its rows stayed inside their spread.
- `walk_to_shortfall` and `WALK_STEPS` (W3): the greedy hot-water planner walks its tank whole. Same purchases, same plan. It takes more tank steps (41,427 against 26,072 on the slow house of the check).
- `_thermostat_demand_single`, `_emitter_need` and their slab argument (S6): `thermostat_demand_kw` is the one demand rule.
- The one-zone order of gains in `demand_terms` (Z3), and `_floor_demand_at_target`, which nothing calls any more.
- The settlement's own price for a tank too small to plan around (R4): the span price holds for every tank.
- Already gone at the base, by D2's own commits: `known_build` (W2), the second memo (W1), the work limit (C4b).

Left in, as the judge says: `run_once`, the starts side by side, `shortfall_kw`'s one judged floor (Z4), everything of the combi store.

## Rules and constants added

- `_CONTINUATION_WIDTHS_K = (0.05, 0.0125)` replaces `_CONTINUATION_WIDTH_K = 0.1`.
  - **Per zone.** Every zone pays the floor's linear price whole, so K zones bend the house's objective K times as hard over one width. Two floors keep 0.1 K. Without it, one zone cut into eight equal groups cost 75.3 against the base's 74.0 (seven price draws). With it, 72.7 at any K.
  - **Wide, then sharper.** With the wide width alone, `mixed6_18_valve` followed for a day in the plant cost 0.95 more than the base, on all six draws. With both it is inside the base's spread.
- The moved starts descend side by side (`lockstep.run_together`, already there). The plans are the same to the last digit printed, in about half the time on the small-tank rows.

## Head

`9e7ba119bd0eb19b2b76ecc0c2dbc0693f69d901`, with D2's `ca2af75a9dacc7068d1746f81383be35eba31db9` merged in. Main was at `fa4cebecc8` and merges without a conflict.

## Combination matrix

"Change" is the shipped plan's own objective, base to head, over three price draws of one part in a million. "Spread" is the largest difference between draws on either tree. A row is worse when its change is above its own spread: none is.

| row | houses | change | widest spread | what checks it |
|---|---|---|---|---|
| one zone, no hot water | 2 | 0.00 % | 1.04 % | goldens equal |
| one zone, separate tank | 3 | 0.00 % | 0.01 % | goldens equal |
| two floors, no hot water, no valve or valve, 30 to 750 L, capacity tariff | 7 | -0.88 to +0.12 % | 2.42 % | `features_plan.py`, `optimality.py` |
| two floors with hot water, same axes | 6 | -1.19 to +0.39 % | 1.83 % | `features_plan.py`, `optimality.py` |
| 2 to 4 groups, direct and slab, no hot water | 4 | -1.02 to -0.07 % | 0.38 % | `features_plan.py` |
| the same with hot water | 4 | -0.94 to -0.09 % | 0.47 % | `features_plan.py` |
| one house cut into 2, 4 or 8 equal groups, with and without hot water | 24 | -0.66 to 0.00 % | 0.39 % | `features_plan.py` |
| 3, 6 or 8 groups of different targets, with and without a valve | 18 | -0.74 to -0.02 % | 0.77 % | `r12_simplify_p08.py` |
| combi store | as today | the combi code is not touched | | `features_dhw.py`, `features_plan.py` |
| wood tank, wood coil, direct slab, written valve | 5 goldens | saving up on four, -0.008 of 70.9 on `wood_two_tank_smart_write` | | claimed goldens |
| cooling, room sources, optional sensors, actuators | as today | no line that reads them changes | | `generality_matrix.py`, 73 rows, same result at both ends |

The +0.39 % row is the capacity tariff, whose own draws differ by 1.83 %.

Hot water: no row is charged for a breach on either tree. One row (`y3_18`) now always ships the plan the base ships in three of eight draws; its worst gap is 0.044 K, under the 0.05 K tolerance.

## Followed in a plant

A day re-planned every three hours, stepped at five minutes, scored as one number: the bill plus the comfort terms at the product's weights, less the stores' end heat at the price of making it again. The plant shares the product's physics; its figures and step differ, and hot water is off. It is not an independent physics model, and none was found in the tree.

The days were run before D2's last repairs were merged, from its earlier head `1a1ffae66528`. Both heads of D2 and both forms of this branch ship the same objective on all 189 row and draw pairs of the houses below, so the days carry over.

- **The plant loses what the plan expects.** The rows measured on this head's rule are inside the base's spread: `mixed6_18_valve` -55.47 to -55.16 (spread 0.74), `mixed8_18_valve` -50.95 to -51.28 (spread 1.42). Ten other rows were run on the single-width form only. There one was above its two-draw spread, `t_extreme_cold_valve750`; over eight draws it was +0.15 against 0.48.
- **The plant loses 10 % more than the plan expects.** Mixed, and one row is worse. Eight draws each, on this head's rule: `t_typ_cold` +6.7 against a spread of 6.0 (**worse**), `x2_10_winter` +9.3 against 11.8, `g2_direct_typ_cold` +14.9 against 23.8. All three lean the same way: the plan is cheaper by its own model, sits closer to the floor, and falls under it when the house is worse than told. On the single-width form, two draws each, three other rows gained: `x4_18_winter` -73, `x8_18_winter` -97, `g3_narrow_mild_valve500` -10.

**Open for the reviewer:** whether the `t_typ_cold` row counts under the no-setup-worse rule. It needs a loss figure 10 % wrong that the learner has not corrected. No margin was added for it, as that would be a rule for one row.

## Mutation proof

Each mutant was applied to a copy of the tree and the checks of `tests/features_dhw.py` and of the zone-group and settlement sections of `tests/features_plan.py` were run on it.

- `_with_continuation`, 14 by hand: the guard, the lifted ceiling, the width per zone, one width, the widths swapped, three kept, the corners not put back, the hot-water plan not passed, the order reversed, a raising descent kept, each solve path unwired. All 14 killed.
- The 38 mutants `mutant_run.py --list` draws beside the line reverts: 32 killed at once, 3 more by checks added for them (the skipped tank walk, the tolerance's edge, the lifted ceiling in the space-only path), 3 equivalent. One of those is recorded under `tests/mutation_ledger/survivor_triage/`; the other two change the step length in a demand that has no drift to pull back, so it cancels.
- First red with the per-zone width removed: `FAIL two floors and three groups move their starts alike`.

## Null control

- One-zone houses: every plan is equal at both ends, and only two-zone goldens move (14 of 57).
- Price draws of one part in a million on both trees give the spreads above. The base's own draws differ by up to 0.77 % on group rows, the head's by up to 0.38 %.
- `optimality.py` passes on the Haswell, SkylakeX and Nehalem kernels with the claim removed below.

## Figures

- `python3 dev/audit/harnesses/r12_simplify_p08.py --rows cut,mixed,floors,small_tank` prints the objective, seconds and missed hot water per row and draw; `--tree` points it at the base; `--loop 1.0` follows the day. The tables above come from the same row builders in a scratch copy of the audit's `ablate3.py` (part a7).
- `python3 tests/structure.py`: `class_excess_loc` 15539 to 15519, `module_excess_loc` 20066 to 19951, both recorded. No budget is raised.
- `python3 tools/audit/archscore/score.py --delta BASE.json HEAD.json`: dS 0, NULL. The vectors were measured one metric at a time, because the whole run is killed for memory on this box. `hub_solve_writes` could not be measured on either tree.
- `python3 tests/typing_ruler.py --mypy`, `python3 tests/comment_ratchet.py`, `python3 tests/class_ratchet.py`: green.
- `python3 tests/env_drift.py --all ca2af75a9dacc7068d1746f81383be35eba31db9`: 14 fixtures moved, all two-zone, each claimed with its direction. The predicted saving is up on 13 and down by 0.008 on one.
- `python3 tests/generality_matrix.py`: `rows=73 passed=71 failed=30`, the same failures at the base.
- Lines: `git diff --shortstat` over `custom_components/`. Branches: `If`, `IfExp`, `BoolOp`, `For`, `While` and `comprehension` nodes of the four files, 1055 to 1043.

Tests that pinned a removed rule and changed with it:

- `tests/features_plan.py`: the anchor's three checks, the group continuation's check, the walk's step count, the small tank's price, `_emitter_need`'s callers.
- `tests/features.py`, `tests/features_model.py`: the dropped slab argument, the held-power oracle, the continuation's budget count.
- `tests/optimality.py`: the claim `dhw|two|winter_extreme|winter_cold` is removed, because that gap (0.37 %) is closed.
- `tests/backtest.py`: **a bar is lowered**, storage gain 1.0 to 0.7 SEK a day. The base itself reads 0.88 to 1.13 over four price draws and fails one of them.
- `dev/audit/rounds/round4/D9/h9_batch_cost_loop.py`: its hook met a run without a memo.

## Unpinned sites

Measured against D2's head. Against main the pre-check also lists about 480 sites that D2 adds; they are D2's to answer.

- custom_components/heatpump_optimizer/dhw_planner.py:2078 CMP_BOUND: pinned by mutation-autofix (killed by `tests/features_dhw.py`)
- custom_components/heatpump_optimizer/optimizer.py:1104 CMP_BOUND: pinned by mutation-autofix (killed by `tests/features_plan.py`)
- custom_components/heatpump_optimizer/optimizer.py:1104 GUARD_OFF: pinned by mutation-autofix (killed by `tests/features_plan.py`)
- custom_components/heatpump_optimizer/optimizer.py:1642 GUARD_OFF: pinned by mutation-autofix (killed by `tests/features_plan.py`)
- custom_components/heatpump_optimizer/optimizer.py:1656 RETURN_DEL: pinned by mutation-autofix (killed by `tests/features_plan.py`)
- custom_components/heatpump_optimizer/optimizer.py:6186 GUARD_OFF: pinned by mutation-autofix (killed by `tests/features_plan.py`)

## Red checks

Expected while D2 is not merged, none from this diff:

- `mutation`: red on the unpinned sites above and on D2's; the lane that pins killed sites is the cheaper detector.
- `check scopes`: seat D5 s10 holds 4,519 units at D2's head against a limit of 4,500, and 4,522 here. The file the brief names (69b4891c) puts s2 at 5,512, so the scopes are untouched.
- `tests / mutation` records without a site: 26, all for functions or lines D2's own head no longer has. This branch deletes the two whose lines it removes.
- `tests/entities.py`: killed for memory on this box after 3,571 lines, at the same line on D2's head, so CI has to answer the rest. Up to there one red is left and it is inherited: 989 unpinned sites against a cap of 779, where D2's head has 1,002.
- The body lint did not read the red history in this box (UNCHECKED).

## Left for the next groups

- For R12-ONE-ENGINE-CPU: the batched plant's inner steps on a small tank behind a valve (`small_tank` rows of `dev/audit/harnesses/r12_simplify_p08.py`; 85.8 s and 69.7 s above), and the greedy planner's whole tank walk.
- For R12-SIMPLIFY-P09: `sleep(0)` and the COP column cache stand as they were; so does `run_once`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
