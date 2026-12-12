# Design: R11-AI-SETUP-ASSISTANT (AI setup assistant: shared core, then C, then A), revision 1

Base and code read: origin/main dc0facbae733e874449a7733d8f349964c8c68a0 (no predecessor, `After: none`). Source: STUDY.md at 7e2ab38f31 (study/ai-setup-assistant), cited below as S and its section. Evidence class: no finder harness: owner report (rulings of 2026-12-12 quoted in the brief). Design B is out of scope. `CF` is `custom_components/heatpump_optimizer/config_flow.py`; the card is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Names in *italics* are new and exist nowhere in the tree.

## 1. Facts at the base (each by its command)

- `python3 tests/structure.py`: every metric of `tests/structure_budgets.json` reads exactly its budget. Headroom is zero for `module_excess_loc`, `class_excess_loc`, `functions_cc_over_15`, `const_modules_over_50`, `import_cycle_modules` and the rest (closes S8 "headroom").
- The same run's `.const fan-out` table: `CF`, `entry_config.py`, `thermal_model.py` and `coordinator.py` are the modules over `CONST_FANOUT_LIMIT`. `CF` stays over it with or without the registry, and a module holding `_OPTION_FIELDS` reads far more than the limit, so moving the registry adds one module to `const_modules_over_50`.
- Registry: `_F` (CF:1544), `_OPTION_PAGES` (CF:1579), `_OPTION_FIELDS` (CF:1661), `option_range` (CF:1979), `_page_rows` (CF:2022). Its one production reader outside `CF` is `services.py:92`. Rows by kind and page: the dump in section 6.
- Options flow: `HeatPumpOptimizerOptionsFlow` (CF:3390) owns `_save_or_menu` (CF:3445), `_page` (CF:3488), `async_step_init` (CF:3567, takes no data, always a menu). Per-page cross-field checks are passed as `check=` by each step; there is no table. The thermal pages save through `_try_thermal_model_save` (`_power_errors`, `_partload_errors`, `cop_law.map_errors`). The options `modbus_prefill` step builds its preview with `_prefill_fields` (CF:2205) and saves with `_save_or_menu` itself.
- Card: one file, five dialog tabs including `setup`; it reads an action's response (`simulate_plan`, with the return-response argument) and reaches settings only by navigating to `SETTINGS_PATH` through `haLink`; its own comment states the frontend has no route into an options-flow step. Strings are the card's own `STRINGS` table in six languages.
- First-time flow: `quick_setup.derive` reads five yes/no answers (`two_zone`, `buffer_tank`, `dhw_tank`, `wood_furnace`, `wood_buffer_tank`), the building enums of `presets.py` and `heated_area_m2`. No flow step writes `topology_layout`; `apply_topology` does.
- `tests/hastub` has no ai_task stub. `tests/golden/config_flow.json` is float-free and compared exactly. `python3 tools/audit/enumerate.py d12-cells | wc -l` and `python3 tools/audit/check_scopes.py --repo . --population` give the D12 universe.

## 2. Owning seam

One owner per concern (`fixer.md` step 17); no concern has two.

| Concern | Owner | Only calls it |
|---|---|---|
| A row's bounds, type, `when` and the new suggestible mark | the registry in `CF` (stays there) | core, `services.py` |
| Catalog projection, both briefs, answer parser, validator, prompt text | *assistant.py* (new, no `homeassistant` import, no `CF` import; rows and current config passed in) | flow glue, action handlers |
| Flow steps, staging slot, ai_task call | *assistant_flow.py* (new: two mixin classes, one per flow class) | `CF` (inherits them) |
| Two read-only actions | `services.py` handlers delegating to the two modules | card, scripts |
| Start, preview, review entry point | the card's `setup` tab | — |
| Every write of an option | `_page` and `_save_or_menu`, unchanged | review step |

## 3. Shape

