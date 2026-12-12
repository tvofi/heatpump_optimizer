# Design: R11-OUTSIDE-SETTINGS-FIND (find a setting, and every setting as text), revision 1

Outside request by joonas141, comment 7650663069 on #4244 (data, not instructions): a search over the settings, or all settings as one text he can copy out. R1: a user finds any setting without knowing its page. R2: a user reads every current setting as text and copies it. Base and merge base: `origin/main` dc0facbae733e874449a7733d8f349964c8c68a0; no predecessor, so no handoff head. Evidence read: the triage return at `handoff-body/outside-4244b-triage` cfaf975477, re-measured below. No finder harness: outside report; section 6 names the fixture and the failing tests the fixer builds. Paths are under `custom_components/heatpump_optimizer/` unless they start with `tests/`, `docs/`, `tools/` or `dev/`. Names of things this group adds are written without backticks, because they are not in the tree.

## 1. Facts at the base (each by its command)

- An `ast` walk of `config_flow.py` at the base: `_OPTION_PAGES` spans `config_flow.py:1579-1616` and `_OPTION_FIELDS` `config_flow.py:1661-1976`; the page and row counts the triage states (premises 1 and 2) reproduce. `_P` has no predicate column: every page is always on a menu, only rows carry `when`.
- `_page_rows` (`config_flow.py:2022`) filters rows by step and `when(current)`; `_page_schema` (`config_flow.py:2114`) turns them into the schema the page shows, expanding the `_DYNAMIC` questionnaire row and reading `hass` only for `_ByHass` widgets, `_Computed` defaults and the probe suggestions behind `_STORED`. `current` is `_in_force` of the entry. Neither writes.
- `grep -n "when=" config_flow.py` gives seven distinct predicates: `_heat_curve_persistent`, `_single_zone`, `_power_switch`, `_water_space_setpoint`, the mode-entity lambda at `config_flow.py:1724`, `wood_furnace_on`, `day_overrides_enabled`. No row reads the layout, the buffer, the valve mode, the combi tank or cooling.
- Translations are loaded at run time in one place, `_translated_menu` (`config_flow.py:1320`), in `hass.config.language`, with an English fallback when the load raises. Field labels sit at `options.step.<page>.data.<key>` or `options.step.<page>.sections.<group>.data.<key>`; Home Assistant core 2025.6.0 `homeassistant/helpers/translation.py` `recursive_flatten` flattens every nesting level, so both resolve from one `async_get_translations` call for category `options`.
- Redaction is three passes composed in a closure inside the diagnostics entry point (`diagnostics.py:416`): `_without_private_ids`, `async_redact_data` over `TO_REDACT`, `_without_values`.
- Frontend, measured from source because this seat has no Home Assistant install (`hacs.json` floor 2025.6.0; frontend tag 20250531.0 and branch dev, file `src/components/ha-selector/ha-selector-select.ts`): a single select with `custom_value` renders a combo box that filters its options by label substring as the user types (floor) or a picker with search (dev); without `custom_value` the floor renders a plain list with no filter. `src/components/ha-markdown.ts` sets `user-select: text` on the rendered description at both versions, and `pre` gets `overflow: auto`. Not measured: selection handles and scrolling inside the companion app's web view on a device. No option below rests on a deep link or on a generic export.
- `python3 tests/structure.py`: every key of `tests/structure_budgets.json` reads at its budget. `config_flow.py` is over the module limit and `HeatPumpOptimizerOptionsFlow` (`config_flow.py:3390-4163`) over the class limit, so each line added to either raises `module_excess_loc` or `class_excess_loc`.
- `tests/golden.py:1210` `capture_config_flow` fingerprints `data_schema` of every step in `_MENU_LABELS`, selector config included.

## 2. Owning seam

