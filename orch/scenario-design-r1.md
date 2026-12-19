# Design: R11-OWNER-SCENARIO-SAVINGS (architect note, decision 0014)

Base 884ac91c80b41cb9b7d40d73830bf97e43f94684 (origin/main at dispatch). There is no predecessor (`After: none`), so the code was read at the base. External source read: tvofi/ha-nuclear-whatif at 3ea867485a80910f5563cdaff0584c62fa1d7314. No finder harness exists because this is an owner report: the owner's ask (tvofi, 2026-12-13, quoted in the group brief) is the evidence. Step 6 names the fixture and failing tests.

## 1. What the tree allows, and what that decides

The ledger keeps **monthly aggregates only**. `add_savings_settlement` (custom_components/heatpump_optimizer/ledger.py:417) books each interval's kWh already priced at `spot + grid_fee`. No per-interval record survives, so a past month cannot be re-priced.

**Decision:** scenario lines are booked **at settlement, beside the savings lines, over the same intervals**. The scenario price is captured at the same moment the plan captures `"spot_price"` (coordinator.py:9852). The column therefore accumulates from the moment the user enables it, and the first month is a partial month (section 3).

The kWh basis is unchanged: the plan as executed, the modelled thermostat and the metered energy. The only thing that changes is the price per interval. The column does **not** show what the optimiser would have saved under those prices, because the plan itself would have differed. The user docs must say this in those words.

## 2. Owning seam, and the modules that only call it

- **Owner: the ledger's savings accounting** (`ledger.py`; seam `grid` in tests/seam_map.json, as for `_async_save_ledger`). The scenario arithmetic goes in **one new leaf module beside it**, the scenario module, with no Home Assistant imports. It holds:
  - price resolution for one interval;
  - booking from a settled pending snapshot;
  - row building.
- `MonthlyLedger` gains no method. Its row body moves out (section 7), so the primary row and the scenario row are one function called with two sets of price lines.
- **Callers only:**
  - coordinator `_accumulate_energy` (core): one key in the pending snapshot, one booking call.
  - `_build_data_dict` (views): rows are merged only when the option is on.
  - `MonthlySavingsSensor` (sensor.py:526 "MonthlySavingsSensor"): one attribute, only when the option is on.
  - config_flow.py and entry_config.py: keys.
  - The card.
  - Docs.

  None of these takes a second decision, so the change has one owner and the note does not stop.

## 3. Shape

Planned names are written hyphenated because they do not exist in the tree yet (brief-citations remedy 1). The fixer spells each one in snake_case.

**Configuration.** Every key is new and none uses a "what-if" or "simulate" name. All are absent unless the user enables the option.

| key (prose; new) | values | meaning |
|---|---|---|
| scenario-savings-enabled | bool, default off | gates booking and publication |
| scenario-source | template / nuclear-whatif | (a) or (b) of the brief |
| scenario-template | flat / scaled / price-entity | the kind of template, for source (a) |
| scenario-flat-price | number, per kWh in the feed's currency | flat |
| scenario-scale, scenario-offset | default 1.0 / 0.0 | scaled: actual interval spot × scale + offset |
| scenario-entity | entity | price-entity, or the integration's price sensor for (b) |
| scenario-currency-factor | default 1.0 | feed-currency units per unit of the entity's currency |

- **Source (b)** is the entity kind with these differences:
  - Its selector is filtered to the integration domain nuclear-whatif (spelled with an underscore in Home Assistant).
  - Its label describes what the integration provides: "Price sensor of the ha-nuclear-whatif integration (hypothetical Nordic day-ahead prices)".
  - That sensor publishes `today`/`tomorrow` lists of `start`/`value` in EUR/MWh, in 15-minute periods.
- **Entity rows** reuse `prices_from_entity_attributes` (price_model.py:849). It reads the unit, `raw_today`/`today`, and the configured VAT and surcharge, which `apply_price_adjustments` applies (price_model.py:832). The value is multiplied by scenario-currency-factor **before** the VAT and surcharge, so the scenario price is in the same terms as `_current_spot_price`.
- **Currency check.** The options page and the setup page refuse the entity with the error scenario-currency-mismatch when `declared_currency` (currency.py:49) of the entity differs from the feed's currency and the factor is still 1.0.

**Data flow.** The diagram covers before and after; the new parts are marked +.

```
prediction: pending = {..., spot_price, grid_fee, + scenario-price}   (scenario module: price at `now`, or None)
settlement: observe_spot_and_settle_savings(when, spot, pending, kWh, dt)
              └ add_savings_settlement(...) -> True
                  + scenario booking(month, pending, kWh, dt)   only if True and scenario-price finite
publish:    savings_months rows  + scenario keys merged per row (option on only)
card:       savings tab          + "Scenario savings" column and a toggle chip (only if rows carry the keys)
```

