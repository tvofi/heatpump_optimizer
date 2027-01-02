INCOMPLETE (first cut 01:10Z; the long suites on the sum and the newest heads are still to come)

# v12.1, trial merge of settings, texts and card

**Stood on** `handoff-wip/r13-repairs-joined` c30f79a4c50, then merged in this order: assistant removal 073a541268b, card drawings 8946bc1f8b4, card helpers 4fca91e5d50, calendar and small 5d799bbcb22, blueprints c31a33f6cc7, nzone publish a74a6be3df0, entities 9c4d8447c64, help page c226d3c9c0c, honest saving c1bae4d0940, notices 01a849b88d6, message path d50c0923bb3, settings table ce2fe5ee84b, HA rules ea9b43c2ed0. Each conflict as it was solved: RESOLUTIONS.patch (throwaway, to be read, never applied as production code).

## Merges clean, breaks the product
1. **`_reading_ok`.** Message path calls `self._reading_ok(CONF_INDOOR_TEMP_ENTITY)` in `coordinator.measured_beside_floor`; help page moved that method to `plan_start.reading_ok(health, key)` and deleted it. No conflict, compiles, and every coordinator update raises `AttributeError` out of the notifier's listener. Measured: tests/features_surface.py on the sum, 14 FAIL and a crash. Control: a scan for attributes nothing in the package defines finds this one line on the sum and none on any of the 14 heads alone. Change: `plan_start.reading_ok(self._input_health, CONF_INDOOR_TEMP_ENTITY)` on that line, by whichever of the two lands second.
2. **The setup drawing twice.** Calendar-and-small publishes it once, through `_house_attributes()`; nzone publish's new `_common_attributes()` publishes `setup_topology` and the sensor ranking on both plan sensors. "Take theirs" undoes calendar-and-small's saving without a failing line. Change: in `_common_attributes` use `**self._house_attributes()` for the two.
3. **The settings table's three repairs reach nobody.** `setting_grid_fee_needs_entity`, `setting_price_vat_is_a_rate` and `setting_tank_read_as_loop` have no row in message path's `messages.MESSAGES`; they fall to group `other`, which no switch of the blueprint sends. Change: one row, `"setting_": _notice("look", "settings")`.

## Settled
- String keys: no key is moved two ways or deleted by one branch and used by another (strings.json and the translations; the card's 928 keys in six languages).
- Set-up, first install to last option page, English and Swedish: 59 pages, no missing text, ends in a stored entry.
- Services on the sum: 18. Message path still counts 19, since it does not stand on the assistant removal.
