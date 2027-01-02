Comfort was priced in fixed units of money. The constants were written for kronor and used as they stood in every currency, so a house that pays in euro held its rooms about eleven times as dear against the same prices, and one that pays in yen about fifteen times too cheap. The same house and day cost 9 to 87 % more in money a tenth the size, and at twenty times the size rooms went up to 0.40 K under their floor.

One level per currency now multiplies the comfort terms and the default price of a start: what a krona is worth in that currency, from a dated table of the ECB's reference rates (`currency.price_level`). It is never the day's own price. The krona's level is exactly 1, and so is an unknown code's, so those houses keep their plans to the last bit. A start price somebody typed is in their own money already and is not scaled.

A comfort weight set by hand was set against the old scale. Left as it is, one turned down in euro would be scaled down twice and give cold rooms, and one turned up in yen would be scaled up twice. So the first cycle that holds prices restates each such weight once: the weight that costs the same as before, never past the default 5. In euro 0.2 becomes 2.3, 0.5 becomes 5 and 10 stays; in yen and forint 8, 10 and 20 become 5 and 0.5 stays.

**Two questions of the design review are the owner's and have no answer on record. This must not open before they have.**

1. May the update change a comfort weight somebody set by hand, once and by itself? Built: yes, as the approved note recommends. If no: take out `restated`, `restated_options`, `rolled_back`, `_async_restate_comfort` and the migration's mark, and say in the release note that a weight turned down should be raised, and one turned up in yen or forint lowered.
2. Is the exchange rate to the krona the yardstick, not each country's electricity price? Built: the exchange rate, as the note recommends. If no: only the table `_PER_EURO` changes.

Built from the approved note (`design/r13-comfort-money`, 95fe8d3795). Departures, each from the design review's notes:

- The mark of the old scale is in two places, each beside its weight: in the entry for the configured one, set by the migration to 7.5, and in the stored comfort record for the learned one. With the mark in the store alone five cases were never restated and stayed eleven times too low: no store file, a store that cannot be read, a store without a comfort record, a weight changed since the last save, and a stop between the two writes. Each has a check.
- The restating has a step of its own in the cycle, after the accuracy save, in place of a part of that save. A factory reset or an unload, which save too, then never write the entry.
- The currency is read once, `self.currency`, for the plan and the restating, and nothing is restated while the feed itself says another code. Without that a euro feed that came up between the two reads of one cycle had its home's weight taken for kronor, and left there for good.
- A rollback to a snapshot from before the update never moves the setting. Its record is put on the new scale before it is matched, so an old 0.5 is not taken for a 0.5 typed since (review finding F1).
- A krona home is restated in one cycle, not in every one. Its mark stays in the entry, because dropping it would cost a reload; its own record outranks the mark, so a weight typed since stands if the feed later turns to euro (F2).
- The learner's weight is published at construction. Without that the prototype planned with 0.5 instead of the learner's own floor of 1 in a krona house with learning on and no store.

**Release note.** A comfort weight you set by hand can be converted by this update, once. If your home does not pay in kronor and you had moved *How strictly to hold the temperature* away from 5, it is set to the value that means the same as before, but never past the default 5: in euro, pound or dollar a weight turned down is raised (0.2 becomes 2.3 in euro), and in yen or forint a weight turned up to 8, 10 or 20 becomes 5. Comfort is now priced in your own currency, so those homes get a new plan: in euro cheaper and about 0.9 °C cooler, inside the limits you set. Raise the setting if you want the old warmth. In kronor nothing changes.

