Design review: approve 95fe8d3795484ebb54d05ed469c2ea8a476af095

Group R13-COMFORT-MONEY (#5184, D2-s3-01). Base d162a52a6a, the note's patch applied to it. My scripts are in `harness/`.
**The fixer does not start before the owner has answered the two questions below.**

## Open for the owner
1. `decision: owner`: may the update change a comfort weight somebody turned down, once and by itself? The note recommends yes. Measured: left at 0.5, a euro home's lowest room goes from 18.90 to 18.60 in an ordinary house and from 19.52 to 18.66 at low prices; restated 18.80 and 19.51.
2. `decision: owner`: is the exchange rate to the krona the yardstick, not each country's electricity price? The note recommends the exchange rate.

## Measured again, with my own script
- Eleven houses of my own (ordinary, leaky, tight, weak pump, two zones, clamped, prices x4 and x0.3, flat, negative hours, cold start), EUR and JPY against SEK. Cost today: EUR 1.03 to 1.62 times SEK, JPY 0.80 to 1.23. With the level: 0.99 to 1.01 in both, lowest room within 0.02 K.
- SEK: 11 houses at weight 5 and 0.5, power plan and objective bit for bit the same on base and prototype.
- A euro home before and after, five houses: no more time under the floor in force (at most 0.54 K h, before 0.57). "Cooler, inside the limits set" holds.
- Prices x4 with the level: same plan cost as SEK. I found no kind of house the level itself makes worse.
- Seam: one owner per fact; plan and what-if share `_solve_hubs`; no comfort constant is read outside `_comfort_terms_batch`. Undoing a factory reset puts back the old record with the old weight, so that weight is restated (read, not run).
- Sibling designs on origin: none claims this seam. `-store-save` and `-block-floor` have no design or code ref yet.

## Notes for the fixer
1. The note says the structure ratchet passes. On its own base and patch it does not: `class_excess_loc` +2, `max_class_loc` +2, `module_excess_loc` +3, after the stale row in note 2 is removed. It can be paid without a raise: in `_async_save_accuracy` wait for the read and restate before `save()`, which drops the `nonlocal`, and drop the local in `_apply_comfort_weight`. Tried: no breach, four rows improve, same results in `upd.py`. Look at what a failed wait then does, since it is no longer inside `save_held`.
   Carry: R13-COMFORT-MONEY
2. Removing `_comfort_weight` also breaks two files the note does not name: `tests/seam_map.json` (the ratchet refuses the stale row) and `tests/entities.py:5674`, which calls it.
   Carry: R13-COMFORT-MONEY
3. The currency is read twice: the solve takes `self.currency`, the restating works it out again with `figure_currency`. Use `self.currency` in both, so a weight is never restated on another currency than the plan uses.
   Carry: R13-COMFORT-MONEY
4. Some old weights are never restated, and then stay about 11 times too low in EUR for good: no store file, a store that cannot be read, no comfort record in it, a weight changed since the last save, and a stop between the store's save and the entry's write (the note calls that one harmless). All five run in `upd.py`: 0.5 stays 0.5. Rare, but silent. Keep the mark where the weight is, in the entry, or treat a missing record with a weight below 5 as old; a test for each.
   Carry: R13-COMFORT-MONEY
5. Two tables now say what a currency is worth. For MXN, TRY and ZAR the form bound (1) is below the level (1.87, 4.85, 1.66). The note carries TRY only; add the other two, and a test that the bound is not below the level.
   Carry: R13-PRICE-SOURCES
6. Two prefilled figures are SEK-sized too and not in the note: the capacity charge, 45 per kW (`const.py:519`), which the solve uses, and the flat comparison price, 1.0 (`const.py:585`). Both are shown in a form with their currency, so they are not this finding; a euro home that accepts the first gets about 11 times the charge.
   Carry: R13-PRICE-SOURCES
7. NOK 2.0 becomes 2.1: an entry write and a reload for 4 %.
   Carry: dismissed: one harmless reload

Not run: the designer's 50 scenarios and the finder's harness, the full suite, mypy, mutants, archscore (dS is the note's own figure).
