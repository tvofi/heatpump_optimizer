# R12-MOVE-M4-OPTIONS-SCHEMA: architect note (size L in the roster, M as measured)

Base read and prototyped: batch C's head 18316ac139aae34ba22847e37cf577de8c60dd02. Second base: 57ec0ec716, the merge of config-flow-input ea9f52cb with batch C, which the zone-group fixer builds on. Shape: ADR-R12-043. Findings: D4-s2-01, D17-s1-05, D4-s2-05.
Revision 2, on e3d783b3: answers `design-verdict/r12-move-m4-options-schema` c5511a7c. Changed: section 2 items 2 and 3 (a row declares what emptied stores, numbers included; "shown" is the last rendered form), their rows in sections 1, 4 and 5, and the suite results.
Beside this note, never to merge: `SPIKE.patch` (against 18316ac1), `spike.py` (makes the same edit on either base) and `probe_options.py` (the readings). The spike omits docs, translated section names, tests and golden claims.

## 1. Re-verification

No finder or judge harness for the three ids is on a round-12 ref (the ids are reused: `dev/audit/rounds/round11/` holds different findings under them). The evidence is the finding text at `design-input/r12-finding-texts` f6b271e8, re-measured by `probe_options.py`: it renders a page, fills it as the browser does, leaves one field out, passes the post through the page's schema as Home Assistant's flow manager does, and saves.

| reading | text | 18316ac1 | 57ec0ec716 | spike, both bases |
|---|---|---|---|---|
| D4-s2-01: of 11 money options, without the unit at HUF | 4 | 4 | **0** | 0 |
| D17-s1-05: of the optional texts, not clearable | 15 of 16 | **17 of 17** | **17 of 17** | 0 of 17 |
| same class: building-page numbers that keep the old value | - | 14 of 14 | 14 of 14 | 0 of 14 |
| D4-s2-05: fields under a heading that does not fit | 4 | 7 | 7 | 0 |

- **D4-s2-01 is delivered by config-flow-input**, not here. This group keeps the declaration and the check that stops a fifth one.
- **17, not 16.** The probe leaves out the Pre-fill page's prefix, a search key with a default. Silent-mode windows look clearable only when the save is called without the schema: `async_step_grid_connection` puts `""` in for an absent field, but the schema has already refilled the stored text.
- **14 numbers.** The wood price, the hybrid heat cost and six per room heat source; the review's script reached 11 of them.
- **7, not 4.** Frost hold (2 rows), the flow meters (4) and the heavy-day switch (1).

## 2. Owner and interfaces

One owner: `config_flow.py`, its `_OPTION_FIELDS` table. `settings_index.py`, `assistant_flow.py` and `services.py` only read it. No payload key, entity attribute or option key changes; no migration.

1. **Unit.** `_money(maximum, step, per="", *, signed=False)` returns the `_ByHass` widget itself, so a row reads `_money(500, 1, "/kW")`. `figure_currency` and `money_scale` are applied inside it only; the scenario offset's own copy of that rule becomes `signed=True`.
2. **Clearability.** `_Suggested` gains a second field, *emptied*: what a save stores for a field the user emptied. `""` on the 17 text rows, `None` on the 14 building-page numbers, and by default a "kept" mark. The two thermal pages keep that default, as documented; the COP map is a text and is cleared. A `_Suggested` row is never refilled by the schema. Entity rows stay with `_STORED`.
3. **Clearing, once.** One new helper, called by `_page` before the page's `_SAVES` row, adds the declared value for each row that is missing from the submit, had a value, was on the last form `_page` showed, and is still shown by this submit. `_page` keeps on the flow the configuration each page's last form was drawn from; a post with no form before it is judged by the stored one. `_silent_window_errors` reads the window with a default, since a browser leaves an empty box out. `async_step_grid_connection` becomes a `_registry_step`.
4. **Section.** `group` stays the declaration. New sections: `frost` (2 rows, page `entities`), `flow` (4, `entities_metering`), heavy-days (1, `hot_water_tank`). Labels and help move with them in `strings.json` and the six files under `translations/`; each section needs a name in each language.
5. **Hot water stays off.** `_DHW_PRESENCE_PAIR_DEFAULTS` holds tuples: for `CONF_DHW_WINDOWS` the shipped text and `""`. Without this, clearing the field on a house with no hot water stores `""`, which `dhw_enabled_from_config` counts as hot water.