**Booked per month.** The scenario lines are scenario-baseline, scenario-actual and scenario-comfort. Their kWh equal those of the matching savings lines, and they are priced at the scenario price plus `grid_fee`.

Meta entries:
- scenario-hours: dt for each interval the scenario module booked.
- scenario-basis: a CRC32 of the canonical scenario config, stored as a number because meta values are numeric `{sum,count}`.

A booking whose fingerprint differs from the open month's stamp clears that month's scenario lines and meta, then restamps them. A closed month whose stamp differs from the current config publishes its columns with no scenario saving and the flag scenario-other-basis. This follows the `REFERENCE_BASIS_META` precedent.

**Row keys**, merged into a `SavingsMonth` (payload.py:283 "SavingsMonth") **only when the option is on**:
- scenario-baseline-sek, scenario-actual-sek and scenario-savings-sek. These use the primary definition (`savings_months`, ledger.py:559): the same calibration, stored heat priced at the scenario actual's mean kWh price, comfort, fuel subtracted and unscaled, `old_basis`, and `below_meter_floor`.
- scenario-coverage = scenario-hours / `settled_hours`.
- scenario-estimated.
- scenario-other-basis.

**Partial months.** These follow the open month's `coverage_factor` convention: hours scale money. The covered figure is divided by scenario-coverage and flagged scenario-estimated. Below a coverage of 0.5 the saving is null and the coverage is published.

**Sensor attribute.** scenario-savings carries {source, template, label, status}, where status is `ok`, entity-unavailable or currency-mismatch. It is published only when the option is on and is added to `_unrecorded_attributes`.

