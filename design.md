# Design: R11-OPTIONS-FLOW-CONSOLIDATION (Options flow menu hierarchy consolidation), revision 2

Owner directive (`2026-12-14`, D4 UI/UX; no finder harness: owner directive). Answers `Design review: revise 199df2d1f759d0ab312178d93c76f945e403b0f3 class-open` (`design-verdict/r11-options-flow-consolidation` `9bc5830451`). Base read: `origin/main` `36117e2512a85a136f29138249daec0eb7dd6fa9` (`PR #4290`; `CF`/`SI`/`CARD`/`strings.json` unchanged from R1 base `1e98006662ec5ac48051aeb9899efa2f28e9bb51` after `#4154` `8f9ebc5534`). Predecessor branches/designs read: `R11-OWNER-SCENARIO-SAVINGS` (`PR #4298`: `origin/fix/r11-owner-scenario-savings` `2cd1d7868d14daa2092847b1e0ebcaaf4226c976`, `origin/design/r11-owner-scenario-savings` `5823e8b7472f7679bda4811ed6c82b8a9ded0d74`), `R11-AI-SETUP-ASSISTANT-P2` & `-P3` (`origin/design/r11-ai-setup-assistant` `c2f7dd7b69eaf092becf8ea31334ce0e237398c5`; Part 1 `#4271` merged), `R11-OUTSIDE-SOLAR-FORECAST-SENSOR` (`PR #4294`: `9455ac2ca925a05e04373d18d5f9701091e8363f`), `R11-OUTSIDE-HYBRID-SOURCE-P3C` (`PR #4297`: `eb42ee912ca30f5a51b612355a431dda8d34812a`), `R11-OUTSIDE-HYBRID-SOURCE-P4` (`PR #4295`: `6c87e6ea79668234ef889e8ee765e9126f9d55fb`), `R11-OUTSIDE-WOOD-MASONRY-HEATER` (`PR #4301`: `466644acbde6c7f872f357dd65c8fce6c68fcf79`), `R11-DOCS-SCREENSHOTS` (`PR #4304`: `c3e972abb0256eb7be1ca09b3f4205ed38729bbd`). `CF` is `custom_components/heatpump_optimizer/config_flow.py`; `SI` is `custom_components/heatpump_optimizer/settings_index.py`; `CARD` is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Before fixer dispatch, this note is revalidated against all merged predecessor diffs (`dev/governance/roles/designer.md` step 9).

## 1. Facts at the base (each by its command)

- `CF:1568-1611`, `CF:3444-3590`: `_OPTION_PAGES` holds 27 `_P(step, label, menu)` rows partitioned across `_TOP` (10 pages + `advanced` = 11 rows on `init`) and `_ADVANCED` (17 pages on `advanced`). `_OPTION_FIELDS` (`CF:1656-1985`) holds 258 option-field rows across 22 data pages (the remaining 5 render read-only text or handler forms).
- `CF:3537-3540`, `CF:3607`, `CF:3621`, `CF:3704`: `_save_or_menu` reads `cur_step["step_id"]` and returns to `advanced` iff `step_id in self._ADVANCED_MENU`, else `init` (when a test calls `submit(flow, step, ...)` without priming `cur_step`, `step_id` is `None` and falls back to `"init"`). `async_step_setup_overview` and `async_step_quick_setup` return to `init`; `async_step_factory_reset` (unconfirmed) returns to `advanced`. Neither `init` nor `advanced` offers a submenu Back link.
- `SI:77-90`, `SI:180-261`: `translated_menu` reads `component.heatpump_optimizer.options.step.<step_id>.menu_options.<entry>`. `_settings` (`SI:198-206`) reads only `init.menu_options.{page.menu}` (`render` `SI:180-195` prints `# menu > page` for 2 levels). `text_step` (`SI:248-261`) returns to `flow.async_step_init()`.
- Incoming Round 11 option additions:
  - `PR #4298` (`R11-OWNER-SCENARIO-SAVINGS`, `2cd1d7868d14`): adds `_P("scenario_savings", "Scenario savings", _ADVANCED)` (making 28 pages before AI assistant), 8 `CONF_SCENARIO_*` `_OPTION_FIELDS` rows (`scenario_savings_enabled`, `scenario_source`, `scenario_template`, `scenario_flat_price`, `scenario_scale`, `scenario_offset`, `scenario_entity`, `scenario_currency_factor`), `HeatPumpOptimizerOptionsFlow.async_step_scenario_savings` (calls `scenario_offer.run_options_scenario_step` -> `flow._page("scenario_savings", ...)` -> `_save_or_menu`), `_SAVES["scenario_savings"]`, `strings.json` + 6 translations (`options.step.advanced.menu_options.scenario_savings`), `27 -> 28` doc counts (`README.md`, `docs/{configuration,setup,architecture}.md`, `twenty-four` at `docs/configuration.md:313`), and `tests/config_flow_steps.py` assertions (`"scenario_savings"` inside `options_menus` `"advanced"` plus `shows_menu(r_untouched, "advanced")` and `shows_menu(r_turn_off, "advanced")`).
  - `R11-AI-SETUP-ASSISTANT-P2` & `-P3` (`c2f7dd7b69ea`): adds 1 `_OPTION_PAGES` page in `advanced` (submitted twice like `modbus_prefill`; 0 `_OPTION_FIELDS` rows), a 5-minute single-use staging pop in `async_step_init`, and the card `setup` tab section. Combined total leaves: **29** (`27` base + `1` `#4298` + `1` `P2`/`P3`).
  - `PR #4294`: adds `CONF_PV_FORECAST_ENTITIES` (`_STORED`, `when=None`) to `solar_pv` (+1 field, 0 pages).
  - `PR #4297` & `PR #4295` (`6c87e6ea79`): hybrid options reside in `building` section `hybrid`; `P4` adds `tests/config_flow_steps.py` asserting `shows_menu(_hy_menu, "advanced")`.
  - `PR #4301`: adds `_room_source_fields()` (22 `room_source_{a,b}_*` rows in section `"room_source"`) to `building`, `rs.refusal` in `_plumbing_errors` (`CF:3821`), `_room_source_preset_fill` in `_building_finish` (`CF:3851`), and `options_room_source_steps` (`shows(res, "building")`).
