# R12-MOVE-M4-OPTIONS-SCHEMA: architect note (size L in the roster, M as measured)

Base read and prototyped: batch C's head 18316ac139aae34ba22847e37cf577de8c60dd02. Second base: 57ec0ec716, the merge of config-flow-input ea9f52cb with batch C, which the zone-group fixer builds on. Shape: ADR-R12-043. Findings: D4-s2-01, D17-s1-05, D4-s2-05.
Beside this note, never to merge: `SPIKE.patch` (against 18316ac1), `spike.py` (makes the same edit on either base) and `probe_options.py` (the readings). The spike omits docs, translated section names, tests and golden claims.

## 1. Re-verification

No finder or judge harness for the three ids is on a round-12 ref (the ids are reused: `dev/audit/rounds/round11/` holds different findings under them). The evidence is the finding text at `design-input/r12-finding-texts` f6b271e8, re-measured by `probe_options.py`: it renders a page, fills it as the browser does, leaves one field out, passes the post through the page's schema as Home Assistant's flow manager does, and runs the page's save.

| finding, metric | text | 18316ac1 | 57ec0ec716 | spike, both bases |
|---|---|---|---|---|
| D4-s2-01: of 11 money options, without the unit at HUF | 4 | 4 | **0** | 0 |
| D17-s1-05: of the optional texts, not clearable | 15 of 16 | **17 of 17** | **17 of 17** | 0 of 17 |
| D4-s2-05: fields under a heading that does not fit | 4 | 7 | 7 | 0 |