**Card.**
- A fifth data column, header "Scenario savings", with the scenario label under the table.
- A chip on the savings tab that shows or hides the column. It is persisted per card in localStorage, keyed like `Legend` (card :11871), and seeded from a new boolean card key show-scenario-savings, default true.
- None of this renders when the rows carry no scenario keys.
- Strings go in all six card dictionaries and in strings.json plus translations/*.json (en, sv, de, fi, nb, da).

**Invariants.**
- The scenario price is display-only. It never reaches the optimiser, the plan, the price tiles, the notifier, the receipts or any statistic. `freeze_month_report` (ledger.py:763) and `month_summary` (ledger.py:516) skip the scenario line prefix.
- A scenario line books only where `add_savings_settlement` booked.
- **Null control:** with the option never enabled, these are byte-identical to today: the entry data (the setup flow writes the key only when it is ticked), the ledger store, the payload, the sensor attributes, the diagnostics and every rendered card page.
- If the user enables the option and later disables it, publication stops and the stored scenario lines stay until `KEEP_MONTHS` prunes them.

**Setup and options.**
- Setup: a checkbox on the `user` step (config_flow.py:2723 "async_step_user"), off by default. Ticking it inserts a scenario-savings step before `user_sensors`.
- Options: a page with the same name in `_OPTION_PAGES` (config_flow.py:1580 "_OPTION_PAGES"), under `_ADVANCED` after the grid-fees row, beside the price source it qualifies.

**Neutrality (binding).** Strings, docs, the PR and the commits describe source (b) only by what it publishes: hypothetical model prices per bidding zone. No string or comment states or implies a view on it. The docs link its repository and repeat its own note that its values are hypothetical estimates.

## 4. Alternatives, and why each lost

1. **A per-interval history store, so any month can be re-priced, including the 60-day backfill of the integration's statistics.** This lost because:
   - it adds about 17.5k rows per year per entry, which falls under the D9 Pi budget, to a store that is aggregate-only by design;
   - it still has no `baseline_kw` before the store existed, so it cannot reach back further than settlement booking does.
2. **Re-pricing the month aggregates at the scenario's monthly mean price.** This lost because it erases timing, which is the saving the tab measures: at one flat price the saving is volume alone (the docstring of `savings_months`).
3. **A card toggle that writes the config option through a switch entity.** This lost because the switch entity would exist on every install, which breaks the null control (the entity registry differs). It would also write entry options, and every write reloads the entry.
4. **Methods on `MonthlyLedger`.** This lost because the class is already over 300 LOC, so the `class_excess_loc` metric would grow.

## 5. Sibling sites and the D12 matrix

**Sites.** Each of these is covered:

```
grep -n "savings_months\|month_summary(\|SavingsMonth" custom_components/heatpump_optimizer/*.py custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
```

Its hits are ledger, coordinator :7881, sensor, payload, notifier.py:101 (which reads only the existing keys and is unchanged), coordinator :9240 (which reads the `spot` line and is unchanged) and the card.

**Reused function traced to its tail.** `prices_from_entity_attributes` reads `unit_of_measurement`, `raw_today`, `raw_tomorrow`, `today`, `tomorrow`, `start`/`starts_at`/`startsAt` and `value`. It also reads VAT and surcharge through `apply_price_adjustments`. The fixer runs the `bugclasses.json` class checks of its seam on the new call.

**Matrix.** Every row is a test in step 6. Each row also asserts that the primary columns are unchanged.

| cell | behaviour |
|---|---|
| option off, every golden plant (coord_minimal, coord_two_zone, coord_dhw, coord_grid_fee, coord_all_features) | **null control**: payload, store and diagnostics are byte-identical; card_drift.mjs shows no card claim |
| single zone / two zones (two_zone_mode off/on) | kWh-only re-pricing; the same row keys |
| DHW tank / combi (combi_tank) / no DHW | actual kWh includes the hot-water share as today; the scenario prices the same kWh |
| wood (CONF_EXTERNAL_HEAT_ENTITY present) | fuel lines are subtracted unscaled and unchanged; `saving_wood_cost` follows the primary |
| price_source tibber / entity | scaled is relative to the feed's spot; on Tibber the entity kind applies the configured VAT and surcharge, as the docs state |
| no price (CONF_PRICE_ENTITY absent or a stale feed) | the primary books nothing, so the scenario books nothing; a flat template books nothing either |
| grid_fee_mode none / rules / entity | the same per-kWh fee on both sides |
| scenario entity missing or unavailable | interval not booked; coverage drops; status entity-unavailable; no crash |
| currency differs, factor 1.0 | the form refuses with scenario-currency-mismatch; a stored config publishes status currency-mismatch and no rows |
| partial month (enabled mid-month, or the entity down part of the month) | coverage below 1 gives scenario-estimated; below 0.5 the saving is null |
| scenario changed mid-month | the open month restarts; a closed month gets scenario-other-basis |
| old reference basis / below meter floor | no scenario saving, as for the primary |

**Out of scope, carried:** the language axis covers only string presence, and solve-path axes (layout, emitter, era) are untouched because the scenario price never enters the solve. Carry: dismissed: no solve input changes.

## 6. Evidence by file (fixer.md steps 2–4)

- **Failing tests first.** Ledger and module unit rows go in tests/features.py, beside `_rl_savings` (tests/features.py:22300). The tests:
  - A synthetic month of 48 settled intervals at two spot prices, booked with a flat scenario. Its scenario saving equals a hand-priced figure, and the primary row is unchanged.
  - A partial month: 24 of 48 intervals give coverage 0.5 and a doubled estimate.
  - Fingerprint restart.
  - The receipt is identical with the option on and off.
  - Config-flow rows and the card are covered in tests/card.mjs: the column, the chip, the localStorage seed, and an absent column when the keys are absent.
  - Every new row fails at the base.
- **Finder's harness:** none, because this is an owner report. The synthetic fixture above is the harness. The fixer commits it under dev/audit/harnesses/.
- **Null control:** the five coord goldens, tests/golden/config_flow.json and the card pages, all byte-identical with the option off. The config_flow fixture is the exception: it gains the checkbox. It is not a solver float, so the fixer checks env_drift.py for whether it is claimed before touching it.
- **Mutation targets:**
  - the guard that books only after the primary booked;
  - the fingerprint comparison;
  - the coverage divisor and the 0.5 floor;
  - the scenario prefix skip in `month_summary` and `freeze_month_report`;
  - the option gate in `_build_data_dict`;
  - the currency factor multiplication.

## 7. Hot files, serial position, carries

- **Hot files:** ledger.py, coordinator.py, config_flow.py, entry_config.py, const.py, sensor.py, payload.py, strings.json and translations, the card, docs/dashboard-card.md (the savings page at :677), docs/configuration.md and docs/setup.md.
- **Serial position:** after none. Each push is serialised with any open group that touches coordinator.py or the card.
- **Ratchet:** the coordinator net change is about +3 lines and adds no attribute. The new options step method grows `class_excess_loc`. The fixer pays that by moving the row body of `savings_months` (about 70 lines) out of `MonthlyLedger` into the scenario module, where both rows share it. The fixer re-measures with tests/structure.py before handoff and asks the owner before pushing any raise.
- No grader registration is added, so there is no p1/p2 split. Carries owed and received: none.