- `python3 tests/structure.py` at `origin/main` `36117e251`: zero headroom on `module_excess_loc 21576 <= 21576`, `class_excess_loc 16599 <= 16599`, `const_modules_over_50 4 <= 4`, `dead_methods 0 <= 0`, `dead_top_level_symbols 0 <= 0`. `CF` spans `4109` LOC (462 `.const` names; `4079` LOC in `#4298`), `HeatPumpOptimizerOptionsFlow` (`CF:3444-4080`) spans `637` LOC, and `SI` spans `261` LOC (`2` `.const` imports, well under `MODULE_LOC_LIMIT = 2000`).
- Card, doc, and string parity pins across `en`, `sv`, `de`, `fi`, `nb`, `da`: `CARD:312-315` (`advisor.step_*`), `CARD:768-785` (`setup.configure_dest`, `setup.page_*`), `CARD:19101-19102`; `tests/card.mjs:4077, 4165-4181, 4778-4783, 15105-15140`; `tests/doc_claims.py:750, 763, 1364-1365, 1444, 2406-2412, 2481, 5056-5072, 5201`; `tests/entities.py:733-761, 1292-1301, 8133-8163, 10700-10709, 10780-10794, 11368-11385, 16628-16642, 20188-20208, 20590`; `dev/audit/rounds/round4/D6/claims.py:561-606` (executed `run_always` by `tests/harness_headers.py` via `tests/run.sh:832`).

## 2. Owning seam

| Concern | Owner | Only calls it |
|---|---|---|
| Menu node registry (`_MENU_NODES`, derived `_OPTION_PAGES`, `_OPTION_MENUS`, `_TOP_MENU`, `_MENU_LABELS`), `_OPTION_FIELDS`, `_SAVES`, `_OPTIONAL_ENTITY_KEYS`, `_page_schema`, `_save_or_menu` | `CF` (`config_flow.py`) | `SI` (passed in), `services.py`, `scenario_offer.py`, incoming AI assistant (`c2f7dd7b69ea`) |
| `Menu` (`NamedTuple`), `BACK_STEP`, `BACK_LABEL`, `menu_children`, `parent_of`, `show_menu`, `menu_step`, `back_step`, `parent_menu`, multi-level `_settings` / `render`, `find_step`, `text_step` | `SI` (`settings_index.py`; takes `_MENU_NODES`/`_OPTION_MENUS` passed in, never imports `CF`) | `CF` (`HeatPumpOptimizerOptionsFlow`, `HeatPumpOptimizerConfigFlow`) |
| Card `setup` chip & `advisor` navigation strings (`STRINGS`) | `CARD` (`heatpump-optimizer-card.js`) | `tests/card.mjs`, `tests/card_drift.mjs` |

Zero new modules, zero new `const` imports in `SI`, zero edits to `scenario_offer.py`, zero changes to stored option keys or `_OPTIONAL_ENTITY_KEYS`, and zero changes to coordinator/service/actuator write paths.

## 3. Shape: Taxonomy, Mapping, Navigation UX, Translations, and Ratchet

### 3.1 Level-1 Menu (`init`, 7 entries `<= 7`), Level 2, and Level 3 Hierarchy

All **29** leaf pages (27 on `origin/main` + `scenario_savings` from `#4298` + `<ai_assistant>` from `P2`/`P3`) keep their exact `step_id`, `_OPTION_FIELDS`, `when=` predicates, `section()` groupings, and `_SAVES` cross-field checks intact. Tightly coupled `building` sections stay together so `_plumbing_errors` (`CF:3821`) and `#4295`/`#4301`/`CARD` contracts never split. Placing `scenario_savings` under `menu_savings_energy` keeps `init` at strictly 7 entries and groups all monetary/energy-price savings controls together:

```text
init (Level 1 — 7 entries)
├── menu_overview_setup      "System overview & setup"
│   ├── setup_overview       "Your system, as configured"
│   ├── quick_setup          "Quick setup"
│   ├── modbus_prefill       "Pre-fill from a heat pump device"
│   ├── <ai_assistant>       (R11-AI-SETUP-ASSISTANT-P2/P3 options page; step_id bound at revalidation)
│   ├── all_settings         "All settings as text"
│   └── back                 "Back" -> init
├── find_setting             "Find a setting"  (direct Level-1 leaf for 1-click search)
├── menu_comfort_hot_water   "Comfort & hot water"
│   ├── comfort              "Comfort and temperatures"
│   ├── away                 "Away and holiday mode"
│   ├── rooms                "Room thermometers"
│   ├── hot_water            "Hot water"
│   ├── menu_hot_water_hardware  "Hot water tank & circulation"  (Level 3)
│   │   ├── hot_water_tank   "Hot water tank and inlet"
│   │   ├── hot_water_pumps  "Hot water circulation"
│   │   └── back             "Back" -> menu_comfort_hot_water
│   └── back                 "Back" -> init
├── menu_savings_energy      "Savings, grid & solar"
│   ├── tuning               "Savings vs comfort"
│   ├── menu_grid            "Grid tariffs & fuse protection"  (Level 3)
│   │   ├── grid             "Grid peak tariff"
│   │   ├── grid_fees        "Transfer fees and contract"
│   │   ├── grid_connection  "Fuse and peak guards"
│   │   └── back             "Back" -> menu_savings_energy
│   ├── solar_pv             "Solar panels"
│   ├── scenario_savings     "Scenario savings"  (PR #4298)
│   └── back                 "Back" -> init
├── menu_heating_building    "Heating system & building"
│   ├── building             "Heating system and heat storage"
│   ├── building_preset      "Building type and emitters"
│   ├── heat_curve           "Heat curve control"
│   ├── menu_thermal_model   "Thermal model & zones (expert)"  (Level 3)
│   │   ├── thermal_model    "Thermal model (expert)"
│   │   ├── thermal_model_zones  "Two-zone model"
│   │   └── back             "Back" -> menu_heating_building
│   └── back                 "Back" -> init
├── menu_sensors             "Sensors & heat pump"
│   ├── entities             "Sensors and entities"
│   ├── entities_metering    "Power and solar sensors"
│   ├── entities_pump        "Heat pump telemetry"
│   └── back                 "Back" -> init
└── menu_learning_system     "Learning, diagnostics & reset"
    ├── learning             "Self-learning and diagnostics"
    ├── learning_features    "Advanced learning features"
    ├── factory_reset        "Reset to factory defaults"
    └── back                 "Back" -> init
```