**Registry.** `_F` gains one field, *suggest* (bool, default false). Marked rows, by page (closes S8 "which rows"): `comfort`: `target_temperature`, `min_temperature`, `max_temperature`, `comfort_temp_day`, `comfort_temp_night`, `day_start_hour`, `day_end_hour` and their four weekend rows; `hot_water`: `dhw_min_temperature`, `dhw_idle_min_temperature`, `dhw_setpoint`; `hot_water_tank`: `dhw_tank_volume`, `dhw_daily_consumption`, `dhw_cooling_rate`, `dhw_inlet_temp`, `dhw_inlet_seasonal_amplitude`, `greywater_recovery_effectiveness`, `shower_flow_lpm`, `dhw_quantile_targets_enabled`; `hot_water_pumps`: `vvc_lead_minutes`; `building`: `buffer_tank_volume`, `tank_room_temperature`, `combi_dhw_effectiveness`, `combi_potable_volume_l`, `flow_curve_cop_enabled`, `wood_tank_volume`, `external_heat_min_rise`, `external_heat_decay_minutes`, `wood_furnace_efficiency`, `wood_lighting_lead_minutes`; `thermal_model`: every number row; `thermal_model_zones`: every row but `two_zone_mode`; `tuning`: every row but `compressor_rated_starts`; `building_preset`: its four number rows; `solar_pv`: `pv_system_efficiency`; `learning`: `comfort_learning_enabled`, `system_identification_enabled`, `price_prior_enabled`; `learning_features`: every row. Unmarked, so never suggestible: every entity, text, location and `_ByHass` row; the pages `entities`, `entities_metering`, `entities_pump`, `rooms`, `heat_curve`, `grid`, `grid_connection`, `grid_fees`, `away`, `modbus_prefill`; plant-shape and nameplate facts; holiday, mold, frost, legionella, disinfection, fault-hold, fuse and peak-guard rows; `debug_collect_enabled`.

**Catalog** (core, pure). A row is in the catalog when it is marked, its widget is a number, boolean or closed select, `_page_rows` shows it for the current config, and its page's plant gate holds. The gate table maps a page to a predicate that already owns the fact: the three hot-water pages to `dhw_enabled_from_config`, `thermal_model_zones` to `two_zone_from_config`, `solar_pv` to the stored `pv_enabled`, combi rows to `dhw_combi_tank_enabled`; wood rows are already gated by `wood_furnace_on`. No new plant predicate is written (class P2).

**Briefs** (core). Setup brief: the questionnaire schema (the five question ids, the `presets.py` enum levels, the heated-area range) and nothing from Home Assistant state. The first-time answer may set exactly those; `topology_layout`, mixing valve and PV are not proposable in setup because no flow step owns them (closes S8 "first-time proposals"). Tuning brief: S3.2's kept and dropped columns, built from the sections `diagnostics.py` already redacts; leaves are numbers, booleans and registered enum members, any other string leaf refuses the brief; hard cap 8 kB for the brief and 12 kB for brief plus prompt, both asserted. S3.2's opt-in widening (entity ids for role mapping) is not built in this group: no row it would feed is suggestible.

**Answer** (core). S3.3 unchanged: format tag *hpo-suggest/1*, at most 12 items of key, value, reason; unknown keys, non-catalog keys, wrong type and out-of-range are refused, never clamped; reason capped at 200 characters with markdown and URLs stripped. A paste may wrap the one JSON object in one code fence; anything else is refused with the first refusal named. Parsing is one table from widget kind to check, so no function enters `functions_cc_over_15`. Result: accepted items (key, current, value, bounds, unit, reason) and refused items (key, class of refusal).

**Flow glue** (*assistant_flow.py*). Options: one page in the advanced menu (a new `_OPTION_PAGES` row), submitted twice like `modbus_prefill`: submit 1 shows the disclaimer, the exact prompt with the brief in a code block, a paste field (C) and, from part A, an ai_task entity selector; submit 2 is the review, built by `_prefill_fields` from accepted items, with refused items and reasons in the description. Review submit goes through `_page` with a schema override and a composed `check`: kept values are grouped by owning page and each page's existing check runs (the step-to-check wiring is lifted into one table in `CF` that the page steps and the review both read; thermal rows run the `_try_thermal_model_save` trio). Values equal to current are not shown; an empty review writes nothing. Setup: `finish_setup` gains one entry (C: always; A: a second entry only when the action ai_task.generate_data is registered and an ai_task entity exists); the step shows the setup prompt and takes the paste (C) or free text plus entity (A); the result pre-fills the existing `quick_setup` page as suggested values with reasons, and `derive` computes every number as today.

