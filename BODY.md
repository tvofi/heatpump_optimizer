refactor: one owner for the grid fee, its interval mean and the ledger's price of an interval

Group R12-SIMPLIFY-P07, from the special-case audit's judge (`audit/r12-special-cases-judge` b752a0e03207). Six production files lose 91 lines and 39 branches net (rule in Figures). No threshold, gate, option or per-house rule is added.

What goes, and what decided it:

- `FeeRule.coverage`, `_segment_covered_seconds`, `_day_covered_seconds` (M35): a rule's window edges are whole minutes, so the fee is constant within a minute. `GridFeeSchedule.interval_fee` cuts the interval at the minutes, walked in UTC, and weighs each piece by its length. That needs no case for midnight, a wrapped window or a clock change.
- `settled_fee` (M36): the mean is taken as the fee at the start plus the weighted departures from it, so a constant fee comes back as itself without a tolerance.
- `fee_vector`'s three mode branches (M35): each step asks `interval_fee`.
- `coordinator._current_grid_fee_value`, `scenario_savings._hourly_fee` and the zero in `scenario_offer._build_hourly_maps` (a4 r35 to r37): `GridFeeSchedule.current_fee` alone says that an unreadable fee entity has no fee.
- `_keep_plausible_rows`' test for a number (M26): both callers hand it finite floats.
- The scenario rows' first judgement and its latch (M55): rows are judged once, converted, in the feed's currency.
- `book_interval`'s and the settlement's own fee rules (M57): `ledger.snapshot_price` is the one rule for an interval without a fee.
- The equal-value arms in `_mean_of`, `SettledPart.priced`, `interval_parts` and `book_metered` (L-EXACT): rounding only. The test for no value stays in `_mean_of`.

Left in, with the numbers:

- **L-FUEL (a3 rows 236 and 294), the two older fuel marks.** The audit reads them as deciding nothing in new months. They do: with the two stamps removed, two D12 checks in `tests/features_surface.py` fail. A month booked with wood or a hybrid source that did not burn loses its label, and wood its calibration basis, once the source is removed from the settings. The rows stay as they are on main.
- **The plan's number when the fee entity cannot be read.** The audit asks for one answer and names no value. There is now one owner and one answer, "no fee known"; the published price stays empty and the ledger books no saving, as #4487 decided. A solve needs a number, so `fee_vector` states in one place that it plans on the fixed component, as today. So the shown price is still empty while the plan runs on spot plus the fixed part. Showing and booking zero instead would book a guess: for an hour at spot 1.00 with a true fee of 0.40, a saving of 1.00 where 1.40 is right. Pending owner confirmation: whether the shown price alone should state the plan's number.

One result changes on purpose: a scenario entity's row that is over the bound as published but plausible after the currency factor is now kept. Before, it was dropped with a warning.

## Head

`44b614ca703cf10c3243c7a89ca3a541f2c69fce`, cut from main at `381da76e7e8f303993c2fafa6b79775b8ae1e422`. The later commits after the suite's run change tests and mutation pins only.

## Combination matrix

The diff reaches a plan only through `fee_vector`, and a house only through what the ledger books. `books.py` takes both trees through every fee mode, with and without solar surplus, six heat-source snapshots and with and without an unpublished price.

| row | plan input, base against head | books | test |
|---|---|---|---|
| no fee | same bits | equal to rounding | `features.py` "an untouched install must price exactly as before" |
| fixed part only | same bits | equal to rounding | `guard_pins.py` interval fee by mode |
| time rules, on and off the grid, both clock changes | 46 of 1536 steps differ, at most 5.0e-16 | equal to rounding | `features_plan.py` #4665, `features_inputs.py` second-level ends |
| fee entity, readable | same bits | equal to rounding | `features.py` entity mode |
| fee entity, unreadable | same bits | nothing booked, as today | `features.py`, `features_inputs.py` #4487 |
| solar surplus, wood, hybrid source, each burning, idle or unpriced | not read | equal to rounding, every label the same | `features_surface.py`, `features_cycle.py` |
| scenario: flat, scaled, price entity, with a currency factor | not read | equal; the one kept row named above | `features_surface.py` #4502, `features_inputs.py` |
| zones, emitters, valves, stores, actuators, heating or cooling, other sensors | not read by any changed line | not read | `generality_matrix.py`, 73 of 73 rows at both ends |