Note on `thermal_model` title: `tests/entities.py:10700-10709` asserts across all 6 languages that `building_preset_enabled`'s `data_description` contains `options.step.thermal_model.title`. Keeping leaf `thermal_model` titled `"Thermal model (expert)"` while naming the Level-3 submenu `"Thermal model & zones (expert)"` (`menu_thermal_model`) preserves all 6 translations untouched.

### 3.2 Complete Mapping of All 29 Leaf Pages and Existing + Incoming Option Keys

Every existing and incoming option key maps to its exact leaf page (zero orphans, zero renamed keys):

| Path (L1 -> [L2 -> [L3 ->]] Leaf) | Step ID | Option keys / sections mapped (base `origin/main` + incoming R11) |
|---|---|---|
| L1 -> Overview & setup -> Overview | `setup_overview` | Read-only `describe_setup` summary (0 stored keys) |
| L1 -> Overview & setup -> Quick setup | `quick_setup` | 5 transient questions + `wood_tank_top_entity`, `wood_tank_bottom_entity` + 6 building questionnaire keys |
| L1 -> Overview & setup -> Pre-fill | `modbus_prefill` | `prefill_device` (transient), `modbus_prefill_prefix`, `prefill_offer` + 19 suggested preview keys |
| L1 -> Overview & setup -> AI assistant | `<ai_assistant>` | `P2`/`P3` (`c2f7dd7b69ea`): transient brief/paste/`ai_task` -> review (staged pop on `init` returns to `init`) |
| L1 -> Overview & setup -> All settings | `all_settings` | Read-only redacted text dump via `settings_index.render` (0 stored keys) |
| L1 -> Find a setting | `find_setting` | `setting` (transient selector/free-text match over `_OPTION_PAGES`) |
| L1 -> Comfort & HW -> Comfort | `comfort` | Sections `band` (3), `schedule` (4), `weekend` (4), `holiday` (4), `mold` (4) |
| L1 -> Comfort & HW -> Away | `away` | `away_presence_entity`, `holiday_calendar_entity`, `away_temperature`, `away_dhw_min_temperature` |
| L1 -> Comfort & HW -> Room thermometers | `rooms` | `room_temperature_entities`, `room_lift_enabled` |
| L1 -> Comfort & HW -> Hot water | `hot_water` | Sections `schedule` (4), `by_day` (7), `temperatures` (4), `legionella` (`dhw_legionella_*`) |
| L1 -> Comfort & HW -> HW tank & circ -> Tank & inlet | `hot_water_tank` | Sections `tank` (4), `inlet` (`dhw_inlet_*`), `recovery` (`greywater_recovery_effectiveness`), `disinfection` (6) |
| L1 -> Comfort & HW -> HW tank & circ -> Circulation | `hot_water_pumps` | `vvc_pump_entity`, `vvc_lead_minutes` |
| L1 -> Savings, grid & solar -> Savings vs comfort | `tuning` | Sections `weights` (3), `wear` (4), `risk` (3) |
| L1 -> Savings, grid & solar -> Grid & fuse -> Peak tariff | `grid` | 9 `peak_tariff_*` keys |
| L1 -> Savings, grid & solar -> Grid & fuse -> Transfer fees | `grid_fees` | `dso_product`, `grid_fee_{mode,fixed,rules,entity}`, `contract_fixed_price` |
| L1 -> Savings, grid & solar -> Grid & fuse -> Fuse & peak guards | `grid_connection` | `main_fuse_{amperes,phases}`, `fuse_guard_enabled`, `peak_guard_*`, `silent_mode_*` |
| L1 -> Savings, grid & solar -> Solar panels | `solar_pv` | `pv_enabled`, `pv_peak_kw`, `pv_system_efficiency`, `pv_export_price*`, `pv_production_entity`, **`PR #4294`: `pv_forecast_entities`** |
| L1 -> Savings, grid & solar -> Scenario savings | `scenario_savings` | **`PR #4298` (`2cd1d7868d14`): `scenario_savings_enabled`, `scenario_source`, `scenario_template`, `scenario_flat_price`, `scenario_scale`, `scenario_offset`, `scenario_entity`, `scenario_currency_factor`** |
| L1 -> Heating & building -> Heating system & storage | `building` | Sections `valve` (6), `buffer` (2), `plant_room` (incl. `#4154` `buffer_room_temp_entity`), `combi` (5), `wood` (15), `hybrid` (8, `PR #4295`/`#4297`), `room_source` (22 `room_source_{a,b}_*`, `PR #4301`), `circulation` (1) |
| L1 -> Heating & building -> Building type | `building_preset` | Sections `questionnaire` (6), `derivation` (`building_preset_enabled`), `climate` (4) |
| L1 -> Heating & building -> Heat curve control | `heat_curve` | `ecl110_*` (8) + `heat_curve_*` (6) |
| L1 -> Heating & building -> Thermal model -> Expert | `thermal_model` | 12 single-zone thermal/COP/power rows |
| L1 -> Heating & building -> Thermal model -> Two-zone | `thermal_model_zones` | Sections `mode` (`two_zone_mode`), `zones` (5), `split` (3) |
| L1 -> Sensors & heat pump -> Sensors & entities | `entities` | Sections `credentials` (6), `indoor` (8), `plant` (5) |
| L1 -> Sensors & heat pump -> Power & solar sensors | `entities_metering` | Sections `solar` (3), `meters` (11), `compressor` (9) |
| L1 -> Sensors & heat pump -> Heat pump telemetry | `entities_pump` | 18 telemetry/hold/fault/mode/duty rows |
| L1 -> Learning & reset -> Self-learning & diag | `learning` | 6 watchdog/learning/debug flags & scale |
| L1 -> Learning & reset -> Advanced learning | `learning_features` | Sections `weather` (4), `model` (4), `plant` (`immersion_feedback_enabled`) |
| L1 -> Learning & reset -> Reset to defaults | `factory_reset` | `scope`, `confirm` (transient) |