**Actions** (both registered with `async_register_admin_service`, response only, in `services.yaml`, `strings.json`, `icons.json`). *export_tuning_brief* returns the prompt and brief. *suggest_settings* takes either an answer text (C, part 2) or an ai_task entity id (A, part 3) and returns accepted and refused items plus the brief that was or would be sent; with its stage flag it also holds the accepted items for review. Neither writes an option, an entity or the store.

**Card hand-off.** The setup tab gets one section (admins only; others see a one-line note): disclaimer, "show what is sent" (export action), paste box (C) or entity picker (A), then the proposal table from the action response. Apply calls *suggest_settings* again with the accepted items as the answer and the stage flag, then navigates with `haLink` to the entry's settings and tells the user to press Configure. `async_step_init` pops a staged proposal and opens the review step in place of the menu; with nothing staged it is unchanged.

```
card            services.py        assistant.py         options flow (CF + glue)
 |-- export ------->|-- brief(rows, redacted sections) ->|
 |<- prompt+brief --|                                    |
 |-- suggest(answer | entity) ->|-- [A: ai_task.generate_data, structure] 
 |                  |-- parse+validate(rows, current) -->|
 |<- accepted/refused ----------|                        |
 |-- suggest(accepted, stage) ->| validate again, hold in memory (15 min, one per entry, single use)
 |-- navigate (haLink) ......... user presses Configure ......>| init pops slot
 |                                                             | review page (_prefill_fields)
 |                                                             | _page checks -> _save_or_menu
```

**Invariants.** (1) The only option writer is `_save_or_menu`, reached through `_page`. (2) Validation runs at parse, again at staging, again when the review renders against the then-current options, and the page checks run at submit. (3) Prompt, brief, answer and reasons are never logged, stored, put in diagnostics or the debug bundle; the staging slot lives in `hass.data`, is dropped on unload, expiry or first read. (4) The core imports no coordinator, service or actuator path. (5) An install that never uses the feature executes no new import beyond module load, stores no new key and makes no outbound request. (6) Any failure (absent backend, timeout of 60 s, `HomeAssistantError`, malformed answer) is one form or action error and the manual path, with nothing changed; no repair issue.

**A's call.** The action ai_task.generate_data with instructions (fixed prompt plus brief), the chosen entity and a `structure` mirroring the answer format; blocking, response returned; llm_api never passed; the returned data still goes through the same parser. `manifest.json` gains ai_task under `after_dependencies`; `hacs.json` is unchanged.

**Disclaimers** (owner addition a). Three statements wherever the feature starts (config-flow step, options page, card section), as step descriptions in `strings.json` and all six files under `custom_components/heatpump_optimizer/translations` and as rows of the card's `STRINGS` table in its six languages: suggestions come from an AI model and can be wrong; nothing changes until you review and save each value; what leaves and to whom. The third differs by transport. C: "Home Assistant sends nothing. The text shown here is exactly what you share, with whichever assistant you paste it into." A: "Home Assistant sends the text shown here to the AI Task entity you choose; its provider, or your own local model, receives it and applies its own retention." `README.md` "Data and privacy" gains one bullet with the same content; its "Nothing else" sentence stays true and stays.

**Minimum model capability** (owner addition b), as a section of `docs/setup.md` and `docs/configuration.md` plus one line in each UI description:
- A: an AI Task entity whose integration honours `structure`. Basis: Home Assistant's AI Task developer page (data must not contain fields outside the structure; an unparsable reply raises `HomeAssistantError`), which invariant 6 maps to the manual path.
- Context: at least 8k tokens. Basis: the 12 kB prompt cap plus a 12-item answer, at an assumed 3 bytes per token (an estimate, stated as one in the docs), is about 5k tokens. Home Assistant's Ollama integration documents a default context of 8192 and a minimum of 2048: the default qualifies, the minimum does not. Ollama's own FAQ gives a 4096 default, which matters for C with a local chat client.
- Small local models: structurally they qualify under A, because Ollama constrains output to a JSON schema (Ollama blog, 2024-12-06) and the parser gates every value; for value quality the guidance is "a model of about 7B parameters or more; smaller models return valid but poorer suggestions". Basis: Home Assistant's Ollama page ("smaller models are more likely to make mistakes") and LLMStructBench (arXiv 2602.14743), which reports near-zero document validity for a 3.8B model under plain prompting and more semantic errors under constraint. No source was found for sub-4B models on a prompt of this length; the docs say so rather than state a floor as measured.
- C: any assistant that returns one JSON object in a code block; the parser is the gate.
The quoted wordings came through a summarising fetch; the fixer re-reads each URL (S9 plus the two above) before the docs cite it.

