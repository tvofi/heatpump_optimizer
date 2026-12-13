# Design: R11-OWNER-SCENARIO-SAVINGS (architect note, decision 0014)

Base: `5d7d53fc118936428d112fc2c6d959c2def87896` (`origin/main` at dispatch).  
Predecessor: `After: R11-AI-SETUP-ASSISTANT` (design `c2f7dd7b69eaf092becf8ea31334ce0e237398c5`, PR `#4271` open/not yet merged at base; the fixer re-validates `config_flow.py` `_SAVES` / `_registry_step` anchors against merged `main` per `designer.md` step 9 before coding).  
Verdicts addressed: Round 1 `91409fd86f3e5ee0518e4081078dbdfd20f3db8a` (revising `4bfadb30cd1ef69c2548352ded8a5bf5406ae7ba`) and Round 2 `41a5cd4e95de3070279bcaaa77ea4d738b419eff` (revising `4a623816ffd772232b047fa194f3802deb4ae870`).  
External reference: `tvofi/ha-nuclear-whatif` at `3ea867485a80910f5563cdaff0584c62fa1d7314` (HA domain `nuclear_whatif`, repository `ha-nuclear-whatif`).  
Evidence: Owner ask + 2026-12-13 `APPROVED ADDITION` (no finder harness; synthetic fixture specified in §6 and committed under `dev/audit/harnesses/`).

---

## 1. What the tree allows, and what that decides

The ledger stores **monthly aggregates only**. `add_savings_settlement` (`ledger.py:417`) books each settled interval's kWh priced at `spot + grid_fee`; no per-interval price/power history exists in `.storage/`.

**Decision (`D1`, routed to owner in §4):** scenario lines book **at settlement alongside the primary savings lines over the exact same intervals**. The scenario price is captured when `_pending_prediction` (`coordinator.py:9829`) captures `"spot_price"` (`coordinator.py:9849`). The column therefore accumulates from enablement forward, starting with a partial open month.

