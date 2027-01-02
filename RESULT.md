PoC done, ended by order with the long suites on the sum unfinished

# v12.1, trial merge of settings, texts and card

Throwaway: to be read, never built on. Ended at 01:50Z on 2 January 2027 by order, before the long suites on the sum were done.

**Stands on** `handoff-wip/r13-repairs-joined` c30f79a4c50. Merged in HOT-FILES.md order: assistant removal 56c7f9fb1bb, card drawings 8946bc1f8b4, card helpers 4fca91e5d50, calendar and small e177f008878, blueprints 19f5c554da2, nzone publish a74a6be3df0, entities 7318f3cec6b, help page c226d3c9c0c, honest saving 13a949ad933, notices 01a849b88d6, message path dbbcc4af959, settings table 62509fb9bc8, HA rules ea9b43c2ed0, card house 76c4a1b8331 (its first code). Five heads moved later and are not in it: blueprints 056e0603712, nzone publish 92b07e15ada, notices 54921e2a649, message path 71509efd5d1, settings table 4fe52c8cbc5. Findings 1, 2 and 3 were read again in those heads and still hold. How a conflict was solved: `git show --remerge-diff <merge>`.

## What the sum breaks or loses

1. **Every coordinator update fails.** Message path calls `self._reading_ok(CONF_INDOOR_TEMP_ENTITY)` in `coordinator.measured_beside_floor`; the help page moved that method to `plan_start.reading_ok(health, key)` and deleted it. The two merge without a conflict and compile. Measured: tests/features_surface.py, 14 FAIL and then a crash, `no attribute '_reading_ok'`, from the notifier's listener. Control: a scan for attributes that nothing in the package defines finds this line on the sum and nothing on any head alone. Smallest change, for whichever lands second: `plan_start.reading_ok(self._input_health, CONF_INDOOR_TEMP_ENTITY)`. In the trial; the scan is then clean, the suite not yet rerun to its end.
2. **Three notices reach nobody.** The settings table's `setting_price_vat_is_a_rate`, `setting_grid_fee_needs_entity` and `setting_tank_read_as_loop` have no row in message path's `messages.MESSAGES`. They fall to group `other`, which the notifications blueprint never sends. Control: the other 92 of 95 notices have a row. Message path's own check, "every notice text and every detector's id has a row", will name the three on the sum. Smallest change, for whichever lands second: `"setting_": _notice("look", "settings")`. With it, a raised fault comes out in group `settings`.
3. **The setup drawing on both plan sensors again.** Calendar and small publishes it, and the sensor ranking, on the space plan only (`_house_attributes()`); nzone publish's `_common_attributes()` puts both on both. Kept: `**self._house_attributes()` in place of those two entries, and `**self._common_attributes(data)` where there is no plan. Calendar and small's own check in tests/features_surface.py is there to catch the wrong choice.
4. **Two notification blueprints.** Message path rewrites `notifications.yaml` by message group; the blueprints branch changes how the old one holds the receipt through quiet hours, and checks it at `action[1]["choose"][0]`. The trial takes message path's file whole: it has no such step (measured), so the check raises `KeyError` and ends tests/features_surface.py there. The behaviour is kept another way, since message path's file fetches what waited with `get_messages` when quiet hours end. The check goes, not the behaviour.
5. **18 services, not 19.** Message path does not stand on the assistant removal. Its counts are wrong on the sum in README.md, docs/architecture.md, docs/configuration.md and services.py, and one wrong sentence merges without a conflict: "The other nine are open to every user" (ten). Counted in services.yaml and in strings.json.

## Not from the merge, but found by it

6. **Help page, on its own head:** 3 of 1449 checks fail in tests/config_flow_steps.py. The nightly walk's untouched resubmit is refused on `help_page` ("extra keys not allowed @ data['after_save']", two checks), and the list of pages without a registry row lacks `help_page`. Control: the settings table alone passes. Change: name `help_page` in `option_resubmit` (tests/nightly_ha.py) and in that list.
7. **Settings table:** the two lines that clear its notices when an entry is removed do nothing on the sum. Notices' `withdraw` alone leaves none (measured).
8. **Card house:** its `wideBoxHtml` round the assistant's table, and the matching line in tests/card.mjs, go away with the assistant removal. Nothing else of it conflicts.

## Settled

- **Keys.** No text key is deleted by one branch and used by another, or changed in two ways (strings.json, six translations, the card's 930 keys in six languages).
- **Set-up.** First install to the last option page, on the sum above: 59 pages in English and Swedish, no text missing, ends in a stored entry. Not walked: zone groups, the set-up check's apply, signing in again, reconfigure.
- **Card.** tests/card.mjs on the first sum, before the newer heads and the card house: 2513 ok, exit 0.
- **The same thing said in two ways.** 505 new or changed texts compared in English: only the counts of point 5 and the quiet-hours texts of point 4. The comparison finds similar wording, not the same meaning in other words.
- **Card claims.** 50 states, each claimed in two or more wordings. In 28 of them separate changes meet in one line: 20 with the comfort slider, 6 set-up states with the assistant removal, 2 advisor states with the entities. Golden claims: 8 names, 7 in two wordings. The trial's two files have one line a name with all the reasons. Measured for the card, tests/card_drift.mjs against main 33fe6194ce6: 50 states moved and claimed, 1 identical, exit 0. The golden list is unchecked.

## For the plan

The place stands, but the join has no owner: v12.1 is a release cut, and points 1 to 5 belong to no single branch. Landing order help page, message path, settings table gives points 1, 2 and 5 to the later of each pair. HOT-FILES.md lacks README.md, docs/architecture.md and docs/dashboard-card.md, though 6 to 9 of these branches change each.

## First tests to write

Every attribute the package reads on itself is defined in it: seconds, where the suite that found point 1 is one of the longest. Removing an entry with a settings fault raised leaves none of its notices (point 7), before the two lines are taken out.

Left: the five newer heads; features_surface.py, entities.py, golden.py and doc_claims.py on the sum; four coordinator goldens joined by hand and unchecked; the card pictures drawn again; the count of entities off by default (README says twenty-one, uncounted); the notes to the builders, none sent (message path 1, 4, 5; settings table 2, 7; nzone publish 3; blueprints 4; help page 6; card house 8).