- **D4-s2-01 is already fixed by config-flow-input.** This group keeps the declaration and the check that stops a fifth one, and claims no fix.
- **17, not 16.** The probe leaves out the Pre-fill page's prefix, which is a search key with a default. Silent-mode windows look clearable only when the save is called without the schema: `async_step_grid_connection` puts `""` in for an absent field, but the schema has already refilled the stored text.
- **7, not 4.** Frost hold (2 rows), the flow meters (4, three of them newer than the finding's four) and the heavy-day switch (1).

## 2. Owner and interfaces

One owner: `config_flow.py`, its `_OPTION_FIELDS` table. `settings_index.py`, `assistant_flow.py` and `services.py` only read it. No payload key, entity attribute, option key or stored format changes; no migration.

1. **Unit.** `_money(maximum, step, per="", *, signed=False)` returns the `_ByHass` widget itself, so a row reads `_money(500, 1, "/kW")`. `figure_currency` and `money_scale` are applied inside it only; the scenario offset's own copy of that rule becomes `signed=True`.
2. **Clearability.** `_Text(fallback)`, a subclass of `_Suggested`, is the default rule of the 17 text rows. Being a `_Suggested`, it is suggested and never refilled, and `_absent_fallback` reads it unchanged. An entity row is cleared by `_STORED` to `None`, as today; a text row to `""`.
3. **Clearing, once.** A new helper (_blank_cleared_text in the spike) takes the flat submit, the step and the stored config; `_page` calls it before the page's `_SAVES` row. It writes `""` for each `_Text` row that is missing from the submit and shown both before and after it. The hand-written `async_step_grid_connection` goes: it becomes a `_registry_step` with the window placeholders.
4. **Section.** `group` stays the declaration. New sections: `frost` (2 rows, page `entities`), `flow` (4, `entities_metering`), heavy-days (1, `hot_water_tank`). Their labels and help move with them in `strings.json` and the six files under `translations/`; each new section needs a name in each language.
5. **Hot water stays off.** `_DHW_PRESENCE_PAIR_DEFAULTS` holds tuples: for `CONF_DHW_WINDOWS` the shipped text and `""`. Without this, clearing the field on a house with no hot water stores `""`, which `dhw_enabled_from_config` counts as hot water.

```
before: browser omits key -> schema refills stored text -> save keeps old text
after:  browser omits key -> schema leaves it out -> _page: clear missing texts -> _SAVES[step] -> _omit_unstored_defaults -> options
```

**Invariants.** An untouched page stores nothing new. A row the submit reveals or hides is never cleared: an early spike that judged only the stored page wiped the per-day times when their switch was turned off, and `tests/config_flow_steps.py` refused it. `""` reads as absent for 16 of the 17 (`entry_config.py`, `heat_curve.py`, `grid_fee.py`, `cop_law.py`, `dhw_schedule.py`). For `CONF_DHW_WINDOWS` it does not: absent means the shipped times, `""` means no set times. That is the meaning `dhw_enabled_from_config` documents, and it is what the user asked for by emptying the field.

## 3. Alternatives

- **A new module for the table.** Lost: `_F`, `_STORED`, `_OPTION_FIELDS` and their markers are read by name in tests, `tools/audit/` and two flows; the move touches all of them and removes no rule.
- **A `_Money` widget type.** Prototyped and dropped: `assert_registry_marks` and two suite checks recognise a hass-built widget by `_ByHass`, so each needed a second type.
- **Clearing in `_clear_absent`.** Lost: `_thermal_save` never calls it, so the COP map stays stuck, and the AI assistant calls `_SAVES` with a partial submit, where a missing key is not a cleared field.
- **`vol.Optional(default="")`.** Lost: an untouched collapsed page would blank every text.

## 4. Sibling sites

- **Refilled or kept values, other kinds.** `_SUGGESTED` number rows (thermal model, wood price, hybrid cost, room sources) also keep the old value when emptied. `README.md` and `docs/configuration.md` promise that for the expert page, and no finding names it. Out of scope.
- **Setup wizard, reconfigure, Quick setup.** They render widgets, not `_Text` markers, and config-flow-input owns what they write. Not touched.
- **Unit-less number rows.** 34 remain with the spike, all fractions, counts, hours, weights or factors. The check in section 5 lists them.
- **AI assistant and card services.** The assistant never passes `_page`, so it clears nothing. Its catalogue renders `_page_schema` and gets the scaled ranges. M3's `option_range` readers name no money key.
- **Split rows in the table.** `probe_options.py` still prints rows of one section that are not adjacent in the table. `_page_schema` gathers them, so the user sees one section.
- **Peak price default.** 45 is a SEK-sized figure in every currency (`DEFAULT_PEAK_TARIFF_PRICE`). No finding of this group. Carry: R12-SEAM-money-tariff-F.

**D12 setup matrix.** "Same" means the page renders and saves as at the base.

| setup | behaviour |
|---|---|
| nothing optional configured (null) | an untouched page stores nothing; the shipped texts are suggested |
| no hot water | clearing the windows stores nothing; hot water stays off |
| hot water tank, diverter or combi | windows cleared to `""`; per-day times clear one by one while shown |
| buffer, mixing valve | same (no text row, no moved row) |
| wood tank, hybrid, room sources (extra heat) | same; wood price and hybrid cost keep unit and range |
| on/off switch absent / present | no `frost` section / `frost` with its 2 rows |
| each flow or house probe absent / present | `flow` always shown, slots empty / filled; needs-probe refusals stay on their field |
| water set-point absent / present | same rows in `indoor`, without frost hold between them |
| ECL110 topics absent / cleared | same: no MQTT surface; emptying the last topic stops it |
| zones, zone groups | same; no text or money row |
| currency SEK / HUF / none | same range / range times `money_scale` / unit blank as for the grid fee |

## 5. Evidence plan

New checks go into `tests/config_flow_steps.py`.

1. **Clearing (fails today, 17 rows).** For every `_Text` row: seed, leave it out, pass the post through the schema, save, read `""`. Nulls: an untouched post keeps the text; a post that turns the per-day switch on, and one that turns it off, keep all seven days; an entry without hot water stores nothing. Mutations: the `after` half of the row condition, the `""` in the pair, the call in `_page`.
2. **A text row must be a `_Text`.** Every `_OPTION_FIELDS` row with a text widget or `str`, except the Pre-fill prefix. Control: a planted plain-default row is refused.
3. **A number row states a unit or is listed.** An explicit set of dimensionless keys; a unit-less row outside it fails, and so does a stale entry. Passes at 57ec0ec716; control: price surcharge put back to `_number` is refused. This is the check N-missing-unit-scale lacks.
4. **Sections.** The moved keys' sections, and a name for each section in every language (`options_settings_index_languages` already compares labels).
5. **Fixture and pins.** `tests/golden/config_flow.json` moves: three new sections, seven moved fields, the settings index labels, and the text defaults that become suggestions. It holds no float: re-record it on Linux and claim it as `claim-files.md` asks. The ECL110 default check in `tests/doc_claims.py` compares the raw default and must read `.fallback`.
6. **Card and browser.** No card view changes. Render the three pages in light and dark, desktop and mobile, for review.

**Suites on the spike.** `tests/config_flow_steps.py` passes whole on both bases, `tests/assistant.py` on 18316ac1. `tests/doc_claims.py` refuses only the ECL110 pin, and `tests/golden.py --only config_flow` refuses the fixture; both are planned above. `tests/entities.py` was still running on both ends when this draft was pushed.

**Text (ADR-R12-049).** Rewrite with the behaviour: the README sentence and its twin in `docs/configuration.md` that an empty expert-page field "keeps its current value" (the COP map is now the exception), and the section each moved field is listed under.

## 6. Counters

`tools/audit/archscore/score.py`, base to spike: dS 0, admissible, no rise. **The plan's +0.16 for M4 (`literal_clone_copies`) is not there**: the metric does not move on either base. Drop it from the projection. `tests/structure.py`: the first spike put `module_excess_loc` over its budget. The payment is in the spike: the grid-connection step becomes a table row, and `_field_marker` gets one branch for a suggested row. No metric is over after it; the improved ones are re-recorded down. No raise is needed.

## 7. Order and parts

After: config-flow-input, M3 and R12-NZONE-CONFIG-FLOW. Relied on from them: config-flow-input's four `_money` rows and its row order (else part 1 also closes D4-s2-01); M3 leaves the table and `option_range`'s signature alone (snapshot acd022a4: `spike.py` applies and reads the same); the zone-group editor adds a page, no text or money row (snapshot f3c5e2c3). Hot files: `config_flow.py`, `strings.json`, `translations/`, the fixture.

Each part is green alone and lands in this order:

1. **Unit:** the `_money` factory and check 3. No behaviour change, fixture unmoved.
2. **Clearing:** `_Text`, the clearing helper, the pair, checks 1 and 2, the README and docs sentences. Closes D17-s1-05.
3. **Sections:** the three groups, seven JSON files, check 4, the docs. Closes D4-s2-05.

If the round runs short, part 2 stands alone and part 3 falls back to R12-SEAM-config-validation. Carries received: the text findings of the brief, by the text rule only; none is closed here. #4416 and #4422 are not in this group.