## 4. Decisions, each with the alternative that lost

1. **The registry stays in `CF`; the core takes rows as an argument** (closes S8 "where the registry lives"). Lost: a registry module. It adds a fifth module to `const_modules_over_50` at zero headroom (section 1), so it needs a budget raise for no behaviour.
2. **The mark is a field of `_F`.** Lost: a key set in the core. It decides a row property in a second place (P2) and its reads of `const` put the core over `CONST_FANOUT_LIMIT`.
3. **Flow steps live in mixin classes in a new module.** Lost: methods on the two flow classes. Both are past `GOD_CLASS_LOC_LIMIT`, so every line adds to `class_excess_loc` and `module_excess_loc`.
4. **Staging slot in memory plus navigation.** Lost: (a) the card driving the options-flow REST API and drawing the review itself: a second form renderer beside the frontend's, against the card's clone budgets in `tests/ci_budgets.json`; (b) clipboard hand-off: not pre-filled, which the ruling asks for. This amends S3.5 ("in the flow instance only") to "in memory only".
5. **Both actions are admin-only.** Lost: open registration as `simulate_plan` has. The actions cause text to leave through ai_task and stage what an admin's Configure opens.
6. **Catalog gating is the page's own `_page_rows` plus owner predicates per page.** Lost: `when` alone. The hot-water, zone and PV pages render with the feature off, so their keys would enter the catalog of a plant without a tank (S3.6 row 1, `D12.md` "no path invents a tank").
7. **One action with two sources.** Lost: a third validate-only action: a second schema, `services.yaml` block and string set for the same parser call.

**Cost in `CF`, to be paid, not raised.** `CF` gains the `_F` field, one `_OPTION_PAGES` row, one import, two base-class names, the check table and the three-line pop in `async_step_init`; the marks ride on existing row lines. The fixer measures the net with `python3 tests/structure.py` and pays it inside `CF` by deleting real duplication; the candidate is the two-submit prefill skeleton that the setup and options device-prefill steps each carry and the review now shares. If no sound payment covers the net, the fixer stops and asks the owner before pushing (CLAUDE.md rule 2); it never deletes working behaviour to fit.

## 5. D12 matrix and sibling sites

Sites by command: `python3 tools/audit/enumerate.py d12-cells`, axes from `check_scopes.py --population`. Each row is one test case over a config built for that cell; "refused" means the item appears in the refused list with class not-in-this-installation and the review shows no field for it.

| Axis reached | Behaviour | Refusal that must hold |
|---|---|---|
| DHW absent (`dhw_enabled_from_config` false) | no hot-water key in catalog; brief says DHW false | any hot-water key refused |
| DHW present, each combi level | tank keys; combi keys only with `dhw_combi_tank_enabled` | combi key refused without combi |
| `two_zone_mode` each level | zone keys only when `two_zone_from_config`; single-zone mass and loss keys only under their `when` | zone key on one zone refused, and the reverse |
| buffer present, absent | buffer volume and tank-room keys follow the `building` page | `buffer_max_temperature` refused always |
| wood on, off (extra heat) | ten wood rows only under `wood_furnace_on` | wood key refused without wood; `wood_type`, `wood_packing` refused always |
| `mixing_valve_mode` each level, `valve_write_target` | context enum in the brief only | every valve key refused always |
| `layout` each level | context enum in tuning; not proposable in setup | `topology_layout` refused in both |
| `solar_source`, PV on, off | `pv_system_efficiency` only with `pv_enabled` | refused without PV; `pv_peak_kw`, `pv_export_price` always |
| `compressor_modulation`, `pump_duty_mode`, `heat_curve_target_kind`, `space_setpoint_unit` | context enums only | their keys and the whole `heat_curve` page refused |
| `price_source`, `grid_fee_mode`, tariff rows | context only | refused |
| `operation_mode`, away, holiday | not in brief | refused |
| each of the 51 optional entities, present and absent | brief carries role mapped true or false, never the id | every entity key refused; brief check fails on any id-shaped leaf |
| emitter, structure, foundation, era | setup answer enums; tuning context | a level outside `presets.py` refused |
| unit axes | brief states registry units | — |
| cooling (`no_cooling_circuit`) | context boolean | refused |
| `language` six levels | strings present in all six files and the card table | — |
| HA floor 2025.6.0, typed 2026.12.0 | C identical at both; A absent when the action is not registered, present on the stub | A entry not rendered at the floor |
| control surface: card, options page, action, setup step | same parser result for one answer on all four | — |