With the plan input the same to 5.0e-16 on every row, hours under the minimum, overshoot, cost, starts and hot water have nothing to move them, so no plant replay was run.

## Mutation proof

`mutant_run.py --in-place --probe --diff 381da76e...HEAD`, one kill per line, with `tests/features_inputs.py` or `tests/guard_pins.py` as the killing check:

- `PROOF custom_components/heatpump_optimizer/grid_fee.py:368 CONST_SWAP: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/grid_fee.py:369 CONST_SWAP: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/grid_fee.py:370 CONST_SWAP: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/grid_fee.py:372 CONST_SWAP: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/grid_fee.py:373 STMT_DEL: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/grid_fee.py:354 RETURN_DEL: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/scenario_savings.py:337 GUARD_OFF: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/grid_fee.py:391 RETURN_DEL: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit`

## Null control

- The base's own `coverage` passes the same 2000 intervals (max 4.8e-13), so the proof separates neither tree from the other: it shows that both are exact. What it does refuse is the walk without the overlap: the judge measured that at up to 0.066 of a rule, and the added check in `features_inputs.py` holds five second-level cases to 1e-12.
- `books_cmp.py` compares every label as well as every figure. Its known arm is the L-FUEL removal above, which changed labels and turned two suite checks red.
- An install without a fee, with a fixed part only, or with a fee entity has the same plan input bit for bit.

## Figures

- `proof.py <tree>` (it and the scripts below are on `handoff-wip/r12-simplify-p07-ev`), 2000 random second-level intervals by nine rules against a count of seconds -> `intervals=2000 comparisons=18000 cross_mar=142 cross_oct=134 over_1e-9=0 max=1.61e-15` at the head
- `proof.py <tree>`, 192 plan steps, best of nine, base to head on a loaded box -> no fee 0.00 to 0.12 ms, entity 0.00 to 0.19 ms, two rules 1.89 to 5.41 ms, nine rules 8.70 to 9.86 ms: with few rules the walk costs about 3.5 ms more for each fee vector
- `books.py`, then `books_cmp.py` -> `ledger cases=120 values=21808 float_bits_differ=1054 max_rel=1.5e-15 shape_or_label_changed=0`
- `unread.py` -> true fee: saving 1.40; read as zero: 1.00; missing: nothing booked
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py` -> `rows=73 passed=73 failed=0` at both ends
- `python3 tools/audit/archscore/score.py --diff 381da76e HEAD` -> `Architecture score: dS +0.0000 NULL`
- Lines: `git diff --numstat` over `custom_components/`. Branches: `If`, `IfExp`, `BoolOp`, `For`, `While` and `comprehension` nodes of the six files, base less head
- `python3 tests/structure.py --record`: `class_excess_loc` and `module_excess_loc` fall; nothing rises, so no budget is raised
- The scoped gate's scripts (`tests/closure.py select`), each run by hand with `GOLDEN_MODE=drift` -> all green; `stress.py` is left to CI
- `$HPO_TYPING_PYTHON tests/typing_ruler.py --mypy` -> `ALL 9 typing-ruler checks PASSED`
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py`, `python3 tests/comment_ratchet.py`, `python3 tools/audit/check_scopes.py --repo .` -> green

Tests that pinned a removed rule and changed with it: `guard_pins.py` (coverage windows now ask `interval_fee`; a wrapped window is given as the parser stores it; refused rows go through the ingress), `features_plan.py` (#4665, #4502), `features.py` (an unreadable fee is no fee), `features_surface.py` (`_hourly_fee`, one stretch per part, the published-only judgement, a spot whose fee is unknown), `features_cycle.py` (bit for bit becomes twelve decimals), `entities.py` (one relay fewer), `doc_claims.py` (books instead of source text). The mutation pins of code that is gone are deleted.

## Unpinned sites

none: `mutation_table.py --pin-killed` pinned the 17 new sites, and the ledger names no site without code.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