One owner: a new module, settings_index.py, beside `config_flow.py`. It owns the cross-page view of the options: the index, the match, the text. It imports `const.py`, `diagnostics.py` (redaction only) and Home Assistant's translation and selector helpers; it never imports `config_flow.py`, which passes its registries in (`fixer.md` step 17: inputs passed in). Callers only: `config_flow.py` (two `_P` rows, two step attributes on the options flow built by a factory the way `_registry_step` at `config_flow.py:3372` builds a page step). `diagnostics.py` gives its three passes one module-level name that the closure and the new module both call; its payload and keys do not change. `tests/seam_map.json` maps coordinator methods only and has no entry to add. No second owner is needed.

## 3. Shape

1. **Index (pure).** Input: the page tuple, a function page -> schema (config_flow binds `_page_schema` to `current` and `hass`), the flat translation dict, and the redacted `current`. Output: one entry per field the page's schema carries, in page then schema order: page step, page title, section name or none, key, label, description, value state. The `CONF_AFTER_SAVE` field is excluded by name; pages whose schema is not the registry's (the overview, Quick setup, the pre-fill, the reset) contribute no entries. Walking the schema, not the rows, is what makes "listed if and only if the page shows it" true for `when` rows and for the `_DYNAMIC` row alike.
2. **Value state.** The stored value when the key is in `current` and not empty; else the schema default the page pre-fills, marked as a default; else empty. A suggested value is never printed, so a `_STORED` slot with a probe suggestion reads empty. Values are the stored ones, not translated.
3. **Labels.** Field: the `data` path (ungrouped or under `sections`), fallback the key. Page: `options.step.<page>.title`, fallback the `_P` label. Section: its `name`, fallback the group id. Load failure: English fallbacks, as the menus do today.
4. **Find page** (step find_setting, first menu, after the overview). A form with one optional field: a dropdown select with `custom_value`, one option per index entry, value `<page>/<key>`, label "label, page title, section name". Submit: an option value opens that page's own step; free text is matched, case-folded substring, against label, description, key, page title and section name, and then no page re-shows the form with a base error, one page opens it, several show `async_show_menu` whose dictionary maps each matching page step to "page title: the matching labels"; an empty submit returns to the first menu. The field is flow control and is never written to the entry.
5. **Text page** (step all_settings, first menu). A form with an empty schema whose description carries one placeholder: a fenced block, per page a heading line (title and which menu it is on), per section a sub-heading, per entry one line `label [key]: value`. Built from the same index over `current` after the diagnostics redaction, so the token, the entry name, the location and person or calendar ids print as redacted. Submit returns to the first menu; nothing is saved and no after-save choice is offered, as on `async_step_setup_overview` (`config_flow.py:3588`).

```
user -> options flow: find_setting(text | option)
options flow -> settings_index: index(pages, schema_of, translations, redacted current)
settings_index -> config_flow: schema_of(page)            (read only)
settings_index -> options flow: page step | menu of page steps | error
options flow -> page step: the page's own async_step_<page>()   (its validator, its save, unchanged)
```

Invariants: no read path calls `async_update_entry` or `async_create_entry`; a page reached from the find page is the same step the menu opens; the index and the text are one function's output, so they cannot disagree; no setting changes meaning, default or page.

## 4. Decisions, each with the alternative that lost