**Hypothetical & counterfactual semantics:** the kWh basis is unchanged (executed consumption, metered or planned when unmetered, plus the primary's thermostat baseline). Only the interval electricity price changes. The column does **not** show what the optimizer would have saved had it planned against scenario prices, because schedules and thermal storage trajectories would also change. User-facing copy, the Savings tab, and docs state this explicitly and label all scenario inputs and outputs **hypothetical and counterfactual**.

---

## 2. Owning seam and dependency direction

- **Owner of savings accounting: `ledger.py`** (`seam: grid` in `tests/seam_map.json`). The shared savings-row definition (`build_savings_row` and module-level `_fuel_columns`) moves out of `MonthlyLedger` (`ledger.py:559-646`) into **module scope in `ledger.py`** beside `savings_months`. Both the primary `MonthlyLedger.savings_months` and the scenario row merger call `ledger.build_savings_row`. **`ledger.py` never imports any scenario module.**
- **Pure scenario leaf: `scenario_savings.py`** (new module, zero `homeassistant.*` imports, <300 LOC). Owns scenario config fingerprinting, price resolution/scaling for one interval, scenario line booking into `ledger`, and row enrichment via `ledger.build_savings_row`. Reads typed `EntryConfig` attributes directly (never `.get(CONF_*)` on raw mappings, keeping `tests/entities.py:5241-5344` `_ec_unclassified` empty and avoiding `const.py` fanout).
- **HA integration bridge: `scenario_offer.py`** (new leaf module importing `homeassistant`, listed in `docs/architecture.md:335-341` HA boundary, <250 LOC; imported lazily by `__init__.py` and called by `config_flow.py` / `repairs.py`). Owns `.store.QuarantiningStore` offer state (`SCENARIO_OFFER_STORE_VERSION: Final = 1`, key `f"{DOMAIN}_scenario_offer"` — integration-wide, never importing `homeassistant.helpers.storage` directly so `tests/entities.py:6213` P11 stays green), `EntryConfig.from_mapping(...)` reads (`Note N8`), installed-integration detection (`nuclear_whatif`), `PriceSensor` filtering excluding `StatusSensor` and `actual`, `EXTERNAL_OFFER_TEXT` 6-language placeholder dict (verified in `tests/entities.py` matching `PRESET_WARNING` at `:10668`), Marketplace/HACS/manual URL selection, and repair-issue dispatch (`issues.set_issue` / `clear_issue`).
- **Persistence & finite-boundary gates (`store.py`, `tests/finite_boundary.py`):** declare `"scenario_offer"` schema in `store.DOMAINS` (`store.py:431-771`) so `store.store_name("heatpump_optimizer_scenario_offer")` (`store.py:900-903`) resolves to `"scenario_offer"`, and wire `"scenario_offer"` into `tests/finite_boundary.py` `LOADERS`, `_healthy_payloads()`, `_a4_seed()`, `LEAD_OPT_OUTS`, `_a6_savers()`, and integration-wide key helpers in Arms 2, 4, 5, and 6.
- **Callers only (primary paths never import or run `scenario_savings.py` when `scenario-savings-enabled` is off):**
  - `coordinator.py`: `_pending_prediction` (`:9829`), `_accumulate_energy` (`:10000`, `:10042`), and `_grid_view` (`:7844`, `:7886`) gate calls behind `if ctx._config.scenario_savings_enabled:` (calling `scenario_savings` only when enabled; `_build_data_dict` `:7976` merges views untouched).
  - `sensor.py` (`MonthlySavingsSensor`, `:526`): forwards optional `"scenario_savings"` metadata dict from coordinator data into `extra_state_attributes` (`_unrecorded_attributes`, `:532`) ONLY when present.
  - `config_flow.py`, `entry_config.py`, `repairs.py`, `__init__.py`, `manifest.json`, `const.py`, `payload.py`, `www/heatpump-optimizer-card.js`, `docs/{architecture,setup,configuration,dashboard-card}.md`, `README.md`, `tests/{ha_contract.py,ha_floor_names.json,harness.py,hastub/homeassistant/const.py}`.

---

## 3. Shape

Planned code identifiers are written hyphenated in prose per `brief-citations.md` remedy 1; the fixer spells each in `snake_case`.

### 3.1 Configuration, naming discipline, and neutralization

No config key, enum value, symbol, CSS class, localStorage key, or card setting uses `"what-if"`, `"whatif"`, or `"simulate"`. The external integration domain `nuclear_whatif` appears **only** in: (a) `manifest.json` `"after_dependencies"`, (b) startup/config detection & entity-registry filtering, and (c) the `EntitySelectorConfig` integration domain filter. The repository name `ha-nuclear-whatif` appears **only** in: (d) Marketplace/HACS/GitHub URLs (`owner=tvofi&repository=ha-nuclear-whatif`), and (e) explicit neutral attribution prose naming `tvofi/ha-nuclear-whatif` as one example source.

| key (prose; new) | values | meaning |
|---|---|---|
| `scenario-savings-enabled` | `bool`, default `false` | master opt-in switch; off by default in `user`, setup, and `options` |
| `scenario-source` | `template` \| `external-integration` | selects built-in template (a) or an installed external integration (b) |
| `scenario-template` | `flat` \| `scaled` \| `price-entity` | template sub-mode when source is `template` |
| `scenario-flat-price` | `float >= 0`, default `1.0` | fixed counterfactual energy price in feed currency/kWh (`flat`) |
| `scenario-scale` | `float >= 0`, default `1.0` | multiplier on actual interval spot price (`scaled`) |
| `scenario-offset` | `float`, default `0.0` | additive offset in feed currency/kWh (`scaled`: `spot * scale + offset`) |
| `scenario-entity` | `sensor.*` entity ID (nullable) | price sensor for `price-entity` or filtered `nuclear_whatif` scenario `PriceSensor` (`external-integration`) |
| `scenario-currency-factor` | `float > 0`, default `1.0` | feed-currency units per unit of `scenario-entity` currency (multiplied before VAT/surcharge) |

- **Storage, Setup `user`, Reconfigure, and Factory Reset (`entry_config.py`, `config_flow.py`, `Note N7`):**
  - Because every scenario key is editable on the `scenario_savings` options page (`_OPTION_FIELDS`), `placed()` (`entry_config.py:503`) keeps all scenario keys in `entry.options`, preserving `DATA_ONLY == {"name"}` (`:500`, `tests/config_flow_steps.py:8927`).
  - **`async_step_user` & reconfigure (`Note N7`):** `CONF_SCENARIO_SAVINGS_ENABLED` (`default=False`) is appended inside `async_step_user` (`config_flow.py:2736`) **ONLY when `self._reconfigure_entry is None`** — **never** inside `_user_credentials_fields()` (`config_flow.py:1327`), which reconfigure (`:1435`) shares. When `self._reconfigure_entry is not None`, valid `user` submit goes straight to `async_step_user_sensors()` (`_async_save_reconfigure`, `:2889`, leaves stored scenario options untouched). When `self._reconfigure_entry is None`, valid `user` submit pops `CONF_SCENARIO_SAVINGS_ENABLED` before `self._data.update(...)`: if `False` (unticked), strips all `CONF_SCENARIO_*` keys from `self._data`, writes **no** `.storage/heatpump_optimizer_scenario_offer` file, and proceeds to `async_step_user_sensors()` (`flow._data == {**FIRST_SCREEN, **USER_SENSORS}` at `tests/config_flow_steps.py:7949`); if `True`, sets transient flow flag `_scenario_setup_default = True` (initially `False` on `HeatPumpOptimizerConfigFlow`) and calls `async_step_scenario_savings()`. Calling `async_step_scenario_savings(None)` directly with empty `self._data` (`tests/entities.py:11455`, `tests/doc_claims.py:4610`) resolves `figure_currency(self.hass, price_feed({}))` (`currency.py:77`) cleanly without crashing and defaults `CONF_SCENARIO_SAVINGS_ENABLED` to `False` (`_scenario_setup_default`), matching `docs/configuration.md`.
  - **Factory Reset:** In `FACTORY_KEPT` (`entry_config.py:484`), `CONF_SCENARIO_ENTITY` (ending `_entity`) stays kept like `CONF_GRID_FEE_ENTITY`, while `scenario-savings-enabled` returns to default `false`.

### 3.2 Inter-integration data contract (`nuclear_whatif` -> `heatpump_optimizer`)

No shared library, private helper, or blocking dependency links the two repositories:

1. **Manifest ordering (`manifest.json:4`):** append `"nuclear_whatif"` to `after_dependencies` (beside `"mqtt"`, `"recorder"`); **never** add it to `dependencies`. Everything existing loads and operates identically when `nuclear_whatif` is absent.
2. **Producer contract (`tvofi/ha-nuclear-whatif` @ `3ea86748`):**
   - Registers HA integration domain `nuclear_whatif` (`custom_components/nuclear_whatif/manifest.json:3`, `const.py:27`) from repo `ha-nuclear-whatif`.
   - Registers per-entry `StatusSensor` (`custom_components/nuclear_whatif/sensor.py:210`: `_attr_entity_category = EntityCategory.DIAGNOSTIC`, `unique_id = f"{entry_id}_status"`, no `today`/`tomorrow`, no `hypothetical`) alongside `PriceSensor` (`custom_components/nuclear_whatif/sensor.py:137-207`) for `[ACTUAL, *coordinator.scenarios]`:
     - `actual` `PriceSensor`: `unique_id = f"{entry_id}_{zone.lower()}_actual"`, attribute `"hypothetical": False`.
     - Scenario `PriceSensor` entities: `unique_id = f"{entry_id}_{zone.lower()}_{series}"`, `native_unit_of_measurement = "EUR/MWh"`, attributes `"zone"`, `"series"`, `"hypothetical": True`, `"today": [...]`, `"tomorrow": [...]` (`{"start": iso, "end": iso, "value": float}`). First-run fetch can take ~10 min (`today`/`tomorrow` initially `[]` while Entity Registry already has `unique_id` and `entity_category`).
3. **Entity selection filtering & validation (Revise point 1):**
   - **Startup discovery (`async_maybe_offer_external_integration`):** checks ONLY `hass.config.components`, `hass.config_entries.async_entries("nuclear_whatif")`, Entity Registry `platform == "nuclear_whatif"`, and `async_get_integration(hass, "nuclear_whatif")` — **zero `hass.states.get(...)` calls before user opts in**.
   - **Selector exclusion & Connect candidate picking (`scenario_offer`):** for `external-integration` (and `ScenarioExternalOfferRepairFlow`), `excluded_external_entities(hass)` excludes every `nuclear_whatif` ER entity where `entity_category is not None`, `unique_id.endswith("_status")`, `unique_id.endswith("_actual")`, or (inside user-opened form / Connect step only) `state.attributes.get("hypothetical") is False`. Pass `EntitySelectorConfig(filter=[{"domain": ["sensor"], "integration": ["nuclear_whatif"]}], exclude_entities=excluded)` when `scenario-source == external-integration` (`options` uses `domain=["sensor"]` while saved source is `template` so one-submit switching works, and validates on submit). `candidate_external_entities(hass)` picks non-excluded `nuclear_whatif` `PriceSensor` entities (preferring `hypothetical is True` with non-empty `today`/`tomorrow`, falling back to non-excluded ER candidates during initial 10-min warmup).
   - **Submit rejection & runtime safety:** submitting a `StatusSensor` or non-hypothetical (`actual`) entity under `external-integration` fails validation with `"scenario_entity_not_price"`; at runtime, an entity missing price series or marked diagnostic/non-hypothetical under `external-integration` returns `(None, "entity_unavailable")` cleanly without booking.
4. **Unit, currency & tax pipeline (`price_model.py:832`, `:849`; `currency.py:49`, `:77`):**
   - **Strict opt-in gate:** zero runtime `hass.states.get(...)` calls on `scenario_entity` execute until `scenario-savings-enabled` is `True` and `scenario-entity` is set.
   - Call `prices_from_entity_attributes(attrs)` with `vat=1.0, surcharge=0.0` so unit conversion (`EUR/MWh -> EUR/kWh` via `normalize_price_per_kwh`) runs **first**, before taxes/surcharges.
   - Check currency parity: if `declared_currency(unit, attrs)` is non-None and differs from `feed_currency` (`currency.figure_currency`, `:77`) while `scenario-currency-factor == 1.0`, refuse form/Connect submission with `scenario_currency_mismatch`; at runtime, return `(None, "currency_mismatch")` so no interval books.
   - Multiply every entry's `"total"` by `scenario-currency-factor`, **then** call `apply_price_adjustments(entries, vat, surcharge)` so VAT multiplies the converted spot price and feed-currency surcharge adds cleanly after currency conversion (matching `_current_spot_price`, `coordinator.py:7334`).
   - Match current instant `now` via `covering_index` (`coordinator.py:7050`) so both 15-minute and 60-minute series resolve identically. Empty/unavailable/non-finite series returns `(None, "entity_unavailable")`.

### 3.3 Data flow, ledger settlement, and coverage composition

```
prediction: pending = {..., spot_price, grid_fee} (+ scenario_price when option on; else absent)
settlement: observe_spot_and_settle_savings(when, spot, pending, actual_kwh, dt)  [ledger.py:384]
              └ add_savings_settlement(...) -> True/False                       [ledger.py:417]
                  + scenario_savings.book_interval(...)   ONLY if option on and primary returned True and scenario_price finite
publish:    rows = ledger.savings_months(...)             [uses ledger.build_savings_row]
              + scenario_savings.merge_scenario_rows(...) ONLY if option on [calls ledger.build_savings_row]
            _grid_view -> + scenario_savings metadata     ONLY if option on [coordinator.py:7844, :7886]
sensor:     MonthlySavingsSensor.extra_state_attributes -> + scenario_savings ONLY if present [sensor.py:526, :565]
card:       Savings tab + 6th column, counterfactual note & chip ONLY if rows carry scenario keys (or status warns)
```

- **Ledger lines & prefix skip (`Note N4`):** `book_interval` writes `scenario_baseline`, `scenario_actual`, `scenario_comfort` (priced at `scenario_price + grid_fee`), plus meta `scenario_hours` (`sum += dt`) and `scenario_basis` (CRC32 of canonical `{source, template, flat_price, scale, offset, entity, currency_factor}`). Before adding to an open month whose stored `scenario_basis` differs from current config, clear only `scenario_*` lines and `scenario_hours`/`scenario_basis` meta for that month, then restamp `scenario_basis`. **Load-bearing invariant (`N4`):** BOTH `month_summary` (`ledger.py:516`, `:524-531`) and `freeze_month_report` (`ledger.py:763`, `:791`) MUST skip lines starting with `SCENARIO_LINE_PREFIX = "scenario_"`, keeping receipts (`total_sek`, `lines`, `reasons_reconcile`) and `notifier._monthly_receipt` (`notifier.py:93`) 100% invariant.
- **Coverage composition (`Note N1`):**
  Let `factor` be the primary row's month factor: `coverage_factor(meta, now)` (`ledger.py:186`) when `estimated` (open month), `1.0` when closed. If `factor is None` (primary `< MIN_COVERAGE_HOURS`), no row is emitted.
  Let `settled_hours = meta[SETTLED_HOURS_META]["sum"]` and `scenario_hours = meta.get(SCENARIO_HOURS_META, {}).get("sum", 0.0)`. Then `scenario_coverage = min(1.0, scenario_hours / settled_hours)` if `settled_hours > 0` else `0.0`.
  - If `scenario_other_basis` (`scenario_basis` mismatch on a closed month) or `scenario_coverage < 0.5`: publish `scenario_coverage` and `scenario_other_basis`, set `scenario_baseline_sek = scenario_actual_sek = scenario_savings_sek = scenario_savings_pct = None`, and `scenario_estimated = False`.
  - If `scenario_coverage >= 0.5`: scale scenario electricity lines first to `settled_hours` (`* (1.0 / scenario_coverage)`), then by primary's `factor` (`line_factor = factor / scenario_coverage`). Fuel (`fuel:*`, non-electricity-price) uses `fuel_factor = factor` (never divided by `scenario_coverage`, avoiding inflating full-month wood cost). Pass `line_factor`, `fuel_factor`, and scenario lines into `ledger.build_savings_row`: stored heat (`SAVINGS_STORED_LINE`, `ledger.py:94` / `STEADY_COP_META`) automatically prices at scenario actual's mean kWh price (`scenario_actual["sek"] / scenario_actual["kwh"]`) with primary's `applied_calibration`, `old_basis`, `below_meter_floor`, and `unpriced` gates. Flag `scenario_estimated = estimated or (scenario_coverage < 1.0)`. *(Closed partial month extrapolation behavior is routed as Decision `D2`.)*
- **Row keys (`payload.SavingsMonth`, `payload.py:283`):** merged ONLY when enabled: `scenario_baseline_sek`, `scenario_actual_sek`, `scenario_savings_sek`, `scenario_savings_pct`, `scenario_coverage`, `scenario_estimated`, `scenario_other_basis`.
- **Sensor attribute justification (`Note N3`):** `MonthlySavingsSensor.extra_state_attributes` (`sensor.py:565`) emits `"scenario_savings": {"source": ..., "template": ..., "label": ..., "status": "ok" | "entity_unavailable" | "currency_mismatch"}` ONLY when enabled (added to `_unrecorded_attributes`, `:532`). Justification over alternatives: (1) avoids adding a new sensor entity (`sensor` registry stays invariant when off; owner asked for a Savings tab column, not an entity); (2) source, label, and live health (`currency_mismatch`, `entity_unavailable`) are entry-level configuration & live status, not per-month aggregates — putting them on `SavingsMonth` would repeat identical strings across 24 rows AND vanish whenever `savings_months == []`, matching `MonthlySavingsSensor`'s existing `saving_includes_wood` pattern (`sensor.py:574`).

### 3.4 Card UI, Editor, and Null Control (`Note N2`)

- **Savings tab (`www/heatpump-optimizer-card.js:18948`):** When rows carry no `"scenario_savings_sek"` (and no active `"scenario_savings"` warning status), `_savingsPageHtml()` emits the exact existing 5-column table, no chip, no note, and no extra `<style>` (**100% byte-identical** to base, preserving `tests/card.mjs:11413` `COLS === 5` and `heads` count 3).
- When rows carry `"scenario_savings_sek"` (or active `"scenario_savings"` warning):
  - Scoped `<style>` inside `_savingsPageHtml()` (matching `RECEIPT_CSS`, `:18969`; never touching global card styles) renders when active.
  - Toggle chip (`savings.toggle_scenario`) shows/hides the 6th column; state persists in `localStorage` under `${this.storageKey(cfg)}:scenario` (`Legend.storageKey`, `:11927`), seeded from `cfg.show_scenario_savings !== false` (never stored in top-level `DEFAULTS`, `:4833`).
  - Column header: `${L("savings.col_scenario_savings")} (${cur})`, right-aligned `tabular-nums`, with month badges/notes for `scenario_estimated`, `scenario_other_basis`, and an explicit footer note labeling values **hypothetical and counterfactual** (naming `ha-nuclear-whatif` by `tvofi` when `source === "external_integration"`). Status `entity_unavailable` / `currency_mismatch` renders a concise banner note.
- **Editor null control (`Note N2`):** `HeatpumpOptimizerCardEditor._schema()` (`:19369`) and `_data()` (`:19415`) omit `show_scenario_savings` unless `this._hass` shows an active `scenario_savings` state/row OR `cfg.show_scenario_savings !== undefined`. Therefore `editor_schema` in `tests/card_drift.mjs:599` stays byte-identical. Validate `typeof cfg.show_scenario_savings === "boolean"` in card config check (`errors.cfg_show_scenario_savings`).

### 3.5 Setup, Options, Offer Memory, Post-Restart Detection, and HA Marketplace Rules (Clauses 1–8)

- **Home Assistant Marketplace / Core rule compliance (Clause 8):**
  - Home Assistant **2026.11+** natively integrates HACS into Core as **Settings → Marketplace** (`home-assistant.io/integrations/marketplace/`), introducing My Home Assistant redirect `https://my.home-assistant.io/redirect/marketplace_repository/?owner=tvofi&repository=ha-nuclear-whatif&category=integration` (backward-compatible `hacs_repository` works on pre-2026.11 HACS).
  - Marketplace rules confine downloads to `custom_components/`, enforce one integration per repository (`hacs.json`, `custom_components/nuclear_whatif/manifest.json`), gate repository installation behind Administrator permissions + per-admin acceptance of the community-code security warning dialog, and forbid integrations from silently downloading/installing external integration code or listing optional companion integrations in `manifest.json` `"dependencies"`.
- **Link selection (`scenario_offer.install_url_for(hass)`):**
  - `"marketplace"` in `hass.config.components` → `https://my.home-assistant.io/redirect/marketplace_repository/?owner=tvofi&repository=ha-nuclear-whatif&category=integration` (opens listing with Install button, 1–3 clicks).
  - Else if `"hacs"` in `hass.config.components` → `https://my.home-assistant.io/redirect/hacs_repository/?owner=tvofi&repository=ha-nuclear-whatif&category=integration`.
  - Else → **plain link to install instructions only**: `https://github.com/tvofi/ha-nuclear-whatif#installation` (never emits a My HA redirect link on manual installs).
- **One-time offer, `{external_offer}` reconciliation, and remembered "no" (Revise point 3 & Clause 4):**
  - **Store & `finite_boundary.py` parity (Revise point 2):** `SCENARIO_OFFER_STORE_VERSION: Final = 1`. Instantiated as `QuarantiningStore(hass, SCENARIO_OFFER_STORE_VERSION, f"{DOMAIN}_scenario_offer", lead=None)` (always passes `hass` so `_surface_version` creates issues on `coord.hass` in Arm 5; `lead=None` registered in `LEAD_OPT_OUTS["scenario_offer"]` because payload holds no instant timestamps). `store.DOMAINS` (`store.py:431-771`) declares `"scenario_offer": {"install_declined": _FLAG, "connect_offered": _FLAG, "connect_declined": _FLAG}`. Loader validates each boolean leaf independently (`v if isinstance(v, bool) else False`), costing 0 sibling keys on single-leaf corruption (Arm 6). Loaded read-only when absent (`async_load()` returns `None` without writing `.storage/`); written **only** on explicit offer/decline events (never when `user` checkbox stays unticked, never on `nightly_ha` A5 untouched options resubmits where `scenario_savings_enabled` stays `False -> False`).
  - **`EXTERNAL_OFFER_TEXT` placeholder reconciliation (Revise point 3):** `config.step.scenario_savings.description` and `options.step.scenario_savings.description` use `{currency}` and `{external_offer}` (NEVER `{install_url}` in static `strings.json`). `scenario_offer.external_offer_placeholder(hass, current, *, only_unoffered=True)` returns `"\n\n" + EXTERNAL_OFFER_TEXT.get(lang, EXTERNAL_OFFER_TEXT["en"]).format(install_url=install_url_for(hass))` when `not state.install_declined` (or in options when `current.scenario_source == external_integration` and `nuclear_whatif` is not installed), and `""` when suppressed (`install_declined` is `True`). `async_show_form` ALWAYS passes `description_placeholders={"currency": cur, "external_offer": offer_str}` so `tests/entities.py:11125` never sees an unpopulated placeholder and `{install_url}` never leaks literally.
  - **Bidirectional decline persistence (`install_declined` + `connect_declined`):**
    1. `config.step.user` unticked: skips `config.step.scenario_savings`, writes zero keys and zero `.storage/` file.
    2. `config.step.scenario_savings` submitted with `scenario-savings-enabled = False`: persists **`install_declined = True` AND `connect_declined = True`**, strips any `scenario_*` keys from `self._data`, advances to `async_step_user_sensors()`.
    3. `config.step.scenario_savings` submitted with `scenario-savings-enabled = True`: validates fields, marks `install_declined = True` (setup offer shown once), persists scenario settings into `self._data`, advances to `async_step_user_sensors()`.
    4. `options.step.scenario_savings` (`_P("scenario_savings", "Scenario savings", _ADVANCED)` right after `grid_fees` `config_flow.py:1593` before `heat_curve` `:1594`; uses `_registry_step("scenario_savings", placeholders=...)` / `#4271` `_SAVES`): when `scenario-savings-enabled` transitions `True -> False`, persists **`install_declined = True` AND `connect_declined = True`**. An untouched `False -> False` resubmit writes nothing (preserving `tests/nightly_ha.py:1945` A5 idempotence). Number widgets use `_ByHass(...)` (`config_flow.py:1921`, `_money` `:656`) to show `{cur}/kWh` on the input box without `{currency}` in `.data` labels (`Note N5`).
    5. `ScenarioExternalOfferRepairFlow` (`repairs.py`): **Connect** writes chosen `scenario_entity` / `scenario_currency_factor` + `scenario_savings_enabled=True, scenario_source=external_integration` to `entry.options` (`async_update_entry(entry, options=...)` — no `data=`), saves `connect_offered=True, connect_declined=False`, reloads entry, clears issue; **Decline** persists **`install_declined = True, connect_offered = True, connect_declined = True`**, clears issue, touches nothing on `entry`.
- **After-restart detection & scheduling (`__init__.py:302`, `scenario_offer.py`):**
  - On `async_setup_entry`: if `getattr(hass, "is_running", True)`, schedule `entry.async_create_background_task(hass, scenario_offer.async_maybe_offer_external_integration(hass), name="heatpump_optimizer_scenario_offer")`; else (during cold boot) register `entry.async_on_unload(hass.bus.async_listen_once(EVENT_HOMEASSISTANT_STARTED, _on_started))` (requiring `EVENT_HOMEASSISTANT_STARTED` in `tests/hastub/homeassistant/const.py`, `tests/ha_contract.py`, and re-recording `tests/ha_floor_names.json` via `tests/ha_floor.py record`).
  - `async_maybe_offer_external_integration(hass)` reads `EntryConfig.from_mapping({**entry.data, **entry.options})` (`Note N8`) and checks in order:
    1. Is `nuclear_whatif` installed (`hass.config.components`, `hass.config_entries.async_entries("nuclear_whatif")`, ER `platform == "nuclear_whatif"`, or `async_get_integration`)? If no: delete `scenario_external_offer` if any and return (creates no store file).
    2. Does any `heatpump_optimizer` entry have `cfg.scenario_savings_enabled == True`? If yes: clear issue and return.
    3. Does `scenario_offer` store record `state.install_declined or state.connect_declined or state.connect_offered`? If yes: clear issue and return silently.
    4. Otherwise: raise fixable persistent repair `scenario_external_offer` (`issues.set_issue`, `issues.py:29`).

### 3.6 User-facing strings in all six shipped languages (`en`, `sv`, `de`, `fi`, `nb`, `da`)

Every string below satisfies `tests/entities.py` (`en.json == strings.json`, identical keys & `{placeholders}`, sentence-case `.title`, straight quotes `"` in `en/sv/fi/nb/da`, `„…“` in `de`, zero `guarant*`/`garant*`/`taat*`, zero history markers, no hardcoded `SEK`, every `data` field has a `data_description`, and **zero `{currency}` placeholders in any `data.*` field label** per `Note N5`) and `tests/card.mjs` (`STRINGS` parity).

#### A. Integration `strings.json` and `translations/*.json`

- **`config.step.user` (`data` / `data_description` for `scenario_savings_enabled`):**
  - **en:** label `"Configure optional scenario savings"` | desc `"Off by default. Compare your executed heating against hypothetical, counterfactual electricity price templates or an external example integration (tvofi's own ha-nuclear-whatif). Nothing else depends on this."`
  - **sv:** label `"Konfigurera valfri scenariobesparing"` | desc `"Av som standard. Jämför din körda uppvärmning mot hypotetiska, kontrafaktiska elprismallar eller en extern exempelintegration (tvofis egen ha-nuclear-whatif). Inget annat beror på detta."`
  - **de:** label `"Optionale Szenario-Ersparnis einrichten"` | desc `"Standardmäßig aus. Vergleicht Ihre ausgeführte Heizung mit hypothetischen, kontrafaktischen Strompreis-Vorlagen oder einer externen Beispielintegration (tvofis eigene Integration ha-nuclear-whatif). Nichts anderes hängt davon ab."`
  - **fi:** label `"Määritä valinnainen skenaariosäästö"` | desc `"Oletuksena pois päältä. Vertaa toteutunutta lämmitystä hypoteettisiin, kontrafaktuaalisiin sähkön hintamalleihin tai ulkoiseen esimerkkiliitännäiseen (tvofin oma ha-nuclear-whatif). Mikään muu ei riipu siitä."`
  - **nb:** label `"Konfigurer valgfri scenariobesparelse"` | desc `"Av som standard. Sammenlign din kjørte oppvarming mot hypotetiske, kontrafaktiske strømprismaler eller en ekstern eksempelintegrasjon (tvofis egen ha-nuclear-whatif). Ingenting annet avhenger av dette."`
  - **da:** label `"Konfigurer valgfri scenariebesparelse"` | desc `"Slået fra som standard. Sammenlign din kørte opvarmning med hypotetiske, kontrafaktiske elprismaler eller en ekstern eksempelintegration (tvofis egen ha-nuclear-whatif). Intet andet afhænger av dette."`

- **`selector.scenario_source.options` (`template`, `external_integration`):**
  - **en:** `template` = `"Built-in price scenario template"` | `external_integration` = `"External scenario integration (for example ha-nuclear-whatif)"`
  - **sv:** `template` = `"Inbyggd prisscenariomall"` | `external_integration` = `"Extern scenariointegration (till exempel ha-nuclear-whatif)"`
  - **de:** `template` = `"Integrierte Preisszenario-Vorlage"` | `external_integration` = `"Externe Szenario-Integration (zum Beispiel ha-nuclear-whatif)"`
  - **fi:** `template` = `"Sisäänrakennettu hintaskenaariomalli"` | `external_integration` = `"Ulkoinen skenaariointegraatio (esimerkiksi ha-nuclear-whatif)"`
  - **nb:** `template` = `"Innebygd prisscenariomal"` | `external_integration` = `"Ekstern scenariointegrasjon (for eksempel ha-nuclear-whatif)"`
  - **da:** `template` = `"Indbygget prisscenariemodel"` | `external_integration` = `"Ekstern scenarieintegration (for eksempel ha-nuclear-whatif)"`

- **`selector.scenario_template.options` (`flat`, `scaled`, `price_entity`):**
  - **en:** `flat` = `"Flat hypothetical price"` | `scaled` = `"Scaled or offset copy of actual spot price"` | `price_entity` = `"Another price sensor"`
  - **sv:** `flat` = `"Fast hypotetiskt pris"` | `scaled` = `"Skalad eller förskjuten kopia av faktiskt spotpris"` | `price_entity` = `"En annan prissensor"`
  - **de:** `flat` = `"Fester hypothetischer Preis"` | `scaled` = `"Skalierte oder verschobene Kopie des realen Spotpreises"` | `price_entity` = `"Anderer Preissensor"`
  - **fi:** `flat` = `"Kiinteä hypoteettinen hinta"` | `scaled` = `"Skaalattu tai siirretty kopio toteutuneesta spot-hinnasta"` | `price_entity` = `"Muu hintasensori"`
  - **nb:** `flat` = `"Fast hypotetisk pris"` | `scaled` = `"Skalert eller forskjøvet kopi av faktisk spotpris"` | `price_entity` = `"En annen prissensor"`
  - **da:** `flat` = `"Fast hypotetisk pris"` | `scaled` = `"Skaleret eller forskudt kopi af faktisk spotpris"` | `price_entity` = `"En anden prissensor"`

- **`options.step.advanced.menu_options.scenario_savings` & `config/options.step.scenario_savings.title`:**
  - **en:** `"Scenario savings"` | **sv:** `"Scenariobesparing"` | **de:** `"Szenario-Ersparnis"` | **fi:** `"Skenaariosäästö"` | **nb:** `"Scenariobesparelse"` | **da:** `"Scenariebesparelse"`

- **`config.step.scenario_savings.description` & `options.step.scenario_savings.description` (`{currency}`, `{external_offer}`):**
  - **en:** `"Compare your executed heating and plan against hypothetical, counterfactual electricity prices ({currency}/kWh) using a built-in template or an installed external example integration. Off by default; nothing working depends on it.{external_offer}"`
  - **sv:** `"Jämför din körda uppvärmning och plan mot hypotetiska, kontrafaktiska elpriser ({currency}/kWh) med en inbyggd mall eller en installerad extern exempelintegration. Av som standard; inget som fungerar i dag beror på den.{external_offer}"`
  - **de:** `"Vergleichen Sie Ihre ausgeführte Heizung und Ihren Plan mit hypothetischen, kontrafaktischen Strompreisen ({currency}/kWh) über eine integrierte Vorlage oder eine installierte externe Beispielintegration. Standardmäßig aus; keine bestehende Funktion hängt davon ab.{external_offer}"`
  - **fi:** `"Vertaa toteutunutta lämmitystä ja suunnitelmaa hypoteettisiin, kontrafaktuaalisiin sähkönhintoihin ({currency}/kWh) sisäänrakennetulla mallilla tai asennetulla ulkoisella esimerkkiliitännäisellä. Oletuksena pois päältä; mikään nykyinen toiminto ei riipu siitä.{external_offer}"`
  - **nb:** `"Sammenlign din kjørte oppvarming og plan mot hypotetiske, kontrafaktiske strømpriser ({currency}/kWh) med en innebygd mal eller en installert ekstern eksempelintegrasjon. Av som standard; ingenting som virker i dag avhenger av den.{external_offer}"`
  - **da:** `"Sammenlign din kørte opvarmning og plan med hypotetiske, kontrafaktiske elpriser ({currency}/kWh) med en indbygget skabelon eller en installeret ekstern eksempelintegration. Slået fra som standard; intet der virker i dag afhænger af den.{external_offer}"`

- **`EXTERNAL_OFFER_TEXT` (`scenario_offer.py`, placeholder dict substituted into `{external_offer}` when `not install_declined`):**
  - **en:** `"\n\nExample external source: the integration owner's (tvofi's) own integration ha-nuclear-whatif ([install or view guide]({install_url})) publishes hypothetical, counterfactual Nordic day-ahead prices."`
  - **sv:** `"\n\nExtern exempelkälla: integrationsägarens (tvofis) egen integration ha-nuclear-whatif ([installera eller läs guide]({install_url})) publicerar hypotetiska, kontrafaktiska nordiska spotpriser."`
  - **de:** `"\n\nExterne Beispielquelle: die eigene Integration des Autors (tvofi), ha-nuclear-whatif ([installieren oder Anleitung öffnen]({install_url})), veröffentlicht hypothetische, kontrafaktische nordische Day-Ahead-Preise."`
  - **fi:** `"\n\nUlkoinen esimerkkilähde: integraation tekijän (tvofi) oma ha-nuclear-whatif-integraatio ([asenna tai lue ohje]({install_url})) julkaisee hypoteettisia, kontrafaktuaalisia pohjoismaisia vuorokausihintoja."`
  - **nb:** `"\n\nEkstern eksempelkilde: integrasjonseierens (tvofis) egen integrasjon ha-nuclear-whatif ([installer eller les veiledning]({install_url})) publiserer hypotetiske, kontrafaktiske nordiske spotpriser."`
  - **da:** `"\n\nEkstern eksempelkilde: integrationsejerens (tvofis) egen integration ha-nuclear-whatif ([installer eller læs vejledning]({install_url})) udgiver hypotetiske, kontrafaktiske nordiske spotpriser."`

- **`config.step.scenario_savings` & `options.step.scenario_savings` fields (`data` / `data_description`; zero `{currency}` in `data` per `Note N5`):**
  - `scenario_savings_enabled`:
    - **en:** `"Show Scenario savings column"` / `"Off by default. Declining or turning this off leaves your savings tab, store and diagnostics unchanged, and proactive external-integration offers will not be repeated."`
    - **sv:** `"Visa kolumnen Scenariobesparing"` / `"Av som standard. Om du avböjer eller stänger av förblir sparfliken, lagringen och diagnostiken oförändrade, och nya erbjudanden om den externa integrationen visas inte igen."`
    - **de:** `"Spalte Szenario-Ersparnis anzeigen"` / `"Standardmäßig aus. Wenn Sie ablehnen oder ausschalten, bleiben Spar-Tab, Speicher und Diagnose unverändert, und das Angebot für die externe Integration wird nicht erneut gezeigt."`
    - **fi:** `"Näytä Skenaariosäästö-sarake"` / `"Oletuksena pois päältä. Hylkääminen tai käytöstä poisto jättää säästövälilehden, tallennuksen ja diagnostiikan ennalleen, eikä ulkoista integraatiota tarjota uudelleen."`
    - **nb:** `"Vis kolonnen Scenariobesparelse"` / `"Av som standard. Å avslå eller slå av lar sparefanen, lagringen og diagnostikken være uendret, og nye tilbud om den eksterne integrasjonen gjentas ikke."`
    - **da:** `"Vis kolonnen Scenariebesparelse"` / `"Slået fra som standard. Hvis du afslår eller slår fra, forbliver sparefanen, lageret og diagnostikken uændret, og nye tilbud om den eksterne integration gentages ikke."`
  - `scenario_source`:
    - **en:** `"Scenario source"` / `"Choose a built-in hypothetical template or an installed external example integration such as ha-nuclear-whatif (tvofi). All resulting figures are hypothetical and counterfactual."`
    - **sv:** `"Scenariokälla"` / `"Välj en inbyggd hypotetisk mall eller en installerad extern exempelintegration som ha-nuclear-whatif (tvofi). Alla resulterande värden är hypotetiska och kontrafaktiska."`
    - **de:** `"Szenarioquelle"` / `"Wählen Sie eine integrierte hypothetische Vorlage oder eine installierte externe Beispielintegration wie ha-nuclear-whatif (tvofi). Alle berechneten Werte sind hypothetisch und kontrafaktisch."`
    - **fi:** `"Skenaariolähde"` / `"Valitse sisäänrakennettu hypoteettinen malli tai asennettu ulkoinen esimerkkiliitännäinen, kuten ha-nuclear-whatif (tvofi). Kaikki tulokset ovat hypoteettisia ja kontrafaktuaalisia."`
    - **nb:** `"Scenariokilde"` / `"Velg en innebygd hypotetisk mal eller en installert ekstern eksempelintegrasjon som ha-nuclear-whatif (tvofi). Alle resulterende tall er hypotetiske og kontrafaktiske."`
    - **da:** `"Scenariekilde"` / `"Vælg en indbygget hypotetisk skabelon eller en installeret ekstern eksempelintegration som ha-nuclear-whatif (tvofi). Alle resulterende tal er hypotetiske og kontrafaktiske."`
  - `scenario_template`:
    - **en:** `"Template mode"` / `"How the built-in template creates hypothetical prices: flat rate, scaled/offset copy of actual spot price, or another price sensor."`
    - **sv:** `"Malläge"` / `"Hur den inbyggda mallen skapar hypotetiska priser: fast pris, skalad/förskjuten kopia av faktiskt spotpris eller en annan prissensor."`
    - **de:** `"Vorlagenmodus"` / `"Wie die integrierte Vorlage hypothetische Preise bildet: Festpreis, skalierte/verschobene Kopie des Spotpreises oder anderer Preissensor."`
    - **fi:** `"Mallitila"` / `"Miten sisäänrakennettu malli luo hypoteettiset hinnat: kiinteä hinta, skaalattu/siirretty kopio spot-hinnasta tai muu hintasensori."`
    - **nb:** `"Malmodus"` / `"Hvordan den innebygde malen lager hypotetiske priser: fastpris, skalert/forskjøvet kopi av faktisk spotpris eller en annen prissensor."`
    - **da:** `"Skabelontilstand"` / `"Hvordan den indbyggede skabelon danner hypotetiske priser: fast pris, skaleret/forskudt kopi af faktisk spotpris eller en anden prissensor."`
  - `scenario_flat_price`:
    - **en:** `"Flat scenario price"` / `"Constant hypothetical price per kWh ({currency}/kWh) used when the template mode is Flat hypothetical price."`
    - **sv:** `"Fast scenariopris"` / `"Konstant hypotetiskt pris per kWh ({currency}/kWh) som används när malläget är Fast hypotetiskt pris."`
    - **de:** `"Fester Szenariopreis"` / `"Konstanter hypothetischer Preis je kWh ({currency}/kWh) beim Vorlagenmodus „Fester hypothetischer Preis“."`
    - **fi:** `"Kiinteä skenaariohinta"` / `"Vakio hypoteettinen hinta per kWh ({currency}/kWh) mallitilassa Kiinteä hypoteettinen hinta."`
    - **nb:** `"Fast scenariopris"` / `"Konstant hypotetisk pris per kWh ({currency}/kWh) brukt når malmodus er Fast hypotetisk pris."`
    - **da:** `"Fast scenariepris"` / `"Konstant hypotetisk pris pr. kWh ({currency}/kWh) brugt når skabelontilstanden er Fast hypotetisk pris."`
  - `scenario_scale`:
    - **en:** `"Spot price multiplier"` / `"Factor applied to the actual interval spot price when scaling actual prices."`
    - **sv:** `"Spotprismultiplikator"` / `"Faktor som multipliceras med det faktiska intervallspotpriset vid skalning."`
    - **de:** `"Spotpreis-Faktor"` / `"Faktor für den realen Intervall-Spotpreis beim Skalieren."`
    - **fi:** `"Spot-hinnan kerroin"` / `"Kerroin, jolla toteutunut jakson spot-hinta kerrotaan."`
    - **nb:** `"Spotprisfaktor"` / `"Faktor som multipliseres med faktisk intervallspotpris ved skalering."`
    - **da:** `"Spotprisfaktor"` / `"Faktor der ganges med faktisk intervalspotpris ved skalering."`
  - `scenario_offset`:
    - **en:** `"Spot price offset"` / `"Fixed hypothetical adjustment ({currency}/kWh) added after scaling the spot price."`
    - **sv:** `"Spotprispåslag"` / `"Fast hypotetisk justering ({currency}/kWh) som läggs till efter skalning av spotpriset."`
    - **de:** `"Spotpreis-Aufschlag"` / `"Fester hypothetischer Aufschlag oder Abzug ({currency}/kWh) nach dem Skalieren des Spotpreises."`
    - **fi:** `"Spot-hinnan erotus"` / `"Kiinteä hypoteettinen lisäys tai vähennys ({currency}/kWh) spot-hinnan skaalauksen jälkeen."`
    - **nb:** `"Spotprispåslag"` / `"Fast hypotetisk justering ({currency}/kWh) lagt til etter skalering av spotprisen."`
    - **da:** `"Spotpristillæg"` / `"Fast hypotetisk justering ({currency}/kWh) lagt til efter skalering af spotprisen."`
  - `scenario_entity`:
    - **en:** `"Scenario price entity"` / `"Price sensor publishing hypothetical today/tomorrow series (for example from ha-nuclear-whatif)."`
    - **sv:** `"Scenarioprissensor"` / `"Prissensor som publicerar hypotetiska serier för idag/imorgon (till exempel från ha-nuclear-whatif)."`
    - **de:** `"Szenario-Preissensor"` / `"Preissensor mit hypothetischen Heute/Morgen-Reihen (zum Beispiel von ha-nuclear-whatif)."`
    - **fi:** `"Skenaariohintasensori"` / `"Hintasensori, joka julkaisee hypoteettiset tämän ja huomisen päivän sarjat (esimerkiksi ha-nuclear-whatif)."`
    - **nb:** `"Scenarioprissensor"` / `"Prissensor som publiserer hypotetiske serier for i dag/i morgen (for eksempel fra ha-nuclear-whatif)."`
    - **da:** `"Scenarieprissensor"` / `"Prissensor der udgiver hypotetiske serier for i dag/i morgen (for eksempel fra ha-nuclear-whatif)."`
  - `scenario_currency_factor`:
    - **en:** `"Currency factor"` / `"Converts the scenario entity's currency into {currency} before VAT and surcharge (for example 11.4 to convert EUR into {currency}; leave 1.0 when currencies match)."`
    - **sv:** `"Valutafaktor"` / `"Omvandlar scenariosensorns valuta till {currency} före moms och påslag (till exempel 11.4 för att omvandla EUR till {currency}; lämna 1.0 när valutorna stämmer)."`
    - **de:** `"Währungsfaktor"` / `"Rechnet die Währung des Szenariosensors vor Mehrwertsteuer und Aufschlag in {currency} um (z. B. 11.4 für EUR in {currency}; 1.0 bei gleicher Währung)."`
    - **fi:** `"Valuuttakerroin"` / `"Muuntaa skenaariosensorin valuutan valuuttaan {currency} ennen arvonlisäveroa ja lisämaksua (esim. 11.4 muunnettaessa EUR valuuttaan {currency}; jätä 1.0 jos valuutat täsmäävät)."`
    - **nb:** `"Valutafaktor"` / `"Konverterer scenariosensorens valuta til {currency} før mva. og påslag (for eksempel 11.4 for å konvertere EUR til {currency}; la 1.0 stå når valutaene er like)."`
    - **da:** `"Valutafaktor"` / `"Omregner scenariesensorens valuta til {currency} før moms og tillæg (for eksempel 11.4 for at omregne EUR til {currency}; behold 1.0 når valutaerne passer)."`

- **`config.error` & `options.error` (`scenario_entity_required`, `scenario_entity_not_price`, `scenario_currency_mismatch`, `scenario_invalid_number`):**
  - `scenario_entity_required`:
    - **en:** `"Select a scenario price entity for this source."`
    - **sv:** `"Välj en scenarioprissensor för den här källan."`
    - **de:** `"Wählen Sie einen Szenario-Preissensor für diese Quelle aus."`
    - **fi:** `"Valitse skenaariohintasensori tälle lähteelle."`
    - **nb:** `"Velg en scenarioprissensor for denne kilden."`
    - **da:** `"Vælg en scenarieprissensor til denne kilde."`
  - `scenario_entity_not_price`:
    - **en:** `"Select a hypothetical scenario price sensor (not the status or actual sensor)."`
    - **sv:** `"Välj en hypotetisk scenarioprissensor (inte status- eller faktisk-sensorn)."`
    - **de:** `"Wählen Sie einen hypothetischen Szenario-Preissensor (nicht den Status- oder Ist-Sensor)."`
    - **fi:** `"Valitse hypoteettinen skenaariohintasensori (ei tila- tai toteutuma-sensoria)."`
    - **nb:** `"Velg en hypotetisk scenarioprissensor (ikke status- eller faktisk-sensoren)."`
    - **da:** `"Vælg en hypotetisk scenarieprissensor (ikke status- eller faktisk-sensoren)."`
  - `scenario_currency_mismatch`:
    - **en:** `"The scenario entity currency differs from the price feed currency while the currency factor is 1.0. Enter the conversion factor."`
    - **sv:** `"Scenariosensorns valuta skiljer sig från prisflödets valuta medan valutafaktorn är 1.0. Ange omräkningsfaktorn."`
    - **de:** `"Die Währung des Szenariosensors weicht bei Faktor 1.0 von der des Preis-Feeds ab. Geben Sie den Umrechnungsfaktor an."`
    - **fi:** `"Skenaariosensorin valuutta poikkeaa hintasyötteen valuutasta valuuttakertoimen ollessa 1.0. Anna muuntokerroin."`
    - **nb:** `"Scenariosensorens valuta avviker fra prisstrømmens valuta mens valutafaktoren er 1.0. Oppgi omregningsfaktoren."`
    - **da:** `"Scenariesensorens valuta afviger fra prisfeedets valuta mens valutafaktoren er 1.0. Indtast omregningsfaktoren."`
  - `scenario_invalid_number`:
    - **en:** `"Enter a valid finite number in range."`
    - **sv:** `"Ange ett giltigt ändligt tal inom intervallet."`
    - **de:** `"Geben Sie eine gültige endliche Zahl im Bereich ein."`
    - **fi:** `"Anna kelvollinen äärellinen luku sallitulla välillä."`
    - **nb:** `"Oppgi et gyldig endelig tall innenfor området."`
    - **da:** `"Indtast et gyldigt endeligt tal inden for området."`

- **`issues.scenario_external_offer` (`title`, `description`, `fix_flow.step.confirm`, `selector.scenario_offer_action`):**
  - **`title`:**
    - **en:** `"Optional scenario source detected: ha-nuclear-whatif"`
    - **sv:** `"Valfri scenariokälla hittad: ha-nuclear-whatif"`
    - **de:** `"Optionale Szenarioquelle erkannt: ha-nuclear-whatif"`
    - **fi:** `"Valinnainen skenaariolähde havaittu: ha-nuclear-whatif"`
    - **nb:** `"Valgfri scenariokilde funnet: ha-nuclear-whatif"`
    - **da:** `"Valgfri scenariekilde fundet: ha-nuclear-whatif"`
  - **`description` (`fixable=True`):**
    - **en:** `"Heat Pump Cost Optimizer detected the integration owner's (tvofi's) own companion integration ha-nuclear-whatif, one example of a hypothetical, counterfactual Nordic day-ahead price source. No data is read until you opt in. Choose Fix to connect it to the Scenario savings column or decline so this is not offered again."`
    - **sv:** `"Heat Pump Cost Optimizer upptäckte integrationsägarens (tvofis) egen integration ha-nuclear-whatif, ett exempel på en hypotetisk, kontrafaktisk nordisk spotpriskälla. Ingen data läses innan du godkänner. Välj Åtgärda för att ansluta den till kolumnen Scenariobesparing eller avböj så att frågan inte visas igen."`
    - **de:** `"Heat Pump Cost Optimizer hat die eigene Begleitintegration des Autors (tvofi), ha-nuclear-whatif, erkannt — ein Beispiel für eine hypothetische, kontrafaktische nordische Day-Ahead-Preisquelle. Es werden keine Daten gelesen, bevor Sie zustimmen. Wählen Sie Korrigieren, um sie mit der Spalte Szenario-Ersparnis zu verbinden oder abzulehnen."`
    - **fi:** `"Heat Pump Cost Optimizer havaitsi integraation tekijän (tvofi) oman ha-nuclear-whatif-integraation, joka on yksi esimerkki hypoteettisesta, kontrafaktuaalisesta pohjoismaisesta spot-hintalähteestä. Tietoja ei lueta ennen suostumustasi. Valitse Korjaa yhdistääksesi sen Skenaariosäästö-sarakkeeseen tai hylätäksesi tarjouksen pysyvästi."`
    - **nb:** `"Heat Pump Cost Optimizer oppdaget integrasjonseierens (tvofis) egen tilleggsintegrasjon ha-nuclear-whatif, et eksempel på en hypotetisk, kontrafaktisk nordisk spotpriskilde. Ingen data leses før du samtykker. Velg Fiks for å koble den til kolonnen Scenariobesparelse eller avslå så den ikke tilbys igjen."`
    - **da:** `"Heat Pump Cost Optimizer opdagede integrationsejerens (tvofis) egen ledsagende integration ha-nuclear-whatif, et eksempel på en hypotetisk, kontrafaktisk nordisk spotpriskilde. Der læses ingen data, før du tilvælger det. Vælg Ret for at forbinde den til kolonnen Scenariebesparelse eller afslå, så tilbuddet ikke gentages."`
  - **`fix_flow.step.confirm`:**
    - `title`:
      - **en:** `"Connect or decline ha-nuclear-whatif"`
      - **sv:** `"Anslut eller avböj ha-nuclear-whatif"`
      - **de:** `"Integration ha-nuclear-whatif verbinden oder ablehnen"`
      - **fi:** `"Yhdistä tai hylkää ha-nuclear-whatif"`
      - **nb:** `"Koble til eller avslå ha-nuclear-whatif"`
      - **da:** `"Forbind eller afslå ha-nuclear-whatif"`
    - `description` (`{currency}`):
      - **en:** `"Example integration ha-nuclear-whatif is tvofi's own integration and serves as one example scenario source publishing hypothetical, counterfactual Nordic day-ahead prices. Nothing working depends on it and no prices are read until you choose Connect. Figures use your feed currency ({currency})."`
      - **sv:** `"Exempelintegrationen ha-nuclear-whatif är tvofis egen integration och fungerar som ett exempel på en scenariokälla med hypotetiska, kontrafaktiska nordiska spotpriser. Inget som fungerar i dag beror på den och inga priser läses innan du väljer Anslut. Belopp anges i din prisvaluta ({currency})."`
      - **de:** `"Die Beispielintegration ha-nuclear-whatif ist die eigene Integration von tvofi und dient als eine Beispielquelle für hypothetische, kontrafaktische nordische Day-Ahead-Preise. Keine bestehende Funktion hängt davon ab, und vor Ihrer Wahl von Verbinden werden keine Preise gelesen. Beträge verwenden Ihre Feed-Währung ({currency})."`
      - **fi:** `"Esimerkkiliitännäinen ha-nuclear-whatif on tvofin oma integraatio ja toimii yhtenä esimerkkinä hypoteettisia, kontrafaktuaalisia pohjoismaisia spot-hintoja julkaisevasta lähteestä. Mikään nykyinen toiminto ei riipu siitä eikä hintoja lueta ennen kuin valitset Yhdistä. Luvut käyttävät syötteen valuuttaa ({currency})."`
      - **nb:** `"Eksempelintegrasjonen ha-nuclear-whatif er tvofis egen integrasjon og fungerer som én eksempelkilde med hypotetiske, kontrafaktiske nordiske spotpriser. Ingenting som virker i dag avhenger av den, og ingen priser leses før du velger Koble til. Tall bruker prisstrømmens valuta ({currency})."`
      - **da:** `"Eksempelintegrationen ha-nuclear-whatif er tvofis egen integration og fungerer som én eksempelkilde med hypotetiske, kontrafaktiske nordiske spotpriser. Intet der virker i dag afhænger af den, og ingen priser læses, før du vælger Forbind. Tal bruger prisfeedets valuta ({currency})."`
    - `data.offer_action` & `data_description.offer_action` + `selector.scenario_offer_action.options`:
      - **en:** `"Choice"` / `"Connect enables Scenario savings with the selected sensor; Decline records no and keeps everything unchanged."` | `connect`: `"Connect ha-nuclear-whatif"`, `decline`: `"No thanks, do not offer again"`
      - **sv:** `"Val"` / `"Anslut aktiverar Scenariobesparing med vald sensor; Avböj sparar nej och lämnar allt oförändrat."` | `connect`: `"Anslut ha-nuclear-whatif"`, `decline`: `"Nej tack, fråga inte igen"`
      - **de:** `"Auswahl"` / `"Verbinden aktiviert die Szenario-Ersparnis mit dem gewählten Sensor; Ablehnen speichert Nein und lässt alles unverändert."` | `connect`: `"Integration ha-nuclear-whatif verbinden"`, `decline`: `"Nein danke, nicht erneut fragen"`
      - **fi:** `"Valinta"` / `"Yhdistä ottaa Skenaariosäästön käyttöön valitulla sensorilla; Hylkää tallentaa kieltävän vastauksen ja jättää kaiken ennalleen."` | `connect`: `"Yhdistä ha-nuclear-whatif"`, `decline`: `"Ei kiitos, älä kysy uudelleen"`
      - **nb:** `"Valg"` / `"Koble til aktiverer Scenariobesparelse med valgt sensor; Avslå lagrer nei og lar alt være uendret."` | `connect`: `"Koble til ha-nuclear-whatif"`, `decline`: `"Nei takk, ikke spør igjen"`
      - **da:** `"Valg"` / `"Forbind aktiverer Scenariebesparelse med den valgte sensor; Afslå gemmer nej og lader alt være uændret."` | `connect`: `"Forbind ha-nuclear-whatif"`, `decline`: `"Nej tak, spørg ikke igen"`
    - `data.scenario_entity` & `data_description.scenario_entity`, `data.scenario_currency_factor` & `data_description.scenario_currency_factor`: same translated strings as above (`{currency}` only in `data_description.scenario_currency_factor`).
    - `fix_flow.error`: `scenario_entity_required`, `scenario_entity_not_price`, `scenario_currency_mismatch`, `scenario_invalid_number`.

#### B. Dashboard card `www/heatpump-optimizer-card.js` `STRINGS`

Every key below goes in all 6 `STRINGS` dictionaries (`en`, `sv`, `de`, `fi`, `nb`, `da`), key-for-key:

| key | `en` | `sv` | `de` | `fi` | `nb` | `da` |
|---|---|---|---|---|---|---|
| `savings.col_scenario_savings` | `"Scenario savings"` | `"Scenariobesparing"` | `"Szenario-Ersparnis"` | `"Skenaariosäästö"` | `"Scenariobesparelse"` | `"Scenariebesparelse"` |
| `savings.toggle_scenario` | `"Scenario savings"` | `"Scenariobesparing"` | `"Szenario-Ersparnis"` | `"Skenaariosäästö"` | `"Scenariobesparelse"` | `"Scenariebesparelse"` |
| `savings.scenario_estimated` | `"partial ({pct}%)"` | `"delvis ({pct}%)"` | `"teilweise ({pct}%)"` | `"osittainen ({pct}%)"` | `"delvis ({pct}%)"` | `"delvis ({pct}%)"` |
| `savings.scenario_other_basis` | `"other scenario"` | `"annat scenario"` | `"anderes Szenario"` | `"muu skenaario"` | `"annet scenario"` | `"andet scenarie"` |
| `savings.scenario_counterfactual_note` | `"Hypothetical and counterfactual ({label}): reprices your executed heat pump consumption and thermostat baseline at scenario prices only; the schedule was not re-planned."` | `"Hypotetisk och kontrafaktisk ({label}): prissätter enbart din utförda förbrukning och termostatreferens med scenariopriser; schemat planerades inte om."` | `"Hypothetisch und kontrafaktisch ({label}): bewertet nur Ihren ausgeführten Verbrauch und die Thermostat-Referenz zu Szenariopreisen neu; der Plan wurde nicht neu optimiert."` | `"Hypoteettinen ja kontrafaktuaalinen ({label}): hinnoittelee uudelleen vain toteutuneen kulutuksen ja termostaattivertailun skenaariohinnoilla; aikataulua ei suunniteltu uudelleen."` | `"Hypotetisk og kontrafaktisk ({label}): priser kun ditt utførte forbruk og termostatreferanse på nytt med scenariopriser; planen ble ikke laget på nytt."` | `"Hypotetisk og kontrafaktisk ({label}): prissætter kun dit udførte forbrug og termostatreference på ny med scenariepriser; planen blev ikke genberegnet."` |
| `savings.scenario_external_attribution` | `"Example source: ha-nuclear-whatif (tvofi's own integration) publishing hypothetical, counterfactual Nordic day-ahead prices."` | `"Exempelkälla: ha-nuclear-whatif (tvofis egen integration) som publicerar hypotetiska, kontrafaktiska nordiska spotpriser."` | `"Beispielquelle: ha-nuclear-whatif (tvofis eigene Integration) mit hypothetischen, kontrafaktischen nordischen Day-Ahead-Preisen."` | `"Esimerkkilähde: ha-nuclear-whatif (tvofin oma integraatio), joka julkaisee hypoteettisia, kontrafaktuaalisia pohjoismaisia spot-hintoja."` | `"Eksempelkilde: ha-nuclear-whatif (tvofis egen integrasjon) som publiserer hypotetiske, kontrafaktiske nordiske spotpriser."` | `"Eksempelkilde: ha-nuclear-whatif (tvofis egen integration), der udgiver hypotetiske, kontrafaktiske nordiske spotpriser."` |
| `savings.scenario_unavailable` | `"Scenario price entity unavailable; current intervals are omitted."` | `"Scenarioprissensorn är otillgänglig; aktuella intervall utelämnas."` | `"Szenario-Preissensor nicht verfügbar; aktuelle Intervalle werden ausgelassen."` | `"Skenaariohintasensori ei ole käytettävissä; nykyiset jaksot jätetään pois."` | `"Scenarioprissensor utilgjengelig; gjeldende intervaller utelates."` | `"Scenarieprissensor utilgængelig; aktuelle intervaller udelades."` |
| `savings.scenario_currency_mismatch` | `"Scenario entity currency differs from feed currency while currency factor is 1.0."` | `"Scenariosensorns valuta skiljer sig från prisflödets medan valutafaktorn är 1.0."` | `"Die Währung des Szenariosensors weicht bei Faktor 1.0 von der des Preis-Feeds ab."` | `"Skenaariosensorin valuutta poikkeaa hintasyötteen valuutasta kertoimen ollessa 1.0."` | `"Scenariosensorens valuta avviker fra prisstrømmens mens faktoren er 1.0."` | `"Scenariesensorens valuta afviger fra prisfeedets mens faktoren er 1.0."` |
| `editor.show_scenario_savings` | `"Show Scenario savings column"` | `"Visa kolumnen Scenariobesparing"` | `"Spalte Szenario-Ersparnis anzeigen"` | `"Näytä Skenaariosäästö-sarake"` | `"Vis kolonnen Scenariobesparelse"` | `"Vis kolonnen Scenariebesparelse"` |
| `errors.cfg_show_scenario_savings` | `"heatpump-optimizer-card: 'show_scenario_savings' must be true or false"` | `"heatpump-optimizer-card: 'show_scenario_savings' måste vara true eller false"` | `"heatpump-optimizer-card: 'show_scenario_savings' muss true oder false sein"` | `"heatpump-optimizer-card: 'show_scenario_savings' arvon on oltava true tai false"` | `"heatpump-optimizer-card: 'show_scenario_savings' må være true eller false"` | `"heatpump-optimizer-card: 'show_scenario_savings' skal være true eller false"` |

### 3.7 Documentation updates & census parity (`Note N6`)

- **`docs/architecture.md`:** add `scenario_savings.py` and `scenario_offer.py` to module map (`:270-330`, `tests/entities.py:1232`); update `config_flow.py  # Setup flow plus 28 option pages` (`tests/entities.py:1296`); add `scenario_offer` to HA boundary importers list (`:335-341`, `tests/entities.py:1250`); update page counts (`27 -> 28`, `25 -> 26`, `:123`, `tests/doc_claims.py:1255, 1480`).
- **`README.md`:** update options menu count (`27 -> 28`, `25 -> 26`, `:954`, `tests/entities.py:741`, `tests/doc_claims.py:1480`); add Troubleshooting repair lead **`Optional scenario source detected: ha-nuclear-whatif`** matching `issues.scenario_external_offer.title` (`:1010, :1051`, `tests/doc_claims.py:4503, 4637`); in Removal (`:400`), document `.storage/heatpump_optimizer_scenario_offer` as an integration-wide store file **without** `<entry id>` syntax so `tests/entities.py:1686-1699` stays exact; summarize opt-in Scenario savings neutrally in Savings section (`:353-417`).
- **`docs/setup.md:307`:** update `27 options pages` -> `28 options pages` (`tests/doc_claims.py:1480`).
- **`docs/configuration.md`:** update `:9` (`28 options pages`), add `Configure optional scenario savings` (`Default`: `off`) to `### 1 · Basics` (`:50`) and a new `## Initial setup` table for `Scenario savings` (`tests/doc_claims.py:4612, 4646`), update `:307-313` (`**28 pages**`, `eighteen more behind **Advanced settings**`, `twenty-four times below`), add `Scenario savings` row to `Advanced settings` summary table (`:332`, `tests/entities.py:757`), and add `### Scenario savings` section right after `### Transfer fees and contract` (`:1460`, before `### Heat curve control`, `:1474`) with matching defaults (`off`, `Built-in price scenario template`, `Flat hypothetical price`, `1.0`, `1.0`, `0.0`, `none`, `1.0`).
- **`docs/dashboard-card.md`:** document Scenario savings column, chip, and counterfactual note under Savings (`:677`) and add `show_scenario_savings` (`boolean`, `true`) to `## Configuration options` YAML & table (`:1118-1160`, `tests/doc_claims.py:4634`).

### 3.8 Neutrality (binding)

Code, strings, docs, PR body, and commits describe `ha-nuclear-whatif` solely as an example optional scenario source created by `tvofi` publishing hypothetical, counterfactual Nordic day-ahead prices. Nothing states or implies an opinion or policy view (`CLAUDE.md` 'What the repository may carry').

---

## 4. Alternatives lost, and decisions routed to owner (`decision: owner`)

### Alternatives considered & rejected
1. **Per-interval history store to backfill past 60 days:** adds ~17.5k rows/year/entry on Raspberry Pi (D9 violation) to an aggregate-only ledger (`ledger.py:332`) AND lacks historic `baseline_kw` before enablement. Rejected; routed below as `D1`.
2. **Repricing monthly aggregates at scenario monthly mean:** destroys hourly price arbitrage, which is what the Savings tab measures (`ledger.py:562`). Rejected.
3. **HA switch entity for card column visibility:** mutates entity registry on every install (breaking null control) and triggers entry reloads on toggle. Rejected; browser `localStorage` + optional YAML/editor key (`Note N2`) stays invisible when off.
4. **Row methods on `MonthlyLedger`:** `MonthlyLedger` already exceeds 300 LOC (`ledger.py:332`, `344` LOC); moving `build_savings_row` to module level in `ledger.py` pays `class_excess_loc` while keeping savings ownership in `ledger.py`.

### Routed owner decisions (`decision: owner` — owner confirms before fixer dispatch)
- **`decision: owner` (D1 — Backfill vs from-enable):** `ledger.py:417` stores monthly aggregates only, so this design accumulates scenario savings from the moment enabled onward (first month starts partial), leaving earlier months' scenario columns `None` even where `ha-nuclear-whatif` publishes a 60-day historical series. Alternative (per-interval history store) was rejected on D9 Pi storage/CPU cost and missing historic `baseline_kw`. Owner confirms from-enable accumulation before fixer starts.
- **`decision: owner` (D2 — Closed-month partial extrapolation):** This design extrapolates a closed month booked with partial scenario coverage (`0.5 <= scenario_coverage < 1.0`, e.g., enabled mid-month) up to full month via `1.0 / scenario_coverage` (`scenario_estimated = True`), whereas the primary extrapolates only open months (`coverage_factor`, `ledger.py:186`) and leaves closed months at `factor = 1.0`. Product choice: owner confirms whether closed months with `0.5 <= scenario_coverage < 1.0` should be extrapolated (`scenario_estimated = True`), shown unextrapolated (`scenario_coverage` only, no `1 / scenario_coverage`), or withheld (`None`) when `< 1.0`.

---

## 5. Sibling sites, tail traces, and D12 matrix

**Sibling audit (`grep -n "savings_months\|month_summary(\|SavingsMonth" custom_components/heatpump_optimizer/*.py custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`):**
- `ledger.py:516, 559, 763`: `month_summary` and `freeze_month_report` skip `"scenario_*"` lines; `MonthlyLedger.savings_months` delegates row building to module-level `ledger.build_savings_row`.
- `coordinator.py:7844, 7886` (`_grid_view`), `:9829` (`_pending_prediction`), `:10000, :10042` (`_accumulate_energy`).
- `payload.py:283` (`SavingsMonth`), `sensor.py:526` (`MonthlySavingsSensor`), `notifier.py:93` (`_monthly_receipt` reads primary keys only, unchanged), `www/heatpump-optimizer-card.js:18948`, `:19369`, `docs/dashboard-card.md:677, 1118`, `docs/configuration.md:50, 307, 332, 1460`, `docs/setup.md:307`, `docs/architecture.md:123, 270-341`, `README.md:400, 954, 1010`.

**Tail trace of reused helpers:** `prices_from_entity_attributes` (`price_model.py:849`) reads `unit_of_measurement`, `raw_today`, `raw_tomorrow`, `today`, `tomorrow`, `_raw_start` (`:810`: `start`/`starts_at`/`startsAt`), and `_raw_value` (`:823`: `value`/`total`/`price`). Passing `vat=1.0, surcharge=0.0` produces feed-unit normalized prices before currency multiplication; `apply_price_adjustments` (`:832`) then applies `vat` and `surcharge` in feed currency. `currency.declared_currency` (`currency.py:49`) parses `<ISO>/<energy>` or `currency` attribute; `currency.figure_currency` (`:77`) gives feed currency consistently across Tibber, entity feeds, and empty `{}` setup schemas.

**D12 Combination Matrix (every row has a matching test in §6 and asserts unchanged primary columns):**

| cell | behaviour |
|---|---|
| **Null control (option off, no `nuclear_whatif`)** on golden plants (`coord_minimal`, `coord_two_zone`, `coord_dhw`, `coord_grid_fee`, `coord_all_features`) + initial setup unticked + untouched `nightly_ha` A5 resubmit | `entry.data`, `entry.options`, ledger store, `.storage/heatpump_optimizer_scenario_offer` absent, payload, diagnostics, entity registry, `editor_schema`, and all rendered card pages byte-identical; `config_flow.json` claimed/re-recorded only for the `user` checkbox + `scenario_savings` flow |
| **Offer declined (setup `scenario-savings-enabled=False`, options `True -> False`, or `scenario_external_offer` declined)** | `scenario_offer` store sets both `install_declined=True` and `connect_declined=True`; `{external_offer}` renders `""`; zero `nuclear_whatif` states read; `entry.data`, `entry.options`, ledger, payload, entities, card stay **byte-identical**; restarts suppress `scenario_external_offer` |
| **Post-restart detection (`nuclear_whatif` installed)** -> Connect vs `StatusSensor`/`actual` excluded | Issue `scenario_external_offer` raised once after startup (`is_running` or `EVENT_HOMEASSISTANT_STARTED`); zero `hass.states` read before Connect; Connect pre-selects hypothetical `PriceSensor` (`hypothetical=True`), excludes `StatusSensor` (`_status`) & `actual` (`_actual`), enables option & reloads |
| **Install link selection (Marketplace 2026.11+ vs pre-2026.11 HACS vs manual)** | `"marketplace"` loaded -> `marketplace_repository` redirect; `"hacs"` only -> `hacs_repository` redirect; neither -> plain `https://github.com/tvofi/ha-nuclear-whatif#installation` only |
| **Single zone / two zones (`two_zone_mode` off/on)** | Identical kWh basis from primary settlement; same scenario row keys |
| **DHW tank / combi tank (`combi_tank`) / no DHW** | `actual_kwh` includes hot-water share as primary settles it; scenario prices identical kWh |
| **Buffer tank present (`>= 100 L` + mixing valve) / absent (`< 100 L` or none)** | `optimizer.py:994-1018` folds buffer tank heat delta into `stored_kw_th` (when present) or omits buffer (`bufs is None`); `ledger.build_savings_row` prices `stored_kw_th` at scenario actual's mean kWh price (`scenario_actual["sek"] / scenario_actual["kwh"] * scale`) |
| **Power sensor absent (`heat_pump_power_entity` unset)** | `_accumulate_energy` (`coordinator.py:10039-10040`) sets `actual = planned_total`, calibration = `1.0`, and scenario prices the plan's kWh identically |
| **Cooling mode / summer no-heating season** | Follows primary: `add_savings_settlement` return boolean + `baseline_kw` / `actual_kwh` govern booking verbatim; if primary skips (`False`), scenario skips |
| **Immersion / resistive heater present** (`dhw_booster` / `backup_heater` / `immersion_feedback_enabled`) | Resistive kWh remain inside `actual_kwh` (`ledger.py:435`, booked before `resistive_carve_out` at `coordinator.py:10095`) and are repriced at scenario price + grid fee; receipt carve-out lines stay untouched (`freeze_month_report` `:791`) |
| **Wood / secondary heat configured (`external_heat_entity`)** | Non-electric `fuel:*` SEK scales by `factor` alone (`fuel_factor = factor`, never `/ scenario_coverage`); `unpriced` and `saving_wood_cost` follow primary |
| **Price source `tibber` / `entity` / none (`stale` / no price)** | `scaled` tracks feed's interval spot; entity scenario applies currency factor before VAT/surcharge; when primary has no price (`add_savings_settlement -> False`), scenario (including `flat`) books nothing |
| **`grid_fee_mode` none / rules / entity** | Same per-kWh `grid_fee` added to `scenario_price` at booking |
| **Scenario entity missing, unavailable, or diagnostic `StatusSensor`/`actual`** | Selector & submit exclude/reject diagnostic & `actual` sensors (`scenario_entity_not_price`); unavailable entity returns `(None, "entity_unavailable")`; interval omitted cleanly |
| **Currency differs, `scenario_currency_factor == 1.0`** | Form rejects with `scenario_currency_mismatch`; runtime change sets status `currency_mismatch`, skips booking, suppresses scenario figures |
| **Partial months (open mid-month; closed mid-month)** | Open month composes `line_factor = factor / scenario_coverage`; closed month uses `factor = 1.0` (per D2); below `0.5` saving is `None` (`scenario_coverage` kept) |
| **Scenario config changed mid-month** | Open month wipes `scenario_*` lines & `scenario_hours`/`scenario_basis` meta and restarts; closed month keeps stored data and marks `scenario_other_basis = True` with `None` values |
| **`old_basis` / `below_meter_floor`** | Inherited from shared `ledger.build_savings_row`; scenario saving suppressed (`None`), matching primary |

**Out of scope / dismissed explicitly as no-pricing-input:** mixing valve (`mixing_valve_mode`), emitter (`lower_floor_emitter`, `upper_floor_emitter`), control surface (on/off switch, flow/room setpoint entity, heat-curve MQTT/offset/persistent, compressor frequency), construction era (`building_era`), building structure/foundation, compressor modulation/on-off, duty/hysteresis, heat curve slope/bias, weather/wind/rain physics, and unit conversions outside `scenario-currency-factor`: none enter `HeatPumpOptimizer`, actuators, or thermal simulation.

---

## 6. Evidence plan (`fixer.md` steps 2–4)

- **Failing tests first (`tests/features.py` beside `_rl_savings` `:22301`, `tests/config_flow_steps.py`, `tests/finite_boundary.py`, `tests/entities.py`, `tests/card.mjs`, committed synthetic harness in `dev/audit/harnesses/`):**
  1. Hand-priced 48-interval synthetic ledger & `scenario_savings` unit tests (`flat`, `scaled`, `price_entity` & `nuclear_whatif` 15-min `EUR/MWh` + currency factor before VAT/surcharge order, unchanged primary row).
  2. Separate open-month (`factor = 2.0`, `scenario_coverage = 0.5 -> line_factor = 4.0`, `fuel_factor = 2.0`) and closed-month (`factor = 1.0`, `scenario_coverage = 0.75` vs `< 0.5` withheld) tests (`Note N1`).
  3. Open-month fingerprint change restart & closed-month `scenario_other_basis` flag.
  4. **Load-bearing receipt test (`Note N4`):** enables Scenario savings, books `scenario_*` lines, runs `month_summary` (`:516`) and `freeze_month_report` (`:791`) -> asserts identical receipt & `billed_total` vs option-off control, failing when either `"scenario_"` prefix skip is removed.
  5. **Plant D12 rows:** buffer tank present (`stored_kw_th` non-zero repriced at `scenario_actual` mean) vs absent; power sensor absent (`actual_power_kw=None` -> calibration `1.0`, plan kWh repriced); cooling mode / blocked space following primary `add_savings_settlement` return; immersion/resistive heater (`dhw_booster=True`) keeping resistive kWh inside `scenario_actual` without altering receipt lines.
  6. **Finite-boundary 6-arm suite (`tests/finite_boundary.py`, Revise point 2):** register `"scenario_offer"` in `LOADERS`, `_healthy_payloads()`, `_a4_seed()`, `LEAD_OPT_OUTS`, `_a6_savers()`, plus integration-wide store key handling; pass all 6 arms (corrupt JSON quarantine, corrupt field preserves 2 valid flags, missing store issues `store_version` / `store_version_newer` via `SCENARIO_OFFER_STORE_VERSION`, round-trip stability).
  7. **Setup, Options, Offer & Lifecycle tests (`tests/config_flow_steps.py`, Revise pts 1 & 3, `N7`, `N8`):** unticked `user` keeps `flow._data == {**FIRST_SCREEN, **USER_SENSORS}` (`:7949`) and `DATA_ONLY == {"name"}` (`:8927`) with no store file; reconfigure preserves scenario options and hides `scenario_savings_enabled`; `async_step_scenario_savings(None)` renders cleanly on empty `_data`; setup decline (`scenario-savings-enabled=False` on `config.step.scenario_savings`) persists `install_declined=True, connect_declined=True`, renders `external_offer == ""`, and suppresses subsequent `scenario_external_offer` repair; options `True -> False` sets both flags while untouched `False -> False` writes nothing; `nuclear_whatif` filtering excludes `_status` (`StatusSensor`) and `_actual` (`hypothetical=False`), rejects them if submitted (`scenario_entity_not_price`), pre-selects valid `PriceSensor` on Connect, reads zero states before Connect, and selects Marketplace / HACS / manual `#installation` URL correctly.
  8. **Card & Null Controls (`tests/card.mjs`):** 6th column, toggle chip + localStorage seed, counterfactual note + `ha-nuclear-whatif` attribution, `STRINGS` 6-lang parity, **and (`Note N2`)** `editor._schema()`, `editor._data()`, global CSS, and 5-column Savings table unchanged when rows lack scenario keys.
  9. **Translation, Settings Index & Doc parity (`tests/entities.py`, `tests/doc_claims.py`, `N5`, `N6`, `N8`):** 6-lang parity (including `EXTERNAL_OFFER_TEXT`), zero `{currency}` in `.data` labels (`settings_index.find_settings` renders cleanly), `docs/architecture.md` map/boundary/counts, `docs/configuration.md` defaults & tables, `docs/setup.md`, `docs/dashboard-card.md`, `README.md` menu count / repair lead / store census, `_ec_unclassified == []`, and HA floor check (`tests/ha_floor.py check`).
- **Null controls & Goldens (`tests/golden/`):** 5 coordinator goldens untouched; `tests/golden/config_flow.json` explicitly claimed in `tests/golden/claimed_drift.txt` and re-recorded via `tests/golden.py --record --only config_flow`; `card_drift.mjs` shows zero drift across all existing card snapshots including `editor_schema`.
- **Mutation targets:** (1) primary `add_savings_settlement` True gate before scenario booking, (2) `"scenario_"` prefix skip in BOTH `month_summary` and `freeze_month_report` (`Note N4`), (3) currency factor applied BEFORE VAT/surcharge + mismatch refusal at factor `1.0`, (4) open/closed `scenario_coverage` composition & `< 0.5` suppression (`Note N1`), (5) `scenario_basis` fingerprint wipe/other-basis check, (6) `if scenario_savings_enabled:` guard in `coordinator.py`, (7) `install_declined or connect_declined or connect_offered` gate in `scenario_offer.py`, (8) `StatusSensor`/`actual` exclusion filter on `nuclear_whatif`, (9) `{external_offer}` substitution omitting `{install_url}` on decline.

---

## 7. Hot files, serial position, ratchet, and carries

- **Hot files:** `ledger.py`, `scenario_savings.py` (new, classified in `tests/features.py` & `docs/architecture.md`), `scenario_offer.py` (new, classified in `tests/config_flow_steps.py` & `docs/architecture.md` HA boundary), `store.py`, `coordinator.py`, `config_flow.py`, `entry_config.py`, `const.py`, `sensor.py`, `payload.py`, `__init__.py`, `repairs.py`, `manifest.json`, `strings.json` + 6 `translations/*.json`, `www/heatpump-optimizer-card.js`, `docs/{architecture,setup,configuration,dashboard-card}.md`, `README.md`, `tests/{finite_boundary,features,config_flow_steps,entities,harness,ha_contract}.py`, `tests/hastub/homeassistant/const.py`, `tests/ha_floor_names.json`, `tests/card.mjs`, `tests/golden/{config_flow.json,claimed_drift.txt}`.
- **Serial position:** **After `R11-AI-SETUP-ASSISTANT` (`#4271`)** (`after: ["R11-AI-SETUP-ASSISTANT"]`). Register `scenario_savings` in `#4271`'s `_SAVES` page save table once merged. Also serialize PR pushes against any open PR editing `coordinator.py`, `config_flow.py`, or `www/heatpump-optimizer-card.js` (`#4282`, `#4273`, `#4154`).
- **Structural ratchet (`tests/structure.py`, `tests/structure_budgets.json`, `Note N9`):**
  - Measured baseline at `5d7d53fc`: `class_excess_loc=16759`, `module_excess_loc=21593` (at budget; PR `#4271` re-records `16623` / `21526`).
  - Class excess: `MonthlyLedger` (`ledger.py:332-675`) is `344` LOC (`44` LOC over `300`), yielding at most **44 lines** of `class_excess_loc` credit when moving `build_savings_row` + `_fuel_columns` out to `ledger.py` module scope; meanwhile `HeatPumpOptimizerConfigFlow` (`692` LOC), `HeatPumpOptimizerOptionsFlow` (`771` LOC), and `HeatPumpOptimizerCoordinator` (`7522` LOC) sit over 300. Keep flow/coordinator method additions tiny by delegating offer/validation/booking helpers into `scenario_offer.py` / `scenario_savings.py` and registering `options.step.scenario_savings` via `#4271`'s `_registry_step` + `_SAVES`.
  - Module excess: `config_flow.py` (`4148`), `coordinator.py` (`11121`), and `sensor.py` (`3070`) already exceed `2000` (`MODULE_LOC_LIMIT`); `ledger.py` (`871`), `scenario_savings.py` (`<300`), and `scenario_offer.py` (`<250`) sit well under `2000` (0 excess). Keep edits in `config_flow.py`, `coordinator.py`, and `sensor.py` compact and offset with cohesive extractions into `scenario_offer.py` / `scenario_savings.py`. Preserve `const_modules_over_50 == 4`, `coordinator_attrs == 133`, `import_cycle_modules == 0`, `dead_* == 0`.
  - Fixer runs `tests/structure.py` and `tools/audit/archscore/score.py --diff` immediately after `#4271` merges; if any net budget raise remains after paying what is sound, stops and requests explicit owner confirmation per `CLAUDE.md` rule 2 before pushing.
- **Carries received (`R11-OWNER-SCENARIO-SAVINGS`):** verdict items `N1`–`N9` (`N1`–`N4` from Round 1, `N5`–`N9` from Round 2 — all integrated in §§2, 3, 5, 6, 7).

---

## 8. Disposition checklist (Verdict `41a5cd4e95` & 2026-12-13 APPROVED ADDITION)

- **Round-2 Revise point 1 (`nuclear_whatif` domain & entity filtering):** fixed across §2, §3.1, §3.2, §3.5, §5, §6; `nuclear_whatif` used in `manifest.json` `after_dependencies`, discovery, and selector filters (`ha-nuclear-whatif` in URLs/prose only); `StatusSensor` (`_status` / diagnostic) and `actual` (`hypothetical=False`) excluded in selector/Connect and rejected if submitted (`scenario_entity_not_price`).
- **Round-2 Revise point 2 (`store.py` & `tests/finite_boundary.py` persistence):** fixed across §2, §3.5, §6, §7; named constant `SCENARIO_OFFER_STORE_VERSION`, schema registered in `store.DOMAINS`, wired into `tests/finite_boundary.py` `LOADERS` and Arms 2–6 for integration-wide store key, `store.py` & `tests/finite_boundary.py` listed in §§2, 6, 7.
- **Round-2 Revise point 3 (`{external_offer}` & setup decline persistence):** fixed across §3.5, §3.6, §5, §6; 6-language `EXTERNAL_OFFER_TEXT` dict formats `{external_offer}` conditionally (passing `""` on decline so `{install_url}` never appears literally or fails `tests/entities.py:11125`); setup decline (`scenario-savings-enabled=False` on `config.step.scenario_savings`), options `True -> False`, and repair decline persist both `install_declined=True` and `connect_declined=True`; startup checks both.
- **Carries `N5`–`N9`:** `N5` (all `{currency}` removed from `.data` labels, kept in `.data_description` + step `description`, `_ByHass` widget unit), `N6` (`docs/architecture.md`, `README.md`, `docs/configuration.md`, `docs/setup.md`, `docs/dashboard-card.md` added across §§2, 3.7, 5, 6, 7 with exact page counts & defaults), `N7` (`user` appends `scenario_savings_enabled` only when `self._reconfigure_entry is None`, pops cleanly, `async_step_scenario_savings(None)` handles empty `_data`), `N8` (`scenario_offer.py` uses `EntryConfig.from_mapping(...)`), `N9` (explicit `tests/structure.py` baseline numbers, 44 LOC `MonthlyLedger` credit + module excess plan, `CLAUDE.md` rule 2 stop gate).
- **Routed `decision: owner` (`D1`, `D2`):** preserved visibly in §4.
- **APPROVED ADDITION Clauses (1)–(8):** (1) example source, (2) hypothetical & counterfactual labels everywhere, (3) owner `tvofi`'s own integration stated plainly, (4) off by default, offered once, "no" remembered across setup/restart, nothing depends on it, (5) Marketplace/HACS redirects vs plain install link, never self-downloads, (6) post-restart `nuclear_whatif` detection & opt-in repair, zero pre-opt-in state reads, (7) data contract, D12 matrix + decline null control, and all 6-language UI strings, (8) HA 2026.11+ Marketplace & Core dependency rules cited.