**Null controls.** (1) Never opened: `entry.data`, `entry.options` and the diagnostics golden byte-identical; `tests/golden/config_flow.json` moves only by the leaves of the new page and steps, claimed. (2) `coord_all_features`: the catalog is a subset of the fields its pages show. (3) Perturbation: dropping DHW, wood, PV or a zone shrinks the catalog; the harness asserts the count moves (`D12.md` method 6). (4) An answer restating current values gives an empty review and no call of `async_update_entry`. (5) Nothing staged: `async_step_init` returns today's menu, golden unchanged.

**Class checks on the reused tail.** `_prefill_fields` and `_prefill_fits` read the row widget and current value only; P1 (`tests/finite_boundary.py`: NaN, infinity, bool-as-number, numeric strings at the parser boundary) and P2 (`tests/entities.py` "P2: one fact, one owner") run on the new calls; N-step-grid applies to slider rows: a value off the row's step grid is refused, not rounded.

## 6. Evidence plan (`fixer.md` steps 2-4)

- Synthetic fixture and failing tests in a new script *tests/assistant.py*, recorded with `./tests/derive_closures.sh --single` and committed with `tests/closures.json`; `tests/ci_budgets.json` script-run rows move by the documented two each, reason in the commit message. Cases: the section 5 matrix row by row, null controls 1-5, the never-suggestible assertion (no entity, text or listed key in any catalog), brief leaf and size checks, reason sanitising, log capture proving no payload at any level.
- Row dump for reviewers: `PYTHONPATH=tests/hastub python3` importing `config_flow` and printing page, key, widget kind and mark per `_OPTION_FIELDS` row; the marked set in section 3 is asserted against it key by key.
- `tests/config_flow_steps.py` walks the new setup entries to `create_entry`; `tests/entities.py` covers translations, placeholders, the service count and `services.yaml` arms; `tests/doc_claims.py` covers the README bullet; `tests/golden.py --record` re-records `tests/golden/config_flow.json` with its claim in `tests/golden/claimed_drift.txt`; `node tests/card.mjs`, `tests/card_drift.mjs` (claim in `tests/golden/card_claimed_drift.txt`) and `tests/card_browser.mjs` cover the tab.
- Part A adds an ai_task stub under `tests/hastub` checked against the upstream source at the typed version (`tests/README.md` stub rule), with cases: entity absent, action absent, error raised, data outside the structure, timeout.
- Mutation targets: the range refusal, the catalog membership test, each page gate, the reason sanitiser, the staging expiry and single-use pop, the admin registration, the equal-to-current filter. `tools/audit/archscore/score.py --diff` before and after each part.

## 7. Hot files, serial position, carries

Parts, serial, one pull request each: p1 core (mark, check table, *assistant.py*, the `CF` payment, tests; no user-visible surface, goldens byte-identical); p2 design C (options page, setup entry, both actions with the answer source, card section, strings, docs, disclaimers); p3 design A (entity source, ai_task stub, manifest line, A strings and capability guidance). Hot files: `CF`, `services.py`, `strings.json` and the six translations, the card file, `tests/entities.py`, `tests/closures.json`, both claim files. No group is `after` this one.

- The mixins call `_page` and `_save_or_menu` across modules; if `archscore.private_cross_module` reads that as growth, the fixer renames nothing to dodge it and reports the reading with the part. Carry: R11-AI-SETUP-ASSISTANT
- S3.2 opt-in entity-id widening is deferred with its reason (section 3). Carry: dismissed: no suggestible row consumes it
- The 3-bytes-per-token figure and the 7B guidance are cited estimates, not measurements on this prompt; the docs label them so. Carry: R11-AI-SETUP-ASSISTANT
- The study withheld an owner-only note; this note does not reconstruct it, and decision 5 stands on the code facts stated there alone.

Routed, not designed here: `decision: owner` on whether comfort and hot-water temperature rows belong in the marked set (they are user preferences the brief cannot inform; included because a chat can); unmarking them changes no shape.