```
before: browser omits key -> schema refills stored text -> save keeps the old value
after:  _page shows form, keeps what it was drawn from -> browser omits key -> schema leaves it out
        -> _page: declared emptied value -> _SAVES[step] -> _omit_unstored_defaults -> options
```

**Invariants.**
- An untouched page stores nothing new.
- A row is emptied only if it had a value, the user had it on the form and the submit still shows it. (A room source refused for its missing sensor comes back with blank numbers; the suite caught an earlier spike that took those for emptied and lost the preset.) Three refused-submit walks through the real `_page` hold: switch off, refused, switch on again keeps 7 of 7 day texts; a day row that a refused submit revealed can be emptied; a cleared text stays cleared when another field was refused.
- `""` reads as absent for 16 of the 17 texts, and `None` as absent for all 14 numbers (`entry_config.py`, `room_source.py`, `wood_fuel.py`, `hybrid_source.py`). An emptied heat-release coefficient or decay time is learned again, as `docs/configuration.md` promises. An emptied `CONF_DHW_WINDOWS` is not absent: the optimizer learns the times from use. Help and docs say so.
- `_room_source_preset_fill` still fills a newly chosen kind: its number rows were not on the form.

## 3. Alternatives

- **A new module for the table.** Lost: `_F`, `_STORED`, `_OPTION_FIELDS` and their markers are read by name in tests, `tools/audit/` and two flows; the move touches all of them and removes no rule.
- **A separate widget type for money, or default type for texts.** Prototyped and dropped: `assert_registry_marks` and two suite checks recognise a hass-built widget by `_ByHass`, and a text type cannot declare a number.
- **Clearing in `_clear_absent`.** Lost: `_thermal_save` never calls it, so the COP map stays stuck, and the AI assistant calls `_SAVES` with a partial submit, where a missing key is not an emptied field.
- **Judging "shown" from the stored configuration** (revision 1). Lost: it wiped the seven day texts after a refused submit.

## 4. Sibling sites

- **Expert and two-zone numbers** (9 and 8 rows): kept, because `README.md` and `docs/configuration.md` promise it for them.
- **Entity slots under a switch.** Already on the base: with a wood tank probe stored and the wood switch off, turning the switch on stores `None` over the probe, because `_clear_absent` judges the merged submit. No finding names it, so the spike leaves it. The last-form rule would fix it in one condition. **decision: orchestrator**, recommended for part 2.
- **Setup wizard, reconfigure, Quick setup.** They use the widgets, not these markers, and config-flow-input owns what they write.
- **Unit-less number rows.** 34 remain, all fractions, counts, hours, weights or factors. Check 3 lists them.
- **AI assistant and card services.** The assistant never passes `_page`, so it clears nothing; its catalogue gets the scaled ranges. M3's `option_range` readers name no money key.
- **Peak price default.** 45 is a SEK-sized figure in every currency (`DEFAULT_PEAK_TARIFF_PRICE`). Carry: R12-SEAM-money-tariff-F.

**D12 setup matrix.** "Same" means the page renders and saves as at the base.

| setup | behaviour |
|---|---|
| nothing optional configured (null) | an untouched page stores nothing; the shipped texts are suggested |
| no hot water | clearing the windows stores nothing; hot water stays off |
| hot water tank, diverter or combi | windows cleared to `""`; per-day times clear one by one while shown |
| buffer, mixing valve | same |
| wood tank | price can be emptied: the cheaper-than-pump sensor is unavailable, as its help says |
| hybrid source | cost can be emptied: the cost entity alone prices it, and without one it is not priced |
| room sources, stored / instant heat | the six numbers can be emptied: preset value, or learned where the docs say so |
| on/off switch absent / present | no `frost` section / `frost` with its 2 rows |
| each flow or house probe absent / present | `flow` always shown, slots empty / filled; refusals stay on their field |
| water set-point absent / present | same rows in `indoor`, without frost hold between them |
| ECL110 topics absent / cleared | same: no MQTT surface; emptying the last topic stops it |
| zones, zone groups | same |
| currency SEK / HUF | same range / range times `money_scale` |

