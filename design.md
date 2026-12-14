# Design: R11-OPTIONS-FLOW-CONSOLIDATION (Options flow menu hierarchy consolidation)

Owner directive (`2026-12-14`, D4 UI/UX; no finder harness: owner directive). Base read: `origin/main` `1e98006662ec5ac48051aeb9899efa2f28e9bb51` (`PR #4154` `8f9ebc5534` merged). Incoming Round 11 predecessors read at their branch/design heads: `origin/design/r11-ai-setup-assistant` `c2f7dd7b69eaf092becf8ea31334ce0e237398c5` (`R11-AI-SETUP-ASSISTANT-P2` & `-P3`), `origin/fix/r11-outside-solar-forecast-sensor` `9455ac2ca925a05e04373d18d5f9701091e8363f` (`PR #4294`), `origin/fix/r11-outside-hybrid-source-p3c` `eb42ee912ca30f5a51b612355a431dda8d34812a` (`PR #4297`), `origin/fix/r11-outside-hybrid-source-p4` `72302d372700a08ab742bba535c8a99bc85d4f76` (`PR #4295`), `origin/fix/r11-outside-wood-masonry-heater` `466644acbde6c7f872f357dd65c8fce6c68fcf79` (`PR #4301`), plus `R11-DOCS-SCREENSHOTS` (`PR #4304`). `CF` is `custom_components/heatpump_optimizer/config_flow.py`; `SI` is `custom_components/heatpump_optimizer/settings_index.py`; `CARD` is `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`. Before fixer dispatch, this note is revalidated against all merged predecessor diffs (`dev/governance/roles/designer.md` step 9).

## 1. Facts at the base (each by its command)