**On updating.** A comfort weight set by hand is converted, in either direction, as above; where it was, one reload. Krona: nothing. Other currencies: a new plan from the first solve, in euro cheaper and about 0.9 K cooler (the note's median over 50 scenarios) inside the limits set.

**Cause.** `comfort_weight` and the constants beside it have no unit, and `CLAMPED_DEFAULT_START_PRICE` has one nobody wrote down. Every other term carries the prices' currency.
**Since.** The comfort terms from the first release, the default start price from v10.1.0.
**Process state: (a).** No check ran the same house in two currencies. `money_scale` (#1657) widened the forms for small-unit currencies and nobody asked whether the objective had the same fault.
**Cost test.** Countermeasure: one check in `tests/features_plan.py`, five solves of a small house, that scales every money input by 1/16 and by 16 and wants the krona's cost back. It sees any later constant in the objective that is in money and not scaled. The full comparison over 33 kinds of house is a harness and not in the gate, because it takes about 20 minutes.

Closes #5184

## Head

6b675afc88c9574db2404ba49ac32f318d23734f, on `origin/main` at 4989674191b5ee3234660bd0163b33c0d2ca9c96.

## Mutation proof

PROOF custom_components/heatpump_optimizer/const.py:25 LINE_REVERT: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit

With `money_level` taken out of the comfort weight in `_comfort_terms_batch` (`optimizer.py`), `tests/features_plan.py` is red in 1 of 714: 1/16-sized money costs 1.384 times the krona's with the level handed over and without it alike.

The ledger: every one of the 18 sites the diff adds is driven; 17 are killed by `tests/features_cycle.py` and pinned, and `if TYPE_CHECKING:` in `comfort_learning.py` is triaged as equivalent. `mutation_table.py --scope changed --max 0` passes.

All 80 mutants `mutant_run.py` draws on the production lines were run against the sections this diff adds: 74 die, 6 live.

The six: the `TYPE_CHECKING` guard above; `CONFIG_ENTRY_MINOR_VERSION` 5 to 6, where only its being above 4 matters today and the migration's own guard is pinned at 4, 5 and 6; and one rate doubled in each of the four lines of the rate table. That is table data: a check holds the 20 codes that are in both tables to 0.9 to 2.5 times each other, and a code in one table only has no second source in the tree.

## Null control

Krona, 33 kinds of house and 4 days with level steps and no start price: 0 of 37 plans move, compared power by power and on the objective to the last bit. The kinds are one and two zones, 0 and 500 l of buffer tank, valve none, manual, smart_read and smart_write, hot water on and off, and a house of three zone groups.

No golden moves and neither claim file is touched. The note's prediction was the same.

Of the 33 kinds of house measured, no euro house is more than 0.010 K h a day further under its floor than today, and no yen house is further under than before. That bound is for those houses only: the review measured one outside them (two floors, level steps, hot water) going from 0.000 to 0.025 K h a day.

With the new tests on the base's production code 11 of 116 checks are red in `tests/features_cycle.py` and the 4 of this change in `tests/features_model.py`; `tests/features_plan.py` stops at the missing `price_level`. Every other check of the first prints as before.

## Figures

- Finder's harness at the base, `--scale`: cost ratio at 0.1 from 1.0931 to 1.8731, added breach at 20 up to 0.359 K h, worst margin -0.401 K. At the head: 0.9766 to 1.0273, 0.000 K h, -0.000 K. `$EXPORT/reports-judge-pass1/D2/s3/m4_money.py` of 04c4a68619, sha1 57e3657e4b234f9f176bd8f1d34ec07697182b93, with two lines changed so that it hands over `money_level` where the tree has it, as the coordinator does.
- The same with `--clamped`: 20 fewer and 15 more starts over 8 days at 0.1 and 20 become 3 and 4 more.
- 33 kinds of house, cost against krona, lowest, median and highest: euro 1.138, 1.291, 1.443 to 0.966, 0.999, 1.045; yen 0.917, 0.955, 0.967 to 0.970, 0.997, 1.020. The most K h further under the floor than in krona: yen 0.893 to 0.091, euro 0.000 to 0.006: `python3 dev/audit/harnesses/r13_comfort_money.py --before <tree at the base>`.
- Structure: `class_excess_loc`, `max_class_loc` and `seam_cut_total` fall and are recorded, `duplication_copies` stays 0, no budget is raised: `python3 tests/structure.py`.
- Architecture score: dS -0.0042: `python3 tools/audit/archscore/score.py --diff origin/main`. `params_over_10` does not move.

## Architecture score

- `coord_footprint` 2070 -> 2076: the restating joins the learner, the feed's currency and the entry, which only the coordinator holds, so its one step sits there; the rules themselves are four pure functions in `comfort_learning.py`. Paid against it: the method `_comfort_weight` and its second reading in `_solve_hubs` are gone. Tried and refused: writing the learner from a module function, `shared_inplace_writes` 0 to 3, dS -10.9.

## Red checks

none

## Forward-carry

- For MXN, TRY and ZAR the form's bound (1) is below the level (1.87, 4.85, 1.66); the bound should not be below the level. For the `carry` in `dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json`. Carry: R13-PRICE-SOURCES
- The prefilled capacity charge (45 per kW) and flat comparison price (1.0) are krona-sized and shown with the home's currency. For the `carry` in `dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json`. Carry: R13-PRICE-SOURCES
- Tibber's answer is read without its currency, so comfort follows Home Assistant's there. For the `carry` in `dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json`. Carry: R13-PRICE-SOURCES
- The solver's first stride and stopping rule are in absolute units of money: -1.1 to +1.5 % of the objective in the note's measurement. For the `carry` in `dev/audit/rounds/round13/PLAN/roster/wave-r13-groups.json`. Carry: R13-SEAM-OBJECTIVE

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