## 5. Evidence plan

New checks go into `tests/config_flow_steps.py`.

1. **Emptying (fails today, 31 rows).** For every row that declares it: seed, leave it out, pass the post through the schema, save, read the declared value. Nulls: an untouched post keeps it; the 17 thermal-page numbers are kept; an entry without hot water stores nothing. Then the three refused-submit walks. Mutations: the last-form condition, the still-shown condition, the `""` in the pair, the call in `_page`.
2. **A text row declares its emptied value.** Every row with a text widget or `str`, except the Pre-fill prefix. Control: a planted plain default is refused.
3. **A number row states a unit or is listed.** An explicit set of dimensionless keys; a unit-less row outside it fails, and so does a stale entry. Control: price surcharge put back to `_number` is refused. This is the check N-missing-unit-scale lacks.
4. **Sections.** Compared on the rendered page, not on table order: the moved keys' sections, and a name in every language.
5. **Fixture and pins.** `tests/golden/config_flow.json` moves: three sections, seven fields, the settings index labels, the text defaults. It holds no float: re-record it on Linux and claim it as `claim-files.md` asks. Two checks in `tests/doc_claims.py` read the raw default: the ECL110 one must read `.fallback`, and `check_surface_coverage` must skip a suggested row without one.
6. **Currencies.** `tests/features.py` builds every `_ByHass` row in three currencies: run it before the handoff.
7. **Rendered pages.** No card view changes. Show the three pages in light and dark, desktop and mobile.

**Suites on the spike.** `tests/config_flow_steps.py` passes whole on both bases, `tests/assistant.py` on 18316ac1. `tests/doc_claims.py` refuses two pins that read the raw default (ECL110 topics, and the list of suggested defaults, which must skip a row with none); `tests/golden.py --only config_flow` refuses the fixture. All three are planned above. `tests/entities.py` ran to the end on 18316ac1 with and without the spike: the same 8 of its checks fail in both, none in a file this group touches, and the spike adds none. An earlier spike failed its P2 owners check by reading the silent window with `or`; use `.get` with a default there. `tests/features.py` was not run.

**Text (ADR-R12-049).** Rewrite with the behaviour: the README sentence and its twin in `docs/configuration.md` that an empty expert-page field "keeps its current value" (the COP map is now the exception), the windows help, and the section each moved field is listed under.

## 6. Counters

`tools/audit/archscore/score.py`, base to spike: dS 0, admissible, no rise, on both bases. **The plan's +0.16 for M4 (`literal_clone_copies`) is not there**: drop it from the projection. `tests/structure.py`: no metric is over its budget on either base, and no raise is needed. The spike pays for its own lines: the grid-connection step becomes a table row, and `_suggested_optional` takes a fallback and replaces the three other places that built a suggested marker. The improved metric is re-recorded down.

## 7. Order and parts

After: config-flow-input, M3 and R12-NZONE-CONFIG-FLOW. Relied on from them: config-flow-input's four `_money` rows and its row order; M3 leaves the table and `option_range`'s signature alone (snapshot acd022a4); the zone-group editor adds a page, no text or money row (snapshot f3c5e2c3). Hot files: `config_flow.py`, `strings.json`, `translations/`, the fixture.

Each part is green alone and lands in this order:

1. **Unit:** the `_money` factory and check 3. No behaviour change, fixture unmoved.
2. **Emptying:** the declaration, the helper, the pair, checks 1 and 2, help, README and docs. Closes D17-s1-05.
3. **Sections:** the three groups, seven JSON files, check 4, the docs. Closes D4-s2-05.

If the round runs short, part 2 stands alone and part 3 falls back to R12-SEAM-config-validation. Carries received: the text findings of the brief, by the text rule only; none is closed here. #4416 and #4422 are not in this group.