### 3.3 Unified Registry, Navigation Flow, Back Semantics, and Structure Ratchet

1. **Menu types and Back constants in `SI` (`settings_index.py`)**: Define `class Menu(NamedTuple): step: str; label: str; menu: str`, `BACK_STEP: Final = "back"`, `BACK_LABEL: Final = "Back"`, and menu helpers (`menu_children`, `parent_of`, `show_menu`, `menu_step`, `back_step`, `parent_menu`) in `SI` (`261` LOC, well below `MODULE_LOC_LIMIT = 2000`, unchanged at 2 `.const` imports).
2. **Single source of truth (`_MENU_NODES`) in `CF`**: Bind `_M = settings_index.Menu` alongside `_P` (`CF:1528`), and define `_MENU_NODES: Final[tuple[_P | settings_index.Menu, ...]]` listing every submenu `_M` and leaf `_P` in exact display order under its parent `menu`. Derive:
   - `_OPTION_PAGES = tuple(n for n in _MENU_NODES if isinstance(n, _P))` (29 leaves)
   - `_OPTION_MENUS = tuple(n for n in _MENU_NODES if isinstance(n, settings_index.Menu))` (9 submenus)
   - `HeatPumpOptimizerOptionsFlow._MENU_LABELS = {p.step: p.label for p in _OPTION_PAGES}`
   - `HeatPumpOptimizerOptionsFlow._TOP_MENU = tuple(n.step for n in _MENU_NODES if n.menu == "init")` (`len == 7 <= 7`)
   - Remove `_TOP`, `_ADVANCED`, `_ADVANCED_MENU`, `_ADVANCED_LABEL`, `_menu`, `async_step_advanced`, the `if step_id in self._ADVANCED_MENU:` branch, and the stale two-menu comments (`CF:1556-1567`, `CF:3455-3460`).
3. **Menu rendering & Back links in `SI`**:
   - `menu_children(nodes, menu_id, back_step=BACK_STEP, back_label=BACK_LABEL) -> dict[str, str]`: returns `{n.step: n.label for n in nodes if n.menu == menu_id}`, appending `{back_step: back_label}` iff `menu_id != "init"`.
   - `parent_of(nodes, step_id, default="init") -> str`: returns `n.menu` where `n.step == step_id`, else `default`.
   - `show_menu(flow, nodes, step_id)` / `menu_step(nodes, step_id)`: calls `translated_menu(flow.hass, "options", step_id, menu_children(nodes, step_id))` and `flow.async_show_menu(...)`.
   - `back_step(nodes, fallback="init")`: reads `cur = (getattr(flow, "cur_step", None) or {}).get("step_id")` (set by `async_show_menu` in HA and `tests/hastub/homeassistant/config_entries.py:244-245`) and awaits `parent_menu(flow, nodes, cur, fallback)`.
   - `parent_menu(flow, nodes, step_id, fallback="init")`: awaits `getattr(flow, f"async_step_{parent_of(nodes, step_id, fallback)}")()`.