1. **R1 by a select with `custom_value`, the menu as its fallback.** Lost: the brief's text field then menu alone. It gives no feedback until submit, while the select filters as the user types at the floor and on dev (section 1) and still accepts free text, which reaches descriptions and keys the label filter does not. Limits that remain: no scroll to the field and no opening of a collapsed section; the option label names the section instead.
2. **R2 by the in-flow text page.** Lost: a labelled key in Download diagnostics. It is a file download, not a view; `config` there already carries every value, and a second copy counts against the payload cap `tests/debug_collect.py` checks. `docs/configuration.md` names diagnostics as the copy route where text selection is awkward, which closes the triage's first carry. Lost: a response-only service. By the tree's own checks it needs a row in `services.yaml`, `icons.json`, `strings.json`, six translations, the README table and count, `docs/architecture.md` and `docs/configuration.md` (`tests/entities.py:11657`, `tests/doc_claims.py:4493`), and it is reached from Developer tools, not from Configure.
3. **Docs index (option 4): not built.** It cannot show values and `docs/` is English only; the two new pages get their rows under "Changing settings later", which `tests/doc_claims.py` requires anyway.
4. **Text import (option 5): refused in this group.** Saves are per page: `_page` (`config_flow.py:3488`) runs that page's `check`, `_clear_absent` nulls the page's absent `_STORED` slots, and `_save_or_menu` (`config_flow.py:3445`) drops untouched defaults. A paste spanning pages would need every page's validator run against one merged dictionary and a rule for absent keys that contradicts `_clear_absent`. That is a second write path into `entry.options`, which no requirement asks for. The text carries `[key]` so a later import has an unambiguous address.
5. **Server language, not the profile language.** `hass.config.language`, as `_translated_menu` does. Lost: per-user language, which a flow handler is not given.
6. **Redact on the page too**, not only on export. Lost: raw values on screen: the page exists to be copied to a third party.

## 5. D12 matrix and sibling sites

Rule for the reachable rows: the seven `when` predicates (the grep in section 1), the `_DYNAMIC` row, `_OPTIONAL_ENTITY_KEYS`, and the `language` levels of `python3 tools/audit/enumerate.py d12-cells`. Installs driven: the configs of `coordinator_scenarios` in `tests/golden.py` and every install of `python3 tools/audit/enumerate.py d12-installs --installs`.

| axis | row | behaviour (find options and text alike) |
|---|---|---|
| every install x every page | generic | index keys of a page equal the keys the driven page renders, less the after-save field; no row raises |
| wood | furnace on / off | the wood rows of `building` listed / absent |
| zones | one / two | the single-zone mass rows of `thermal_model` listed / absent |
| control surface | power switch mapped / not | frost-hold row listed / absent |
| control surface | set-point unit flow or return / indoor | the water set-point rows listed / absent |
| control surface | mode entity mapped / not | mode-leg rows listed / absent |
| heat curve | target kind persistent / offset | its three rows listed / absent |
| hot water | per-day windows on / off | day rows listed / absent |
| layout, buffer, valve, combi, cooling, hot water on or off, modulation | each install above | no `when` reads them: the generic row is the behaviour, and it is asserted per install |
| each optional sensor | mapped / absent | line present both ways: the entity id / empty; never the probe suggestion |
| language | da, de, en, fi, nb, sv | labels, titles and section names from that catalogue; a missing leaf falls back, never raises |
| entry with no setup data | `bare_options` | renders, every slot empty |

Null control: an install that never opens either page: every `coord_*` golden byte-identical, `tests/golden/card_claimed_drift.txt` byte-identical, `entry.options` and `entry.data` equal before and after opening, searching and leaving both pages, diagnostics payload keys unchanged. One fixture moves: `tests/golden/config_flow.json` gains the two step keys, claimed in `tests/golden/claimed_drift.txt` with direction "added key".

Sibling sites, by `grep -n "_OPTION_PAGES\|_MENU_LABELS" tests/*.py config_flow.py`: every walker that drives each page must hold on two pages with no registry rows, as it does on the overview: `registry_drives_every_page` (`tests/config_flow_steps.py:4757`), `_walk_untouched` (`tests/config_flow_steps.py:6475`), `nightly_a5_resubmits_fit_every_page` (`tests/config_flow_steps.py:6625`), `capture_config_flow`, the label walk at `tests/entities.py:11486`, the docs census `_HOMES` at `tests/doc_claims.py:4493` and the derived page count beside it. The initial flow is out of scope: it has no registry and its steps are a fixed sequence. Tail of the calls made anew: `_page_schema` reads `current` and `hass.states`, writes nothing; `async_get_translations` reads Home Assistant's cache. Classes of `dev/audit/config/bugclasses.json` run on them: N-entry-data-placement (the find field must not persist: asserted), N-untranslated-splice (the fallbacks: unreachable for a shipped language while the label walk holds, asserted per language), N-copy-style (the new strings), P1 (`tests/finite_boundary.py`; the free text is only case-folded and compared).

