R11-DOCS-TRUTH-AUDIT part 2: the user docs, README and blueprints read against `origin/main` plus the handed-off predecessor heads (early start, owner ruling 2026-12-18T06:31Z), each confirmed false or stale claim corrected, and the card's Setup-page screenshots re-rendered for the consolidated options menu. Part 1 merged as #4328. Docs, README, `docs/index.html`, the D6 register and two card PNGs only; no production or test-code line.

## Head

Head measured: `ce76e47d0a125f07c173dfbd154088f24bbaaea5`, on `origin/main` `2f8bf99881`.

Branch: `origin/main` `4c2abc55d1`, then the predecessor heads merged in this order, then `origin/main` `2f8bf99881` (which carries #4324) merged in.

Audited predecessor heads (FINISH RULE: a later delta check re-reads only `git diff <head below> <new head>` of each):
- #4324 options flow: `e7d54695782c4afffe97d4f58668f8d3e35af966`, now merged as `2f8bf998816f4b9902052054afa004facd88423a`. `git diff --stat e7d54695 2f8bf998 -- README.md docs/ blueprints/` prints nothing, and `e7d54695` is an ancestor of `2f8bf998`, so no delta is owed for it.
- wood heater P2 (stacks #4301): `19644267e6cd0125468edb84b7ed57bb80da664f`.
- two-tank P2 (stacks #4333): `ba2494d8d898797c910a9229a35c97800921bf7a`.
- #4341 card startup: `88a9de2396da69c07dfbeb4be4adc689878f7d54`.
- #4339 holiday band: `17971e40a30347a6db64c70969c96fc4bf1d7142`.

Merge conflicts, resolved by union on the reading surface (brief: "resolve by union and record it"). The wood heater P2 and two-tank P2 heads conflict with `main` itself (#4298 scenario savings, the hybrid settlement), not with each other's docs:
- `coordinator.py` hybrid replay: main's `_hybrid_replayed`/settlement shape kept, the room-source heat (`room_source.interval_kw`) passed through as an optional trailing argument; `room_source.freeze_fields(...)` kept beside main's `reading=`/`interval=` fields.
- `optimizer.py`: `_settlement_caps(..., room_heat_kw=...)` plus main's `source_price` line; the two-tank head's tuple form of the capped/uncapped pair.
- `entry_config.py`, `config_flow.py` imports and fields, card i18n `health.input_*` keys, `tests/finite_boundary.py` store rows: both sides' entries kept.
- `tests/golden/claimed_drift.txt`: main's `coord_*` and `legionella_*` claims kept, one `config_flow` line naming both groups; `tests/golden/config_flow.json` takes main's side and is not re-recorded here (each predecessor's own merge records it).
- `README.md` Removal: the two-tank head's "22 files" and its suffix list.
These resolutions are the predecessors' to make at their own merges; this branch's own commits touch only the files listed under Figures.

Corrections, each confirmed by a second read-only verifier against the cited code before it was edited:
- **`docs/configuration.md`**
  - Setup "Temperature settings" table: the weekend and holiday rows are removed. `config_flow.async_step_temperature` offers exactly seven fields, none weekend or holiday; a sentence now points to Comfort and temperatures.
  - The refusal sentence names the band check too (`comfort_band.py`, `comfort_outside_band`), and that weekend and holiday pairs get the same checks on the options page, the holiday pair exempt from the lower edge (`floored=False`).
  - "Heat pump COP loss at max power" moves from the setup "Thermal model & optimization" table (the wizard `thermal` step does not ask it; `_NAMEPLATE_DEFAULTS` is COP, max and min power only) to the Thermal model (expert) table, carrying its explanation. Its Default cell reads "zero (no loss)": the field's default renders as `<computed>` to `doc_claims.default_agrees`, which refuses a digit there.
  - The two-zone switch is on **Two-zone model** (`_F("thermal_model_zones", CONF_TWO_ZONE_MODE, ...)`), not Thermal model (expert).
  - "three groups hold a further group": `_MENU_NODES` nests `_HOT_WATER_KIT`, `_GRID` and `_THERMAL`.
  - The "Heating system and heat storage" menu row lists every `options.step.building` section (`valve`, `buffer`, `plant_room`, `combi`, `wood`, `hybrid`, `circulation`, `room_source`).
  - `set_thermal_parameters`: `dhw_windows`/`dhw_tank_volume` on an entry with no hot water are refused (`services._refuse_presence_without_tank`), not "validated but not stored"; and the zone-layout refusals (`_refuse_zone_fields_on_one_zone` over `thermal_model.TWO_ZONE_FIELDS`, `_refuse_house_fields_on_two_zones` over `SINGLE_ZONE_HOUSE_FIELDS`) are documented.
- **`docs/heat-curve.md`**: the page holds fourteen settings (`_F("heat_curve", ...)`: 8 + 3 + 3 shown only `when=_heat_curve_persistent`), not eleven.
- **`docs/how-it-works.md`**
  - Tank ceiling: `min(70 °C, setpoint)` outside a cycle (`thermal_model.dhw_max_temp`), `min(70 °C, max(setpoint, legionella temp))` on a cycle step (`dhw_hard_max_temp`).
  - Away and holiday: the holiday-profile calendar selects the holiday comfort pair, day hours and hot-water windows (`CONF_HOLIDAY_*`); away still wins.
- **`docs/dashboard-card.md`**: the overlay has five tabs including **Health** (`tab("health", ...)`); the editor offers **Show scenario savings column** when `editorHasScenarioSavings(hass, cfg)` is true.
- **`docs/setup.md`**: the device pre-fill page shows a field per suggestion `modbus_prefill.infer` returns, which can exceed the six the table lists.
- **`docs/architecture.md`**: the current floor is 2025.6.0 (`hacs.json`).
- **`README.md`**
  - Diagnostics redaction names the three entities redacted by key whatever their domain (`diagnostics.AWAY_ENTITY_KEYS`).
  - Scenario savings, room heat sources (`const.ROOM_SOURCE_STORED_KINDS`, `ROOM_SOURCE_INSTANT_KINDS`) and the holiday calendar's own comfort band are named in "What it does".
  - `docs/index.html` quotes the two changed README sentences, as its `data-src` check requires.
- **Card screenshots** (carries e428384f, d4dc0a54): `docs/img/card/setup-{dark,light}.png` re-rendered with `HPO_PAGES_OUT=<dir> node tests/card_browser.mjs` on this tree. The committed images read "choose Configure → Advanced settings → the page named on the button"; the re-render reads "Configure → Find a setting (or the matching group)". `advisor-{dark,light}.png` re-render byte-identical, so unchanged. `pages.json` re-rendered byte-identical (`cmp`), so width, height and structure hash hold.
- **Closure**: `tests/features_dhw.py`'s closure re-recorded with `tests/derive_closures.sh --single tests/features_dhw.py` (130 files); `ci_predict.py` had predicted it `UNDER-SCOPED` on the stacked tree, and now prints `no closures, fast, governance or instrument red predicted against 2f8bf998816f`.
- **D6 register**: `claims.json`/`claims.md` regenerated; C82/C83 now read 22 files, C31 110 Range rows, C108 114 links.

## Mutation proof

The diff adds no production or test-code line: its own commits (`git diff --stat cca7e49dd4 7117eabb91`, plus `tests/closures.json` in `ce76e47d0a`) touch `README.md`, `docs/*.md`, `docs/index.html`, two `docs/img/card/*.png` and the D6 register. There is no line for `mutant_run.py --list` to draw. The checks that read the edited text did detect wrong edits during the work (see Null control).

## Null control

- `tests/doc_claims.py` at the intermediate head with the README edited but `docs/index.html` not yet: `2 of 475 checks FAILED` — `every data-src claim is in its section of the reader documents` (the two changed README sentences) and `every surface has its home` (`heat_pump_cop_partload_derate`: Default cell '0'). After the `index.html` and Default-cell fixes: `ALL 475 checks PASSED`. The check reads the edited files, so a pass is not vacuous.
- Screenshot claim: `cmp` of the re-rendered `advisor-*.png` against the committed ones reports identical, the `setup-*.png` pair differs; the same renderer on the same tree is the control that the difference is the hint text, not renderer noise. `docs/img/setup/01-first-screen.png` re-rendered (`node docs/img/setup/render_first_screen.mjs`) at the same 1360x1906 with the same fields and was reverted, not committed.
- Each correction's code citation above is the result that would have read otherwise had the doc been true.

## Figures

Measured at head `ce76e47d0a125f07c173dfbd154088f24bbaaea5` on `origin/main` `2f8bf99881` (`date -u`: 2026-12-18T07:12Z):
- `PYTHONPATH=tests/hastub:tests:custom_components python3 tests/doc_claims.py`: `ALL 475 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`: `RESULT claims_false=0`.
- `node tests/md_tables.mjs`: `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`.
- `node tests/card_browser.mjs` (after `tests/plan_view.py`): `ALL BROWSER CHECKS PASSED`.
- `python3 tests/closure.py select --diff cca7e49dd4` (this branch's own delta): scope `tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`, `tests/md_tables.mjs`, `tests/plan_view.py`, `tests/card_drift.mjs`. Against the merge base the scope is `MODE: FULL` because a predecessor head changes `tests/closure.py`.
- Audit: six read-only agents over slices README; `configuration.md` 1-1000; `configuration.md` 1000-end; `dashboard-card.md`; `how-it-works.md` + `heat-curve.md`; the rest (`setup.md`, `automations.md`, `ecl110.md`, `architecture.md`, `CONTRIBUTING.md`, `index.html`, `DISCLAIMER.md`, `ROADMAP.md`, five blueprints). Then two verifier passes. The findings not corrected are listed under Forward-carry with their reason.

## Red checks

- `tests / mutation` (predicted): its unpinned sites are the predecessor lines listed under Unpinned sites; this part adds no production line, so no cheaper detector is owed here.
- `budget-raise-gate` (predicted by `prepr.sh`): the stacked wood heater P2 / two-tank P2 heads raise `tests/structure_budgets.json` `module_excess_loc` 21593 -> 21603. This part's own commits touch no budget file and no `.py` file. The raise is answered by that predecessor's own owner approval at its merge; once it merges, the line leaves this branch's diff against `main`. Cheaper detector: none owed by this part, which adds no measured code.

## Unpinned sites

This part's own delta adds no production line. `prepr.sh` step 7d lists 178 sites, all in `custom_components/heatpump_optimizer/` lines the stacked predecessor heads add (`coordinator.py`, `dhw_planner.py`, `valve_store.py`, among others). None is this part's. Each:

- `custom_components/heatpump_optimizer/coordinator.py:977 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/coordinator.py:980 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/coordinator.py:980 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/coordinator.py:997 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/coordinator.py:997 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/coordinator.py:4553 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/coordinator.py:5357 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/dhw_planner.py:1415 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/dhw_planner.py:1453 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/dhw_planner.py:1745 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/dhw_planner.py:1758 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:43 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:176 CMP_BOUND*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:176 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:178 CLAMP_DROP*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:178 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:183 CLAMP_DROP*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:183 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:183 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:279 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:279 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:293 CMP_BOUND*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:293 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:297 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/external_heat.py:300 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:46 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:132 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:138 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:139 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:142 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:144 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:154 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:154 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:173 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:175 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:175 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:175 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:177 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:177 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:183 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:185 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:185 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:189 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:198 CMP_BOUND*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:209 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:212 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:212 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:214 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:225 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:225 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:233 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:237 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:256 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:257 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:260 CMP_BOUND*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:260 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:263 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:267 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:267 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:268 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:272 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:272 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:274 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:274 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:278 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:286 CMP_BOUND*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:286 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:425 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:427 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:427 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:428 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:428 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:428 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:430 CMP_BOUND*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:443 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:443 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:459 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:461 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:463 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_lift.py:465 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_meter.py:351 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_meter.py:351 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/flow_meter.py:353 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/hybrid_source.py:415 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/hybrid_source.py:415 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/hybrid_source.py:416 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/hybrid_source.py:419 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/optimizer.py:1244 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/process_plant.py:294 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:69 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:70 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:71 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:72 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:74 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:75 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:76 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:78 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:280 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:282 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:283 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:284 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:418 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:506 CLAMP_DROP*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:511 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:513 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:516 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:516 CMP_BOUND*3`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:516 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:520 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:535 CMP_BOUND*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:535 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:537 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:542 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:542 CMP_BOUND*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:542 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:547 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:550 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:550 CMP_BOUND*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:550 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:554 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:555 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:681 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:684 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:684 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:687 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:688 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:700 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:702 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:704 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:710 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:712 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/room_source.py:714 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/services.py:1159 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/services.py:1159 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2271 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2535 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2616 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2618 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2694 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2705 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2705 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2712 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2719 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2720 CLAMP_DROP*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:2721 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:3400 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:3400 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:3658 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:3658 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:3658 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:3659 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:3660 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/thermal_model.py:4384 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:38 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:46 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:46 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:49 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:49 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:55 CONST`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:70 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:75 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:75 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:76 CLAMP_DROP*2`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:77 CLAMP_DROP*3`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:77 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:83 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:96 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:96 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:105 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:118 BOOLOP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:118 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:120 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:124 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:136 CMP_BOUND`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:136 GUARD_OFF`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:138 CLAMP_DROP`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge
- `custom_components/heatpump_optimizer/valve_store.py:138 RETURN_DEL`: predecessor-owned (stacked head), dispositioned on its own pull request; leaves this diff at its merge

## Forward-carry

- `docs/img/setup/03-menu.png`, `04-quick-setup.png`, `08-setup-overview.png` and the other setup captures: the tree has no producer for them (only `01-first-screen.png` has `render_first_screen.mjs`), and this seat has no live Home Assistant to capture the consolidated menu. Carry: dismissed: no producer in the tree and no live Home Assistant in a cloud seat; a hand capture from a running install is owed
- `how-it-works.md` "five candidate profiles": the "flat half-headroom guess" is a start of the hot-water path (`_dhw_space_starts`), not the space-only one (`_space_only_starts`), and the count varies with two-zone and wood cover; not corrected because the post-dedup count was not executed. Carry: dismissed: unmeasured, the count needs `_unique_starts` run per install class
- Room-source firing picker: `config_flow._flag_entity()` offers `topology.FLAG_DOMAINS` (includes `sensor`) while `docs/configuration.md` names three domains and `inputs.FLAG_DOMAINS` omits `sensor`; which one the reader honours was not measured. Carry: dismissed: unmeasured, the reader's behaviour for a `sensor` flag is not established
- `how-it-works.md` has no section for the second heat source; `docs/configuration.md` documents it on its own page. Carry: dismissed: covered by docs/configuration.md

## Friction

- fixer.md: contradiction: the early start stacks unmerged predecessor heads (wood heater P2 `19644267e6`, two-tank P2 `ba2494d8d8`) on `main`, which they do not merge onto cleanly (union resolutions under Head), and `prepr.sh` then reads their production diff as this part's: `tests/structure.py` `class_excess_loc 16449 > 16447` and `dead_top_level_symbols 1 > 0`, the budget raise `module_excess_loc 21593 -> 21603` (no `## Raise justification` this part can write), and 178 unpinned sites; this part's own commits change no `.py` file. Carry: dismissed: clears when the predecessors merge and leave this diff
- fixer.md: cost: `tests/mutation_table.py --pin-killed --base origin/main` drew the predecessors' lines on the stacked tree and was stopped by PID after 6.5 min; `tests/entities.py` there prints `789 unpinned site(s) against max_unpinned_sites=779` for the same reason. Carry: dismissed: no production line in this part's own delta

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