4. **Return targets in `CF` & `SI`**:
   - `async_step_init`: preserves `R11-AI-SETUP-ASSISTANT-P2` staging-slot pop first; else `await settings_index.show_menu(self, _MENU_NODES, "init")`.
   - `_save_or_menu(self, user_input, step_id: str | None = None)`: resolves `src = step_id or (getattr(self, "cur_step", None) or {}).get("step_id")`, returning `await settings_index.parent_menu(self, _MENU_NODES, src)`. Passing `step_id` from `_page(step_id, ...)` (including `#4298`'s `async_step_scenario_savings` via `scenario_offer.run_options_scenario_step` -> `flow._page`), `async_step_quick_setup` (`"quick_setup"`), and `async_step_modbus_prefill` (`"modbus_prefill"`) also prevents direct unprimed test calls (`cur_step is None`) from falling back to `"init"`. When `P2`'s staged review opens from `init`, pass its staged step/return flag (`"init"`) vs normal opening (`"menu_overview_setup"`).
   - `async_step_setup_overview` (`CF:3607`), `async_step_quick_setup` untouched (`CF:3704`), `async_step_factory_reset` unconfirmed (`CF:3621`), `settings_index.text_step` (`SI:256`): each returns via `parent_menu(..., "<step_id>")` (`text_step` takes `nodes=()`/`menus=()` and falls back to `pages` via `parent_of(pages, TEXT_STEP)` -> `"menu_overview_setup"`). `find_setting` empty submit returns via `parent_of(pages, FIND_STEP)` -> `"init"`.
   - `settings_index._settings` (`SI:198-206`): accepts `menus: Sequence[Any] = ()` (`_OPTION_MENUS` passed into `text_step`), builds `menu_by_step = {m.step: m for m in menus}`, and walks `m.menu` up to `"init"` resolving `translations.get(f"component.{DOMAIN}.options.step.{m.menu}.menu_options.{m.step}") or m.label` so `render` (`SI:180-195`) emits `# L1 > L2 > Page` for Level 3 and `# L1 > Page` for Level 2.
5. **Zero budget raise (`CF` vs `SI`)**: Hosting `Menu`, `BACK_STEP`, `BACK_LABEL`, and menu/back plumbing in `SI` (`261 -> ~310` LOC, 0 excess) and removing `_TOP`/`_ADVANCED`/`_ADVANCED_MENU`/`_ADVANCED_LABEL`/`_menu`/`async_step_advanced` + stale comments in `CF` makes `CF` net `<= 0` LOC (`module_excess_loc <= 21576`) and `HeatPumpOptimizerOptionsFlow` net `<= 0` LOC (`class_excess_loc <= 16599`, `const_modules_over_50 == 4`) with zero `tests/structure_budgets.json` raise.

```text
Configure ─> init (7 entries)
  ├─ find_setting ──> match menu ──> leaf page ──[_save_or_menu]──> parent submenu
  └─ submenu (L2) ──> [submenu (L3) ──>] leaf page ──[_save_or_menu(step_id)]──> direct parent submenu
       ▲                    │                                                     │
       └──── back (L3) ─────┘                                                     │
  ▲                                                                               │
  └────────────────────────── back (L2) ──────────────────────────────────────────┘
```

### 3.4 Complete 6-Language Strings & Card `STRINGS` Plan

Every submenu `step` in `strings.json` and `translations/{en,sv,de,fi,nb,da}.json` carries matching `title == parent.menu_options[step]` (`tests/doc_claims.py:5056-5072` `menu_title_mismatches`), a concise homeowner `description`, and `menu_options` ending in `"back"` (`"back"` has no `options.step.back` entry and is skipped by `menu_title_mismatches`). `en.json` equals `strings.json` leaf-for-leaf (`tests/entities.py:10780-10794` `en_value_drift`). Move `scenario_savings` from `options.step.advanced.menu_options` to `options.step.menu_savings_energy.menu_options` preserving each language's exact `#4298` `options.step.scenario_savings.title`. Note: `"Varmesystem og bygning"` (`menu_heating_building`) and `"Sensorer og varmepumpe"` (`menu_sensors`) are intentionally shared across Norwegian Bokmål (`nb`) and Danish (`da`).

| Key | `en` (`strings.json`) | `sv` | `de` | `fi` | `nb` | `da` |
|---|---|---|---|---|---|---|
| `menu_overview_setup` | System overview & setup | Systemöversikt och installation | Systemübersicht & Einrichtung | Järjestelmän yleiskatsaus ja asennus | Systemoversikt og oppsett | Systemoversigt og opsætning |
| `menu_comfort_hot_water` | Comfort & hot water | Komfort och varmvatten | Komfort & Warmwasser | Mukavuus ja lämmin vesi | Komfort og varmtvann | Komfort og varmt vand |
| `menu_hot_water_hardware` | Hot water tank & circulation | Varmvattentank och cirkulation | Warmwasserspeicher & Zirkulation | Käyttövesivaraaja ja kierto | Varmtvannsbereder og sirkulasjon | Varmtvandsbeholder og cirkulation |
| `menu_savings_energy` | Savings, grid & solar | Besparing, elnät och sol | Einsparung, Netz & Solar | Säästö, sähköverkko ja aurinko | Besparelse, strømnett og sol | Besparelse, elnet og sol |
| `menu_grid` | Grid tariffs & fuse protection | Elnätstariffer och säkringsskydd | Netztarife & Sicherungsschutz | Sähköverkkotariffit ja sulakesuojaus | Nettleietariffer og sikringsvern | Nettariffer og sikringsbeskyttelse |
| `menu_heating_building` | Heating system & building | Värmesystem och byggnad | Heizsystem & Gebäude | Lämmitysjärjestelmä ja rakennus | Varmesystem og bygning | Varmesystem og bygning |
| `menu_thermal_model` | Thermal model & zones (expert) | Termisk modell och zoner (expert) | Thermisches Modell & Zonen (Experten) | Lämpömalli ja vyöhykkeet (asiantuntija) | Termisk modell og soner (ekspert) | Termisk modell og zoner (ekspert) |
| `menu_sensors` | Sensors & heat pump | Givare och värmepump | Sensoren & Wärmepumpe | Anturit ja lämpöpumppu | Sensorer og varmepumpe | Sensorer og varmepumpe |
| `menu_learning_system` | Learning, diagnostics & reset | Inlärning, diagnostik och återställning | Lernen, Diagnose & Zurücksetzen | Oppiminen, diagnostiikka ja nollaus | Læring, diagnostikk og tilbakestilling | Læring, diagnostik og nulstilling |
| `back` | Back | Tillbaka | Zurück | Takaisin | Tilbake | Tilbage |

**Card `STRINGS` updates (`CARD`, all 6 languages)** matching `translations/<lang>.json`:
- Replace `setup.page_advanced` with `setup.page_find_setting` (equal to `init.menu_options.find_setting`), keep `setup.page_{entities,entities_pump,building,hot_water_tank}` identical to their leaf labels, and update `setup.configure_dest` (`CARD:768-771`, `:1695`, `:2492`, `:3217`, `:3935`, `:4653`, `:19101-19102`) to interpolate `{ find: L("setup.page_find_setting") }` (`Configure → {find} (or the matching category) → the page named on the button`).
- Update `advisor.step_tuning`, `advisor.step_building`, `advisor.step_grid`, and `advisor.step_metering` (`CARD:312-315` and each language block) to full paths from `init`, preserving `advisor.step_grid`'s `, <then_word> ` second-clause grammar (`", then "` / `", sedan "` / `", dann "` / `", sitten "` / `", deretter "` / `", derefter "`) for `tests/card.mjs:15126`:
  - `advisor.step_tuning`: `Configure → <menu_savings_energy> → <tuning>`
  - `advisor.step_building`: `Configure → <menu_heating_building> → <building>`
  - `advisor.step_grid`: `Configure → <menu_savings_energy> → <menu_grid> → <grid>, <then_word> <menu_savings_energy> → <menu_grid> → <grid_connection>`
  - `advisor.step_metering`: `Configure → <menu_sensors> → <entities_metering>`

## 4. Alternatives, each with the reason it lost

1. **Keep `init` flat with top pages + one `"advanced"` submenu**: Lost: 10–12 rows on `init` violates the `<= 7` cap, and `advanced` remains an 18–19 row catch-all list.
2. **Split `building` (61 fields after `#4301`) into separate leaf pages**: Lost: `_plumbing_errors` (`CF:3821-3848`) validates `mixing_valve_mode`, `buffer_tank_volume`, `dhw_combi_tank_enabled`, `wood_furnace_enabled`, `hybrid_source_enabled`, and `room_source_*` together in one submit; splitting breaks coupled cross-field checks, `CARD` `SETUP_CONFIGURE_PAGE`, and `#4295`/`#4301` tests.
3. **Distinct per-parent back step IDs (`back_init`, ...) instead of one `async_step_back`**: Lost: adds 4+ handler attributes in `HeatPumpOptimizerOptionsFlow` (`class_excess_loc`) and 4 translation keys across 6 languages. `async_show_menu` sets `cur_step["step_id"]` in HA and `tests/hastub/homeassistant/config_entries.py:244-245`.
4. **Host `Menu`/`BACK_STEP`/`BACK_LABEL` and menu helpers in `CF` instead of `SI`**: Lost: duplicates `translated_menu` plumbing already in `SI` and consumes `CF` `module_excess_loc` / `class_excess_loc` at zero headroom (`21576 <= 21576`, `16599 <= 16599`).

## 5. D12 matrix, null controls, and sibling sites

**D12 matrix** (`tools/audit/enumerate.py d12-cells`, `tools/audit/check_scopes.py --repo . --population`):

| Axis reached | Behaviour | Invariant / refusal |
|---|---|---|
| `layout` (5 levels), `buffer`, `mixing_valve_mode` (4 levels), `combi_tank` (3 levels) | `building` under `Heating system & building` renders identical sections & `_plumbing_errors` | Coupled checks unchanged; `_save_or_menu` returns to `menu_heating_building` |
| `two_zone_mode` (3 levels), `dhw` on/off | `thermal_model_zones` under `menu_thermal_model`; `hot_water` (L2), `hot_water_tank`/`hot_water_pumps` (`menu_hot_water_hardware`) | Untouched save flips neither `two_zone_enabled` nor `dhw_enabled` |
| `wood_type`, `hybrid`, `room_source` (`#4301`) | `when=` rows on `building` toggle identically in forms & `settings_index` | `room_source_needs_input`, `room_source_entity_shared`, `hybrid_with_wood` unchanged |
| `solar_source`, PV on/off, `pv_forecast_entities` (`#4294`) | `solar_pv` under `menu_savings_energy` keeps `_pv_forecast_errors` | `_OPTIONAL_ENTITY_KEYS` includes `pv_forecast_entities` and clears to `None` |
| `scenario_savings` (`#4298`) | `scenario_savings` under `menu_savings_energy` via `scenario_offer.run_options_scenario_step` -> `_page` -> `_save_or_menu` | Save/disable returns to `menu_savings_energy`; decline store writes unchanged |
| `optional_entity` (all 56 axes + `#4294` + `#4301` + `#4298`) | Present -> suggested; cleared -> `None` only for that page's `_STORED` rows | Zero cross-page clearing (`#542`) |
| `language` (6 levels: `en`, `sv`, `de`, `fi`, `nb`, `da`) | All 9 submenus, `"back"`, `CARD` `STRINGS`, and `settings_index` breadcrumbs resolve | `< 50%` English copies per menu; `menu_title_mismatches == 0` |
| `ha_version_floor` (`2025.6.0`), `ha_version_typed` (`2026.12.2`) | `async_show_menu` and `cur_step` behave identically | Nightly `a5` multi-hop walk opens & saves every leaf unchanged |

**Null controls**: (1) Opening `init`, descending into any Level-2/Level-3 submenu, clicking `Back`, or submitting any untouched leaf page writes zero keys to `entry.data`/`entry.options` and triggers zero reloads. (2) `find_setting` empty submit returns to `init`. (3) Staged assistant slot from `CARD` still opens review from `async_step_init` directly; when absent, `init` renders the 7-entry menu.

**Sibling sites and tails** (`grep -rnE '"advanced"|async_step_advanced|_TOP_MENU|_ADVANCED_MENU|_MENU_LABELS|_OPTION_PAGES|Advanced settings|first menu|first-menu'` across `custom_components/`, `tests/`, `docs/`, `README.md`, `dev/audit/rounds/round4/D6/claims.py`):
- `SI` (`settings_index.py`): `_settings` (`SI:198-206`), `render` (`SI:180-195`), `text_step` (`SI:248-261`), `find_step` (`SI:218-245`, docstring `:225`).
- `CARD`: `advisor.step_{tuning,building,grid,metering}` (`CARD:312-315` + 5 lang blocks), `setup.configure_dest` and `setup.page_*` (`CARD:768-785`, `:1695`, `:2492`, `:3217`, `:3935`, `:4653`, `:19101-19102`).
- `tests/card.mjs`: `:4077` (`/Advanced settings/.test(dest)` -> `/Find a setting/.test(dest)`), `:4165-4181` (`SETUP_CONFIGURE_PAGE` checked against all menus reachable from `init` excluding `"back"`), `:4778-4783` (update `Wood-stove timing` `:4778`, `Fuse size` `:4779`, `Compressor frequency` `:4780`, and `Price of a degree` `:4783` to exact new `Configure → ...` paths), `:15105-15140` (generalize path walker across arbitrary-depth menus from `init`, excluding `"back"` and `_OPTION_MENUS` submenu IDs from leaf checks while preserving `advisor.step_grid`'s `/,\s*\S+\s+/` `, then ...` split).
- `tests/doc_claims.py`: `:750, 763` (`check_two_zone_field_labels_and_placement` README literal `**Advanced settings → ...**` and `_bad_para` null control -> `**Heating system & building → Thermal model & zones (expert) → ...**`), `:1364-1365, 1444` (`options_pages == 29`, `editable_options_pages == 27`, difference `== 2`), `:2406-2412` (`check_option_labels` walking all menus from `"init"`, excluding `"back"` and submenu steps), `:2481` (docstring example updated while keeping `.split("→")[-1]`), `:5056-5072, 5201` (`menu_title_mismatches` verifies every submenu `title` across 6 languages, skipping `"back"`).
- `dev/audit/rounds/round4/D6/claims.py:561-606` (executed `run_always` via `tests/harness_headers.py`): `:563-564` walk `_opt_step` recursively from `"init"` instead of indexing `_opt_step["advanced"]` (`KeyError`); `:570-577` (`C26`, `C27`) verify `29` pages; `:586-598` (`C28`) update regex/label from `"(\w+) on the first menu, and (\w+) more behind"` (`AttributeError`) to match `docs/configuration.md:307`'s 7-entry top menu and 29 total pages; `:599-606` (`C29`) update `"behind two menus"` label to match `docs/architecture.md:123`; regenerate `dev/audit/rounds/round4/D6/claims.{json,md}` (`dirty_registers` clean) and update `claims.py` `EXPECTED` header counts if needed.
- `tests/config_flow_steps.py`:
  - `options_menus` (`:1888-1964`): verify 7-entry `init` (`len <= 7`) and all Level-2/Level-3 submenus ending in `"back"` (incl. `"scenario_savings"` under `menu_savings_energy` from `#4298` and `<ai_assistant>` under `menu_overview_setup`).
  - `shows_menu(..., "advanced")` sites -> owning submenu: `rooms` (`:1752, 1785` -> `menu_comfort_hot_water`), `entities_pump` (`:1834` -> `menu_sensors`), `entities` (`:2279, 2359, 2384, 2403, 4072, 4084, 4096, 4178, 9072, 9104` -> `menu_sensors`), `building` (`:2420, 2490, 2554, 2722, 2782, 2799` + `P4` `6c87e6ea79` `:2864` -> `menu_heating_building`), `thermal_model` / `thermal_model_zones` (`:2851, 2864, 2880` -> `menu_thermal_model`), `building_preset` (`:2948, 2966` -> `menu_heating_building`), `solar_pv` (`:2980` -> `menu_savings_energy`), `learning` (`:2993` -> `menu_learning_system`), `heat_curve` (`:3006, 3034` -> `menu_heating_building`), `grid_fees` (`:4747` -> `menu_grid`), `grid_connection` (`:9020` -> `menu_grid`), plus `#4298` `2cd1d7868d14` `scenario_savings_flow_checks` (`shows_menu(r_untouched, ...)` `:10165` and `shows_menu(r_turn_off, ...)` `:10242` -> `menu_savings_energy`).
  - `shows_menu(..., "init")` sites -> owning submenu: `setup_overview` (`:1999` -> `menu_overview_setup`), `comfort` (`:2010` -> `menu_comfort_hot_water`), `hot_water` (`:2036, 2058, 2071, 4221, 4272, 4320, 4350` -> `menu_comfort_hot_water`), `away` (`:2149` -> `menu_comfort_hot_water`), `tuning` (`:2108` -> `menu_savings_energy`), `grid` (`:2122, 3781, 3809, 4058`, plus `self_check` `:6079` -> `menu_grid`), `entities_metering` (`:4027, 4041` -> `menu_sensors` once `_save_or_menu` receives `step_id`), **`modbus_prefill` (`:7225, 7283, 7432, 7550, 8326, 8343` -> `menu_overview_setup`)**, **`quick_setup` (`:7988, 8039` -> `menu_overview_setup`; update `:7862` top-menu tail check)**, **`find_setting` (`:9786` empty submit -> stays `"init"`)**, and **`all_settings` (`:9817` submit -> `menu_overview_setup`; `:9855` check `menu_overview_setup.title` in `init` and `all_settings.title` in `menu_overview_setup`)**.
  - Plus `registry_drives_every_page` (`:5086`: exclude `"init"`, `"back"`, `{m.step for m in _OPTION_MENUS}`, and any staged review step), `menu_label_translations` (`:5635`), and `options_settings_text_layout` (`:9989-10004`: walk `menu_of` parent chain up to `"init"` for `# L1 > L2 > Page` / `# L1 > Page`, replacing `"# Advanced settings > "` check).
- `tests/entities.py`: `:733-761` (`_page_labels` recursively from `"init"` excluding `"back"` and submenu keys, matching `len(_OPTION_PAGES) == 29` and `docs/configuration.md`), `:1292-1301` (`docs/architecture.md` `29`), `:8133-8163` (acyclic reachability, `len(_TOP_MENU) <= 7`, Back round-trip), `:11368-11385` (`init` + `_OPTION_MENUS` 6-language parity), `:16628-16642` (`solar_pv` returns to `menu_savings_energy`), `:20188-20208, 20590`.
- `tests/features.py:15599-15601, 15657-15661` (`factory_reset` unconfirmed returns to `"menu_learning_system"` and appears in `menu_learning_system.menu_options` across 6 languages).
- `tests/golden.py:1277-1281` (capture `pages["_menu"]` for `"init"` + every step in `_OPTION_MENUS`); update `tests/golden/config_flow.json`, `tests/golden/claimed_drift.txt`, `tests/card_drift.mjs`, `tests/golden/card_claimed_drift.txt` (`setup_*` and `advisor_*` snapshots).
- `tests/nightly_ha.py:1038-1042` (`option_step_ids` = `"init"` + `_OPTION_MENUS` IDs + `_OPTION_PAGES`, excluding `"back"`), `:1249-1251` (update `option_resubmit` docstring: `setup_overview`/`all_settings` -> `menu_overview_setup`, `find_setting` -> `init`, `factory_reset` -> `menu_learning_system`), `:1906-1931` (`_async_open_options_step` navigates multi-hop parent chain from `"init"`, `_async_check_a5_options` skips resubmit on `"init"` and all `_OPTION_MENUS` steps).
- `docs/configuration.md:9, 204, 307-351, 423-425, 517, 1400-1401` (update `"29 pages"`, `docs/configuration.md:313` `"twenty-three"` -> verified post-`#4298`/AI-assistant `after_save` count `24` or `25`, replace `First menu`/`Advanced settings` tables with unified 3-level hierarchy covering all 29 leaves, replace all `"first menu"`/`"first-menu"`/`"advanced pages"`/`"behind two menus"` prose), `docs/setup.md:178-181, 310-314, 324` (replace `#4304`'s `"last of the ten pages on the first menu, just above **Advanced settings**"` and `"first menu"`/`"everyday pages"` prose with **System overview & setup → Quick setup**), `docs/architecture.md:123` (`29 option pages in a 3-level menu tree`), `docs/dashboard-card.md:797, 810, 951-952`, `docs/heat-curve.md:107-108`, `docs/how-it-works.md:789-790, 1267-1268`, `docs/index.html:566`, `README.md:514-519, 548, 724, 953-960` (`menu of 29 pages — 27 with fields to fill in plus two read-only pages`).
- Tails & classes: `menu_step`/`back_step`/`parent_menu` read `hass.config.language`, `cur_step`, and `_MENU_NODES`, writing nothing; classes checked: `P2`, `I5`, `N-untranslated-splice`, `N-vocabulary-drift`, `N-copy-style`, `N-orphan-doc`, `N-structure-blind`.

## 6. Evidence plan (`fixer.md` steps 2–4)

- **Failing tests first**:
  - `tests/config_flow_steps.py`: assert `len(Flow._TOP_MENU) <= 7` and `len(top["menu_options"]) <= 7`; verify every Level-2 and Level-3 submenu renders its ordered keys ending in `"back"` and `async_step_back` returns to its exact parent (`cur_step` -> `parent_of`); verify `_save_or_menu` returns to each page's direct parent across Level 1 (`find_setting`), Level 2 (`comfort`, `building`, `solar_pv`, `scenario_savings`, `learning`), Level 3 (`hot_water_tank`, `grid`, `thermal_model`), `setup_overview`, `all_settings`, `modbus_prefill`, `quick_setup`, and unconfirmed `factory_reset`; verify `settings_index` multi-level headings `# L1 > L2 > Page` and `# L1 > Page`.
  - `tests/entities.py`: acyclic tree reachability (depth `<= 3`, zero orphaned/duplicate leaves, `len(_TOP_MENU) <= 7`, `len(_OPTION_PAGES) == 29`), all-menu 6-language parity, `README.md`/`docs/configuration.md` table coverage.
  - `tests/card.mjs`: generalize `setup.page_*` and `advisor.step_*` checks to walk multi-level menus from `"init"` across all 6 languages while excluding `"back"` and preserving `advisor.step_grid`'s `, <then_word> ` split.
- **Goldens, claims, and D6 register**: extend `tests/golden.py:1277-1281` to capture `"_menu"` for `"init"` + all `_OPTION_MENUS`; regenerate `tests/golden/config_flow.json` with `tests/golden/claimed_drift.txt`; run `node tests/card_drift.mjs` and claim `setup_*`/`advisor_*` drift in `tests/golden/card_claimed_drift.txt`; run `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py` to regenerate `dev/audit/rounds/round4/D6/claims.{json,md}` cleanly.
- **Verification commands**: `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py`, `PYTHONPATH=tests/hastub python3 tests/entities.py`, `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`, `PYTHONPATH=tests/hastub python3 tests/features.py`, `PYTHONPATH=tests/hastub python3 tests/golden.py`, `PYTHONPATH=tests/hastub:custom_components:tests python3 tests/harness_headers.py`, `node tests/card.mjs`, `node tests/card_drift.mjs`, `node tests/card_browser.mjs`, `PYTHONPATH=tests/hastub python3 tests/structure.py`, `PYTHONPATH=tests/hastub python3 tools/audit/archscore/score.py --diff`, `python3 tests/mutation_table.py --scope changed --base origin/main` (covers `tests/mutation_ledger/killed_by/config_flow.py/` records for `async_step_advanced`, `async_step_init`, and `_save_or_menu`), and `GATE_SCOPE=auto ./tests/run.sh` plus `./tests/run.sh --all` (or `GATE_SCOPE=full ./tests/run.sh`) for full suite parity.
- **Mutation targets**: `_TOP_MENU` filter in `CF`, `parent_of` / `back_step` / `parent_menu` in `SI`, `menu_children` `"back"` attachment (`menu_id != "init"`), `_settings` multi-hop ancestor join in `SI`, and `tests/card.mjs` multi-hop path walker.

## 7. Hot files, serial position, and carries

**Serial position**: Strictly after all `after` dependencies (`#4154` and `#4271` merged; `#4294`, `#4295`, `#4297`, `#4298` `R11-OWNER-SCENARIO-SAVINGS`, `#4301`, `#4304`, `R11-AI-SETUP-ASSISTANT-P2`, `R11-AI-SETUP-ASSISTANT-P3`), and before `R11-DOCS-TRUTH-AUDIT` and `R11-CLOSEOUT-BRANCH-CLEANUP`.
**Hot files** (`origin/handoff/audit-r11-roster` `80dce1b91`): `CF`, `SI`, `CARD`, `strings.json`, the 6 `translations/*.json`, `tests/{config_flow_steps,entities,doc_claims,features,golden,nightly_ha}.py`, `tests/{card,card_drift}.mjs`, `tests/golden/{config_flow.json,claimed_drift.txt,card_claimed_drift.txt}`, `dev/audit/rounds/round4/D6/claims.{py,json,md}`, `README.md`, `docs/{architecture,configuration,dashboard-card,heat-curve,how-it-works,setup}.md`, `docs/index.html`, plus any touched `tests/mutation_ledger/killed_by/config_flow.py/` pin files from `mutation_table.py`.

- Revalidate before fixer dispatch (`designer.md` step 9) against merged `#4294`, `#4295`, `#4297`, `#4298`, `#4301`, `#4304`, and `R11-AI-SETUP-ASSISTANT-P2`/`-P3` diffs: bind the AI assistant `step_id` into `menu_overview_setup`, preserve `async_step_init`'s staging-slot pop and staged-review return to `"init"`, confirm `docs/configuration.md:313` `after_save` page count (`24` vs `25`), and update `#4295`/`#4298`/`#4301` `tests/config_flow_steps.py` parent-menu assertions (`"advanced"` -> `"menu_heating_building"` / `"menu_savings_energy"`). Carry: R11-OPTIONS-FLOW-CONSOLIDATION
- Re-verify card `advisor`/`setup` and `setup` flow screenshots in `docs/img/card/` and `docs/img/setup/` after `R11-OPTIONS-FLOW-CONSOLIDATION` merges, refreshing any image depicting the pre-consolidation `init` or `Advanced settings` menu, and confirm `tree_count_facts()` prose counts in `README.md` and `docs/configuration.md`. Carry: R11-DOCS-TRUTH-AUDIT