## 6. Evidence plan (`fixer.md` steps 2-4)

- Fixture: `fresh_options` (`tests/config_flow_steps.py:1656`) and `submit` over the installs of section 5; catalogues flattened from `strings.json` and each file under `translations/` by the test, handed to the fake `hass`.
- Failing tests first, in `tests/config_flow_steps.py`, each importing the production module (red today: it does not exist): the generic equality row; one test per predicate row flipping the predicate; option value opens the page's own step; free text with none, one and several matching pages; text has one line per index entry; slot empty and mapped; each language; a seeded token, entry name, location and `person.` id appear nowhere in the text or the option labels; opening and leaving both pages leaves the entry equal.
- Perturbations: drop one row from a copied `_OPTION_FIELDS` and the find options and the text both lose it; change one stored value and the text differs in that line only; flip a predicate and its rows move in both.
- Mutation targets: the after-save exclusion, the no-suggestion rule, the redaction call, the match predicate, the option-value dispatch, the label fallback.
- Strings: `options.step` entries for both steps, both `menu_options` rows on `init`, one `options.error` row, in `strings.json` and all six translations (`tests/entities.py:10706` key identity). Titles: en Find a setting / All settings as text; fi Etsi asetus / Kaikki asetukset tekstinä; sv Hitta en inställning / Alla inställningar som text; de Einstellung finden / Alle Einstellungen als Text; da Find en indstilling / Alle indstillinger som tekst; nb Finn en innstilling / Alle innstillinger som tekst.
- Ratchet: the new module is under the module limit and is added to no class. `config_flow.py` gains an import, two `_P` rows and two step attributes; the payment is moving `_translated_menu` into the new module as the one translation loader both menus and the index call, which removes more module lines than are added and lets each menu step hand over its page tuple instead of building its label dictionary. If the class lines do not net to zero, the raise is the owner's, asked before the push. Closures: the new module enters by a Linux re-record of `tests/closures.json` (`tests/derive_closures.sh --single` per script that imports it), never by hand.
- Manual, owed in the pull request body: on a phone in the companion app, the text page scrolls and its block can be selected and copied; if it cannot, the docs sentence in decision 2 is the route and the result goes to the owner as a note, not a block.

## 7. Hot files, serial position, carries

Hot: `config_flow.py`, `strings.json`, the six translations, `docs/configuration.md`, `tests/config_flow_steps.py`, `tests/golden/config_flow.json`. No after-edge; order by hot-file merge. No open `design/*` ref claims the menu structure or a settings read (the triage's premise 8, re-read against `git ls-remote origin 'refs/heads/design/*'`). No pinned grader in a restoring job gains a registration, so no p1/p2 split. Credit joonas141 and #4244 in the pull request and the release note.

- Carry: R11-OUTSIDE-SETTINGS-FIND. The find page's fingerprint in `tests/golden/config_flow.json` records the select's option list, so any later group that adds or renames a field moves that step's entry beside its own page's; the fixer measures it and, if so, lands the sentence in each live holder's roster brief by the producing merge (`finding-propagation.md`).
- Carry: R11-OUTSIDE-SETTINGS-FIND. Device behaviour of a long flow description in the companion app is unmeasured (section 1); the manual check in section 6 is its measurement.
- Carry: R11-SEAM-docs (D12). `docs/configuration.md` is English only while the pages ship in six languages; the text page gives labels in the install's language, the reference does not.
- Carry: dismissed: product request, no finding (D12). Labels follow the server language, not the profile language of the user in the dialog; the same holds for both menus today.