- `CF:1568-1611`, `CF:3461-3590`: `_OPTION_PAGES` holds 27 `_P(step, label, menu)` rows partitioned across `_TOP` (10 pages + `advanced` = 11 rows on `init`) and `_ADVANCED` (17 pages on `advanced`). `_OPTION_FIELDS` (`CF:1656-1985`) holds 258 option-field rows across 22 data pages (already including `CONF_BUFFER_ROOM_TEMP_ENTITY` from `#4154`, 8 `CONF_HYBRID_SOURCE_*` rows from `P3B`, and 1 dynamic `questionnaire` row expanding `building_preset`'s 6 questions; the remaining 5 `_OPTION_PAGES` render read-only text or handler forms).
- `CF:3537-3540`, `CF:3607`, `CF:3621`, `CF:3704`: `_save_or_menu` returns to `advanced` iff `step_id in self._ADVANCED_MENU`, else `init`. `async_step_setup_overview` and `async_step_quick_setup` (untouched) return to `init`; `async_step_factory_reset` (unconfirmed) returns to `advanced`. Neither `init` nor `advanced` offers a submenu Back link.
- `SI:77-90`, `SI:180-262`: `translated_menu` reads `component.heatpump_optimizer.options.step.<step_id>.menu_options.<entry>`. `_settings` (`SI:204`) reads only `init.menu_options.{page.menu}` (`render` prints `# menu > page` for 2 levels). `text_step` (`SI:256`) returns to `flow.async_step_init()`.
- Incoming Round 11 option additions:
  - `PR #4294`: adds `CONF_PV_FORECAST_ENTITIES` (`_STORED`, `when=None`) to `solar_pv` and `_pv_forecast_errors` to `_SAVES["solar_pv"]` (+1 field, 0 pages).
  - `PR #4297` & `PR #4295`: hybrid options already reside in `building` section `hybrid`; `P3C` adds sensor strings, `P4` adds `tests/config_flow_steps.py` assertions expecting `shows_menu(_hy_menu, "advanced")`.
  - `PR #4301`: adds `_room_source_fields()` (22 `room_source_{a,b}_*` rows in group `"room_source"`) to `building` (39 `main` + 22 `room_source` = 61 `_F` rows across 8 collapsible sections), `rs.refusal` in `_plumbing_errors` (`CF:3821`), `_room_source_preset_fill` in `_building_finish` (`CF:3851`), and `options_room_source_steps` in `tests/config_flow_steps.py`.
  - `R11-AI-SETUP-ASSISTANT-P2` & `-P3` (`c2f7dd7b69ea`): adds 1 `_OPTION_PAGES` page in `advanced` (submitted twice like `modbus_prefill`; 0 `_OPTION_FIELDS` rows), a 5-minute single-use staging pop in `async_step_init`, and the card `setup` tab section.
- `python3 tests/structure.py`: `CF` exceeds `MODULE_LOC_LIMIT`, `HeatPumpOptimizerOptionsFlow` exceeds `GOD_CLASS_LOC_LIMIT`, and `const_modules_over_50` sits at zero headroom (`CF` is over 50; `SI` has 2 `.const` imports and sits far below `MODULE_LOC_LIMIT`).
- Card and string parity pins across `en`, `sv`, `de`, `fi`, `nb`, `da`: `CARD:312-315` (`advisor.step_*`), `CARD:768-785` (`setup.configure_dest`, `setup.page_*`), and `CARD:19101` (`setup.configure_dest`); `tests/card.mjs:4165-4181` checks `SETUP_CONFIGURE_PAGE` against `en.options.step.advanced.menu_options`; `tests/card.mjs:15111-15140` checks `"setup.page_"` and `"advisor.step_"` across all card languages; `tests/doc_claims.py:2406-2412` checks `check_option_labels` on `("init", "advanced")`; `tests/doc_claims.py:5056-5072` runs `menu_title_mismatches`; `tests/entities.py:733-761` checks `_page_labels` across `init`/`advanced`, `README.md`, and `docs/configuration.md`; `tests/entities.py:1292-1301` checks `_OPTION_PAGES` against `docs/architecture.md`; `tests/entities.py:8133-8163` and `tests/entities.py:11368-11385` check `_TOP_MENU`/`_ADVANCED_MENU`; `tests/entities.py:10780-10794` runs `en_value_drift`.

## 2. Owning seam

| Concern | Owner | Only calls it |
|---|---|---|
| Menu graph (`_MENU_NODES`, derived `_OPTION_PAGES`, `_OPTION_MENUS`, `_TOP_MENU`, `_MENU_LABELS`), `_OPTION_FIELDS`, `_SAVES`, `_OPTIONAL_ENTITY_KEYS`, `_page_schema`, `_save_or_menu` | `CF` (`config_flow.py`) | `SI` (passed in), `services.py`, incoming AI assistant handler (`c2f7dd7b69ea`) |
| Menu translation/rendering, `menu_step`, `back_step`, `parent_of`, multi-level breadcrumbs (`_settings` / `render`), `find_step`, `text_step` | `SI` (`settings_index.py`; takes `_MENU_NODES` passed in, never imports `CF`) | `CF` (`HeatPumpOptimizerOptionsFlow`, `HeatPumpOptimizerConfigFlow`) |
| Card `setup` chip & `advisor` navigation strings (`STRINGS`) | `CARD` (`heatpump-optimizer-card.js`) | `tests/card.mjs`, `tests/card_drift.mjs` |

Zero new modules, zero new `const` imports in `SI`, zero changes to stored option keys or `_OPTIONAL_ENTITY_KEYS`, and zero changes to coordinator/service/actuator write paths.

## 3. Shape: Taxonomy, Mapping, Navigation UX, Translations, and Ratchet

### 3.1 Level-1 Menu (`init`, 7 entries `<= 7`), Level 2, and Level 3 Hierarchy

All 28 leaf pages (27 on `main` + 1 AI setup assistant page from `P2`/`P3`) keep their existing `step_id`, `_OPTION_FIELDS`, `when=` predicates, `section()` groupings, and `_SAVES` cross-field checks intact. Tightly coupled sections inside `building` (`valve`, `buffer`, `plant_room`, `combi`, `wood`, `hybrid`, `room_source`, `circulation`) stay together on `building` so `_plumbing_errors` (`CF:3821`) and `CARD`'s `SETUP_CONFIGURE_PAGE` / `PR #4295` / `PR #4301` contracts are never split.

```text
init (Level 1 — 7 entries)
├── menu_overview_setup      "System overview & setup"
│   ├── setup_overview       "Your system, as configured"
│   ├── quick_setup          "Quick setup"
│   ├── modbus_prefill       "Pre-fill from a heat pump device"
│   ├── <ai_assistant>       (R11-AI-SETUP-ASSISTANT-P2/P3 options page; step_id confirmed at revalidation)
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

Note on `thermal_model` title: `tests/entities.py:10700-10709` asserts across all 6 languages that `building_preset_enabled`'s `data_description` contains `options.step.thermal_model.title`. Keeping leaf `thermal_model` titled `"Thermal model (expert)"` while naming the Level-3 submenu `"Thermal model & zones (expert)"` (`menu_thermal_model`) avoids disturbing every translation of `building_preset_enabled`.

### 3.2 Complete Mapping of All Existing + Incoming Option Keys

Every existing and incoming option key maps to its exact leaf page (zero orphans, zero renamed keys):

| Path (L1 -> [L2 -> [L3 ->]] Leaf) | Step ID | Option keys / sections mapped (existing `main` + incoming R11) |
|---|---|---|
| L1 -> Overview & setup -> Overview | `setup_overview` | Read-only `describe_setup` summary (0 stored keys) |
| L1 -> Overview & setup -> Quick setup | `quick_setup` | 5 transient house questions + `wood_tank_top_entity`, `wood_tank_bottom_entity` + 6 building questionnaire keys |
| L1 -> Overview & setup -> Pre-fill | `modbus_prefill` | `prefill_device` (transient), `modbus_prefill_prefix`, `prefill_offer` + 19 suggested preview keys |
| L1 -> Overview & setup -> AI assistant | `<ai_assistant>` | Incoming `P2`/`P3` (`c2f7dd7b69ea`): transient prompt/brief + paste/`ai_task` entity selector -> review (staged `hass.data` pop on `init` opens review directly) |
| L1 -> Overview & setup -> All settings | `all_settings` | Read-only redacted text dump via `settings_index.render` (0 stored keys) |
| L1 -> Find a setting | `find_setting` | `setting` (transient selector/free-text match over `_OPTION_PAGES`) |
| L1 -> Comfort & HW -> Comfort | `comfort` | Sections `band` (`target_temperature`, `min_temperature`, `max_temperature`), `schedule` (`comfort_temp_day/night`, `day_start/end_hour`), `weekend` (4), `holiday` (4), `mold` (`mold_guard_enabled`, `indoor_humidity_entity`, `thermal_bridge_frsi`, `mold_floor_breach_margin`) |
| L1 -> Comfort & HW -> Away | `away` | `away_presence_entity`, `holiday_calendar_entity`, `away_temperature`, `away_dhw_min_temperature` |
| L1 -> Comfort & HW -> Room thermometers | `rooms` | `room_temperature_entities`, `room_lift_enabled` |
| L1 -> Comfort & HW -> Hot water | `hot_water` | Sections `schedule` (`dhw_schedule_enabled`, `dhw_windows`, `holiday_dhw_windows`, `dhw_windows_by_day`), `by_day` (`dhw_windows_mon..sun`), `temperatures` (`dhw_min_temperature`, `dhw_idle_min_temperature`, `dhw_setpoint`, `dhw_setpoint_entity`), `legionella` (`dhw_legionella_*`) |
| L1 -> Comfort & HW -> HW tank & circ -> Tank & inlet | `hot_water_tank` | Sections `tank` (`dhw_tank_volume`, `dhw_daily_consumption`, `dhw_cooling_rate`, `shower_flow_lpm`), `inlet` (`dhw_inlet_*`), `recovery` (`greywater_recovery_effectiveness`), `disinfection` (6 keys) |
| L1 -> Comfort & HW -> HW tank & circ -> Circulation | `hot_water_pumps` | `vvc_pump_entity`, `vvc_lead_minutes` |
| L1 -> Savings, grid & solar -> Savings vs comfort | `tuning` | Sections `weights` (`price_weight`, `comfort_weight`, `optimization_interval`), `wear` (`compressor_cycling_cost`, `compressor_replacement_cost`, `compressor_rated_starts`, `wear_autotune_enabled`), `risk` (`price_risk_lambda`, `confidence_margins_enabled`, `price_tiles_enabled`) |
| L1 -> Savings, grid & solar -> Grid & fuse -> Peak tariff | `grid` | `peak_tariff_enabled`, `peak_tariff_price_per_kw`, `peak_tariff_peaks_averaged`, `peak_tariff_window_minutes`, `peak_tariff_months`, `peak_tariff_hours`, `peak_tariff_weekdays_only`, `peak_tariff_offpeak_factor`, `peak_tariff_distinct_days` |
| L1 -> Savings, grid & solar -> Grid & fuse -> Transfer fees | `grid_fees` | `dso_product`, `grid_fee_mode`, `grid_fee_fixed`, `grid_fee_rules`, `grid_fee_entity`, `contract_fixed_price` |
| L1 -> Savings, grid & solar -> Grid & fuse -> Fuse & peak guards | `grid_connection` | `main_fuse_amperes`, `main_fuse_phases`, `fuse_guard_enabled`, `peak_guard_enabled`, `peak_guard_margin_kw`, `silent_mode_windows`, `silent_mode_power_fraction` |
| L1 -> Savings, grid & solar -> Solar panels | `solar_pv` | `pv_enabled`, `pv_peak_kw`, `pv_system_efficiency`, `pv_export_price`, `pv_export_price_entity`, `pv_production_entity`, **incoming `PR #4294`: `pv_forecast_entities`** |
| L1 -> Heating & building -> Heating system & storage | `building` | Sections `valve` (6), `buffer` (`buffer_tank_volume`, `buffer_max_temperature`), `plant_room` (`tank_room_temperature`, **`#4154` `buffer_room_temp_entity`**), `combi` (5), `wood` (15), `hybrid` (8, **`PR #4295`/`#4297`**), **`room_source` (22 keys: `room_source_{a,b}_{kind,zone,surface_entity,power_entity,flag_entity,surface_coeff,firing_kwh,burn_hours,decay_hours,factor,rated_kw}`, incoming `PR #4301`)**, `circulation` (`space_circulation_pump_entity`) |
| L1 -> Heating & building -> Building type | `building_preset` | Sections `questionnaire` (`building_structure`, `building_era`, `building_foundation`, `heated_area_m2`, `upper_floor_emitter`, `lower_floor_emitter`), `derivation` (`building_preset_enabled`), `climate` (`window_area`, `solar_heat_gain_coefficient`, `wind_sensitivity_factor`, `rain_heat_loss_multiplier`) |
| L1 -> Heating & building -> Heat curve control | `heat_curve` | `ecl110_*` (8) + `heat_curve_*` (6) |
| L1 -> Heating & building -> Thermal model -> Expert | `thermal_model` | `house_thermal_mass`, `house_heat_loss_coefficient`, `slab_thermal_mass`, `slab_heat_transfer`, `heat_pump_cop_nominal`, `heat_pump_max_power`, `heat_pump_min_power`, `compressor_modulation`, `heat_pump_cop_partload_derate`, `heat_pump_cop_map`, `heat_pump_cop_map_includes_defrost`, `cop_learning_enabled` |
| L1 -> Heating & building -> Thermal model -> Two-zone | `thermal_model_zones` | Sections `mode` (`two_zone_mode`), `zones` (5), `split` (3) |
| L1 -> Sensors & heat pump -> Sensors & entities | `entities` | Sections `credentials` (`price_source`, `tibber_token`, `price_entity`, `price_vat`, `price_surcharge`, `weather_entity`), `indoor` (`indoor_temp_entity`, `outdoor_temp_entity`, `space_setpoint_*`, `flow_min_lift_k`, `flow_heat_c`, `frost_hold*`), `plant` (`heat_pump_switch_entity`, `dhw_temp_entity`, `buffer_tank_temp_entity`, `floor_return_temp_entity`, `lower_floor_temp_entity`) |
| L1 -> Sensors & heat pump -> Power & solar sensors | `entities_metering` | Sections `solar` (`solar_radiation_entity`, `solar_forecast_source`, `solar_location`), `meters` (11), `compressor` (9) |
| L1 -> Sensors & heat pump -> Heat pump telemetry | `entities_pump` | `heat_pump_mode_entity`, `no_cooling_circuit`, `pump_duty_mode`, `mode_leg_heat_min_minutes`, `mode_leg_dhw_min_minutes`, `space_hysteresis_entity`, `dhw_hysteresis_entity`, `heat_pump_{defrost,online,fault}_entity`, `heat_pump_fault_text_entities`, `fault_hold`, `heat_pump_{backup_heater,duty,dhw_booster,capacity_limited,supply_temp,return_temp}_entity` |
| L1 -> Learning & reset -> Self-learning & diag | `learning` | `staleness_watchdog_enabled`, `staleness_max_age_scale`, `comfort_learning_enabled`, `system_identification_enabled`, `price_prior_enabled`, `debug_collect_enabled` |
| L1 -> Learning & reset -> Advanced learning | `learning_features` | Sections `weather` (4), `model` (4), `plant` (`immersion_feedback_enabled`) |
| L1 -> Learning & reset -> Reset to defaults | `factory_reset` | `scope`, `confirm` (transient) |

### 3.3 Unified Registry, Navigation Flow, and Back Semantics

1. **Single source of truth (`_MENU_NODES`)**: In `CF`, define `class _M(NamedTuple): step: str; label: str; menu: str` alongside `_P` (`CF:1528`), `_BACK_STEP: Final = "back"`, `_BACK_LABEL: Final = "Back"`, and `_MENU_NODES: Final[tuple[_P | _M, ...]]` listing every submenu `_M` and leaf `_P` in exact menu display order under its parent `menu`. Derive:
   - `_OPTION_PAGES = tuple(n for n in _MENU_NODES if isinstance(n, _P))`
   - `_OPTION_MENUS = tuple(n for n in _MENU_NODES if isinstance(n, _M))`
   - `HeatPumpOptimizerOptionsFlow._MENU_LABELS = {p.step: p.label for p in _OPTION_PAGES}`
   - `HeatPumpOptimizerOptionsFlow._TOP_MENU = tuple(n.step for n in _MENU_NODES if n.menu == "init")` (`len <= 7`)
   - Remove `_TOP`, `_ADVANCED`, `_ADVANCED_MENU`, `_ADVANCED_LABEL`.
2. **Menu rendering & Back links in `SI`**:
   - `menu_children(nodes, menu_id, back_step="back", back_label="Back") -> dict[str, str]`: returns `{n.step: n.label for n in nodes if n.menu == menu_id}`, appending `{back_step: back_label}` whenever `menu_id != "init"`.
   - `parent_of(nodes, step_id, default="init") -> str`: returns `n.menu` for matching `n.step == step_id`, else `default`.
   - `show_menu(flow, nodes, step_id, back_step="back", back_label="Back")` / `menu_step(nodes, step_id, ...)`: calls `translated_menu(flow.hass, "options", step_id, menu_children(...))` and `flow.async_show_menu(...)`.
   - `back_step(nodes, fallback="init")`: reads `cur = (getattr(flow, "cur_step", None) or {}).get("step_id")` (set by `async_show_menu` in HA and `tests/hastub/homeassistant/config_entries.py:244-245`) and awaits `getattr(flow, f"async_step_{parent_of(nodes, cur, fallback)}")()`.
3. **Return targets in `CF` & `SI`**:
   - `async_step_init`: preserves `R11-AI-SETUP-ASSISTANT-P2` staging-slot pop first; when nothing is staged, calls `settings_index.show_menu(self, _MENU_NODES, "init")`.
   - `_save_or_menu` (`CF:3537`): looks up `parent = settings_index.parent_of(_MENU_NODES, step_id)` and calls `await getattr(self, f"async_step_{parent}")()` (when `P2`'s staged review runs from `init`, `step_id` is either a separate review step outside `_MENU_NODES` -> defaults to `"init"`, or uses a stored origin when opened from `init` vs `menu_overview_setup`).
   - `async_step_setup_overview` (`CF:3607`), `async_step_quick_setup` untouched (`CF:3704`), `async_step_factory_reset` unconfirmed (`CF:3621`), `settings_index.text_step` (`SI:256`): each returns to its own direct parent menu (`parent_of(_MENU_NODES, step_id)` via `getattr(flow, f"async_step_{parent}")()`, falling back to `async_step_init()` if `flow` lacks `_MENU_NODES` context); `find_setting` empty submit returns to `"init"`.
   - `settings_index._settings` (`SI:204`): given `menus: Sequence[Any] = ()` (`_OPTION_MENUS` passed into `text_step`), resolves each submenu's translated label `translations.get(f"component.{DOMAIN}.options.step.{m.menu}.menu_options.{m.step}") or m.label` and walks up `m.menu` until `"init"` so `render` (`SI:190`) prints `# L1 > L2 > Page` for Level 3 and `# L1 > Page` for Level 2.

```text
Configure ─> init (7 entries)
  ├─ find_setting ──> match menu ──> leaf page ──[_save_or_menu]──> parent submenu
  └─ submenu (L2) ──> [submenu (L3) ──>] leaf page ──[_save_or_menu(Menu)]──> direct parent submenu
       ▲                    │                                                     │
       └──── back (L3) ─────┘                                                     │
  ▲                                                                               │
  └────────────────────────── back (L2) ──────────────────────────────────────────┘
```

### 3.4 Complete 6-Language Strings & Card `STRINGS` Plan

Every submenu `step` in `strings.json` and `translations/{en,sv,de,fi,nb,da}.json` carries matching `title == parent.menu_options[step]` (`tests/doc_claims.py:5056-5072` `menu_title_mismatches`), a short homeowner-friendly `description`, and `menu_options` ending in `"back"`. `en.json` equals `strings.json` leaf-for-leaf (`tests/entities.py:10780-10794` `en_value_drift`).

| Key | `en` (`strings.json`) | `sv` | `de` | `fi` | `nb` | `da` |
|---|---|---|---|---|---|---|
| `menu_overview_setup` | System overview & setup | Systemöversikt och installation | Systemübersicht & Einrichtung | Järjestelmän yleiskatsaus ja asennus | Systemoversikt og oppsett | Systemoversigt og opsætning |
| `menu_comfort_hot_water` | Comfort & hot water | Komfort och varmvatten | Komfort & Warmwasser | Mukavuus ja lämmin vesi | Komfort og varmtvann | Komfort og varmt vand |
| `menu_hot_water_hardware` | Hot water tank & circulation | Varmvattentank och cirkulation | Warmwasserspeicher & Zirkulation | Käyttövesivaraaja ja kierto | Varmtvannsbereder og sirkulasjon | Varmtvandsbeholder og cirkulation |
| `menu_savings_energy` | Savings, grid & solar | Besparing, elnät och sol | Einsparung, Netz & Solar | Säästö, sähköverkko ja aurinko | Besparelse, strømnett og sol | Besparelse, elnet og sol |
| `menu_grid` | Grid tariffs & fuse protection | Elnätstariffer och säkringsskydd | Netztarife & Sicherungsschutz | Sähköverkkotariffit ja sulakesuojaus | Nettleietariffer og sikringsvern | Nettariffer og sikringsbeskyttelse |
| `menu_heating_building` | Heating system & building | Värmesystem och byggnad | Heizsystem & Gebäude | Lämmitysjärjestelmä ja rakennus | Varmesystem og bygning | Varmesystem og bygning |
| `menu_thermal_model` | Thermal model & zones (expert) | Termisk modell och zoner (expert) | Thermisches Modell & Zonen (Experten) | Lämpömalli ja vyöhykkeet (asiantuntija) | Termisk modell og soner (ekspert) | Termisk model og zoner (ekspert) |
| `menu_sensors` | Sensors & heat pump | Givare och värmepump | Sensoren & Wärmepumpe | Anturit ja lämpöpumppu | Sensorer og varmepumpe | Sensorer og varmepumpe |
| `menu_learning_system` | Learning, diagnostics & reset | Inlärning, diagnostik och återställning | Lernen, Diagnose & Zurücksetzen | Oppiminen, diagnostiikka ja nollaus | Læring, diagnostikk og tilbakestilling | Læring, diagnostik og nulstilling |
| `back` | Back | Tillbaka | Zurück | Takaisin | Tilbake | Tilbage |

**Card `STRINGS` updates (`CARD`, all 6 languages)** matching `translations/<lang>.json`:
- Replace `setup.page_advanced` with `setup.page_find_setting` (equal to `init.menu_options.find_setting`), keep `setup.page_{entities,entities_pump,building,hot_water_tank}` identical to their leaf labels, and update `setup.configure_dest` (`CARD:769-771`, `:19102`) to reference `{find}` (`Find a setting` in each language) or the matching category instead of `{advanced}` (`Advanced settings`).
- Update `advisor.step_tuning`, `advisor.step_building`, `advisor.step_grid`, and `advisor.step_metering` (`CARD:312-315`) in all 6 languages to full paths from `init`:
  - `advisor.step_tuning`: `Configure → <menu_savings_energy> → <tuning>`
  - `advisor.step_building`: `Configure → <menu_heating_building> → <building>`
  - `advisor.step_grid`: `Configure → <menu_savings_energy> → <menu_grid> → <grid>, then <menu_savings_energy> → <menu_grid> → <grid_connection>`
  - `advisor.step_metering`: `Configure → <menu_sensors> → <entities_metering>`

**Structure ratchet discipline (`CF` vs `SI`)**: Removing `_TOP`, `_ADVANCED`, `_ADVANCED_MENU`, `_ADVANCED_LABEL`, `_menu`, `async_step_advanced`, and the `if step_id in self._ADVANCED_MENU:` branch inside `HeatPumpOptimizerOptionsFlow`, while hosting `menu_step`, `back_step`, `menu_children`, `parent_of`, and multi-level breadcrumbs in `SI` (`settings_index.py`, well below `MODULE_LOC_LIMIT`, unchanged at 2 `.const` imports) keeps `HeatPumpOptimizerOptionsFlow` net `<= 0` LOC (`class_excess_loc` non-increasing) and `CF` net `<= 0` LOC (`module_excess_loc` non-increasing, no `tests/structure_budgets.json` raise needed).

## 4. Alternatives, each with the reason it lost

1. **Keep `init` flat with top pages + one `"advanced"` submenu**: Lost: 10–11 rows on `init` violates the `<= 7` cap, and `advanced` remains an 18-row catch-all list.
2. **Split `building` (61 fields after `#4301`) into separate leaf pages (`valve`, `buffer`, `wood`, `hybrid`, `room_source`)**: Lost: `_plumbing_errors` (`CF:3821-3848`) validates `mixing_valve_mode`, `buffer_tank_volume`, `dhw_combi_tank_enabled`, `wood_furnace_enabled`, `hybrid_source_enabled`, and `room_source_*` together in one submit; splitting breaks coupled cross-field checks, breaks `CARD` `SETUP_CONFIGURE_PAGE` / `ADVISOR_OPT_IN_STEP`, and breaks `#4295`/`#4301` tests. Collapsible `section()` + `when=` already keeps unconfigured sections collapsed.
3. **Distinct per-parent back step IDs (`back_init`, `back_menu_comfort_hot_water`, ...) instead of a single `async_step_back`**: Lost: adds 4 extra handler attributes inside `HeatPumpOptimizerOptionsFlow` (`class_excess_loc`) and 4 translation keys across 6 languages. `async_show_menu` already sets `cur_step["step_id"]` in both HA and `tests/hastub/homeassistant/config_entries.py:245`, and `_save_or_menu` already relies on it (`CF:3537`).
4. **Keep menu rendering/navigation helpers in `CF` instead of `SI`**: Lost: duplicates `translated_menu` plumbing already placed in `SI` by `#4256` and consumes `CF` `module_excess_loc` / `class_excess_loc` where headroom is zero.

## 5. D12 matrix, null controls, and sibling sites

**D12 matrix** (`tools/audit/enumerate.py d12-cells`, `tools/audit/check_scopes.py --repo . --population`):

| Axis reached | Behaviour | Invariant / refusal |
|---|---|---|
| `layout` (5 levels), `buffer`, `mixing_valve_mode` (4 levels), `combi_tank` (3 levels) | `building` under `Heating system & building` renders identical sections & `_plumbing_errors` | Coupled valve/combi/hybrid/wood/room_source checks unchanged; `_save_or_menu` returns to `menu_heating_building` |
| `two_zone_mode` (3 levels), `dhw` on/off | `thermal_model_zones` under `Thermal model & zones (expert)`, `hot_water` (L2), `hot_water_tank`/`hot_water_pumps` (L3) | Untouched page save flips neither `two_zone_enabled` nor `dhw_enabled` |
| `wood_type`, `hybrid`, `room_source` (`#4301`) | `when=` rows on `building` toggle identically in forms and `settings_index` | `room_source_needs_input`, `room_source_entity_shared`, `hybrid_with_wood` unchanged |
| `solar_source`, PV on/off, `pv_forecast_entities` (`#4294`) | `solar_pv` under `Savings, grid & solar` keeps `_pv_forecast_errors` | `_OPTIONAL_ENTITY_KEYS` includes `pv_forecast_entities` and clears to `None` |
| `optional_entity` (all 56 + `pv_forecast_entities` + `room_source_*`) | Present -> suggested; cleared -> `None` only for that page's `_STORED` rows | Zero cross-page clearing (`#542`) |
| `language` (6 levels: `en`, `sv`, `de`, `fi`, `nb`, `da`) | All 9 new submenus, `"back"`, `CARD` `STRINGS`, and `settings_index` breadcrumbs resolve per language | `< 50%` English copies per translated menu; `menu_title_mismatches == 0` |
| `ha_version_floor` (`2025.6.0`), `ha_version_typed` (`2026.12.2`) | `async_show_menu` and `cur_step` behave identically at both versions | Nightly `a5` multi-hop walk opens and saves every leaf unchanged |

**Null controls**: (1) Opening `init`, descending into any Level-2/Level-3 submenu, clicking `Back`, or submitting any untouched leaf page writes zero keys to `entry.data`/`entry.options` and triggers zero reloads. (2) `find_setting` empty submit returns to `init`. (3) Staged assistant slot from `CARD` still opens review from `async_step_init` directly; when absent, `init` renders the 7-entry menu.

**Sibling sites and tails** (`grep -rn '"advanced"\|async_step_advanced\|_TOP_MENU\|_ADVANCED_MENU\|_MENU_LABELS\|_OPTION_PAGES'` across `custom_components/`, `tests/`, `docs/`):
- `SI` (`settings_index.py`): `_settings` (`SI:204`), `text_step` (`SI:256`).
- `CARD`: `advisor.step_tuning` .. `advisor.step_metering` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:312-315`, `setup.configure_dest` and `setup.page_*` at `:768-785`, `:19101`. In tests, `tests/card.mjs:4165-4181` checks `SETUP_CONFIGURE_PAGE`; `tests/card.mjs:15111-15140` checks `"setup.page_"` and `"advisor.step_"` across arbitrary-depth menus reachable from `init` excluding `"back"`.
- `tests/config_flow_steps.py`: `options_menus` (`:1888-1960`), `registry_drives_every_page` (`:5086`: exclude submenu steps + `"init"` + `"back"` + staged review), `menu_label_translations` (`:5635`), `options_quick_setup` (`:7862`), `options_settings_text_layout` (`:9989-10004`: verify `# L1 > L2 > Page` headings), plus every `shows_menu(result, "advanced")` / `"init"` check updated to each page's owning submenu (including `P4` `:2851` and `#4301`).
- `tests/entities.py`: `:733-761` (`_page_labels`, `README.md`, `docs/configuration.md` across all menus); `:1292-1301` (`_OPTION_PAGES` count in `docs/architecture.md`); `:8133-8163` (`_TOP_MENU`/`_ADVANCED_MENU`, replaced with full acyclic tree + `len(_TOP_MENU) <= 7` + Back round-trip assertions); `:11368-11385` (`menu_options` order & 6-language translation parity across `init` and `_OPTION_MENUS`); `:16628-16642` (parent menu return); `:20188-20208`, `:20590`.
- `tests/doc_claims.py:2406-2412` (`check_option_labels` walking all menus from `init` instead of `("init", "advanced")`); `:1364-1365`, `:1444` (`options_pages`, `editable_options_pages` invariant unchanged by menu hierarchy; `R11-AI-SETUP-ASSISTANT-P2` accounts for its own page).
- `tests/features.py:15599-15601` (`_fr_cancel`, `"advanced"`) and `tests/features.py:15657-15661` (`factory_reset`, `_ADVANCED_MENU` -> `"menu_learning_system"`).
- `tests/golden.py:1277-1281` (capture `pages["_menu"]` for `"init"` + every step in `_OPTION_MENUS`); update `tests/golden/config_flow.json`, `tests/golden/claimed_drift.txt`, `tests/card_drift.mjs`, `tests/golden/card_claimed_drift.txt`.
- `tests/nightly_ha.py:1038-1042` (`option_step_ids` includes `"init"` + submenu IDs + `_OPTION_PAGES`), `:1906-1931` (`_async_open_options_step` navigates multi-hop parent path from `"init"` to `step`).
- `docs/configuration.md` (`#changing-settings-later`, `:307-351`, `:204`, `:425`, `:517`), `docs/setup.md` (`:178-181`), `docs/architecture.md` (`:123`), `docs/dashboard-card.md` (`:797, 810, 951-952`), `docs/heat-curve.md` (`:107-108`), `docs/how-it-works.md` (`:789-790, 1267-1268`), `docs/index.html` (`:566`), `README.md` (`:514-518, 548, 724, 953-960`).
- Tails & classes: `menu_step`/`back_step` read `hass.config.language`, `cur_step`, and `_MENU_NODES`, writing nothing; classes checked: `P2`, `I5`, `N-untranslated-splice`, `N-vocabulary-drift`, `N-copy-style`, `N-orphan-doc`, `N-structure-blind`.

## 6. Evidence plan (`fixer.md` steps 2-4)

- **Failing tests first**:
  - `tests/config_flow_steps.py`: assert `len(Flow._TOP_MENU) <= 7` and `len(top["menu_options"]) <= 7`; verify every Level-2 and Level-3 submenu renders its ordered keys ending in `"back"` and `async_step_back` returns to its exact parent (`cur_step` -> `_MENU_PARENTS`); verify `_save_or_menu` returns to each page's direct parent across Level 1 (`find_setting`), Level 2 (`comfort`, `building`, `solar_pv`, `learning`), and Level 3 (`hot_water_tank`, `grid`, `thermal_model`), plus `setup_overview`, `all_settings`, untouched `quick_setup`, and unconfirmed `factory_reset`; verify `settings_index` multi-level headings `# L1 > L2 > Page`.
  - `tests/entities.py`: replace two-bucket check with acyclic tree reachability (depth <= 3, zero orphaned pages, zero duplicate pages, `len(_TOP_MENU) <= 7`), all-menu 6-language translation parity, and `README.md`/`docs/configuration.md` table coverage.
  - `tests/card.mjs`: generalize `setup.page_*` and `advisor.step_*` checks to walk the multi-level menu graph from `init` across all 6 languages.
- **Goldens & claims**: extend `tests/golden.py:1277-1281` to capture all `"_menu"` entries (`menu_options`); regenerate `tests/golden/config_flow.json` with `tests/golden/claimed_drift.txt` (`claim-files.md`), run `node tests/card_drift.mjs` and claim `setup`/`advisor` string moves in `tests/golden/card_claimed_drift.txt`.
- **Full verification commands**: `python3 tests/config_flow_steps.py`, `python3 tests/entities.py`, `python3 tests/doc_claims.py`, `python3 tests/features.py`, `python3 tests/golden.py`, `node tests/card.mjs`, `node tests/card_drift.mjs`, `node tests/card_browser.mjs`, `python3 tests/structure.py`, `python3 tools/audit/archscore/score.py --diff`, and `tests/run.sh` (with Linux `tests/closures.json` verified if any test imports change).
- **Mutation targets**: `_TOP_MENU` filter in `CF`, `parent_of` and `back_step` parent lookup in `SI`, `menu_children` `"back"` attachment (`menu_id != "init"`), `_settings` multi-hop ancestor join in `SI`, and `tests/card.mjs` multi-hop path walker.

## 7. Hot files, serial position, and carries

**Serial position**: After all `after` dependencies (`#4154` merged, `#4294`, `#4297`, `#4295`, `#4301`, `R11-AI-SETUP-ASSISTANT-P2`, `R11-AI-SETUP-ASSISTANT-P3`, `R11-DOCS-SCREENSHOTS`), and before `R11-DOCS-TRUTH-AUDIT` and `R11-CLOSEOUT-BRANCH-CLEANUP`.
**Hot files**: Roster currently lists `CF`, `strings.json`, the 6 `translations/*.json`, `tests/config_flow_steps.py`, `tests/golden/config_flow.json`, `docs/configuration.md`, `docs/setup.md`. By section 5, the fixer also edits `SI`, `CARD`, `tests/card.mjs`, `tests/card_drift.mjs`, `tests/entities.py`, `tests/doc_claims.py`, `tests/features.py`, `tests/golden.py`, `tests/nightly_ha.py`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, `README.md`, `docs/architecture.md`, `docs/dashboard-card.md`, `docs/heat-curve.md`, `docs/how-it-works.md`, `docs/index.html`; orchestrator admits these file additions/overlaps before fixer dispatch.

- Revalidate before fixer dispatch (`designer.md` step 9) against merged `R11-AI-SETUP-ASSISTANT-P2`/`-P3` and `#4294`/`#4295`/`#4297`/`#4301` diffs: bind the exact AI assistant `step_id` into `menu_overview_setup`, preserve `async_step_init`'s staging-slot pop and staged-review return to `init`, and update `#4295`/`#4301` `tests/config_flow_steps.py` parent-menu assertions (`"advanced"` -> `"menu_heating_building"`). Carry: R11-OPTIONS-FLOW-CONSOLIDATION
- Re-verify card `advisor`/`setup` and `setup` flow screenshots in `docs/img/card/` and `docs/img/setup/` after `R11-OPTIONS-FLOW-CONSOLIDATION` merges, refreshing any image depicting the pre-consolidation `init` or `Advanced settings` menu, and confirm `tree_count_facts()` prose counts in `README.md` and `docs/configuration.md`. Carry: R11-DOCS-TRUTH-AUDIT
