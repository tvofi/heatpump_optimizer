# R11-OUTSIDE-SOLAR-FORECAST-SENSOR: a user sensor as the source of the plan's PV production forecast

Designer seat, round 2 (answers the verdict ef6167a6d115ead61445fbd617b90bb55a73a359, `revise
0f5d2e4a017919b90229db3833dbb4777f2062d9 architecture-unsound`). Base 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
(`origin/main`, merge base); no predecessor, so no handoff head. `git diff d6c5338c2523953ccbf42142241181cb0082ce61
5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3` prints nothing for pv.py, coordinator.py, config_flow.py, const.py,
replay_doc.py, entry_config.py, inputs.py, payload.py, drift.py, log_latch.py, `dev/audit/config/objective.json`
or `tests/seam_map.json`, so every symbol the reviewer checked at d6c5338c holds here. No finder harness: outside
report (joonas141, #4244 comment 7668523404) is the evidence; the fixer builds section 6's synthetic fixtures.
Planned names are in prose (`brief_lint.mjs` resolves backticked names against the tree only). No production code.

## 0. Revise point (1): the module_excess_loc payment, and the owner's 2026-12-13 ruling

coordinator.py, config_flow.py and const.py all end past `MODULE_LOC_LIMIT`, so every line added to any of them
is new `module_excess_loc` (`tests/structure.py`'s `module_excess`), a summed metric at zero headroom. The ruling
relayed on this seat's inbox (tvofi 2026-12-13): code leaves config_flow.py or const.py only to the module owning
that concern, with `tools/audit/archscore/` no worse and judgement finding it sounder. Plan, per file:

- **config_flow.py, net 0 by line count.** The feature adds three lines: the field row, the planned key in the
  `.const` import list, and the PV-forecast module in the `from . import (...)` block. The save check is **not** in
  config_flow.py: it lives in the PV-forecast module (it judges the PV-forecast attribute contract that module
  owns, as `rooms.ROOMS_MAX` lives in rooms.py), with its entity cap beside it. It needs Home Assistant's state
  machine, which `_PageCheck` does not carry; `_heat_curve_errors` already takes `hass` first and is bound by a
  hand-written step method (`partial(_heat_curve_errors, self.hass)`, config_flow.py:3910) duplicating
  `_registry_step`'s body. **Payment P1**: `_registry_step` gains a keyword taking a check whose first parameter is
  `hass`, bound to `flow.hass` inside its `step`; `async_step_heat_curve` becomes `_registry_step("heat_curve",
  ...)` with that keyword (its page has a `_STORED` row, config_flow.py:1878, so the derived `clear` equals the
  `clear=True` it passes today), and `async_step_solar_pv = _registry_step("solar_pv")` (config_flow.py:4002) gains
  the same keyword naming the module's check, in place. `_registry_step`'s docstring ("no check bound to the flow")
  is rewritten in place. Sound by the ruling's test: one place binds a page's check, two pages share the shape,
  and no hand-written step re-states it. Measured on a spike of P1 alone at the base (not pushed):
  `score.py --diff HEAD` prints `Architecture score: dS +0.0000 NULL`, and `tests/structure.py`'s
  `module_excess_loc` line reads 3 below the budget (`## Figures`). P1 pays the three feature lines.
- **const.py, +2: the key and its `INPUT_MAX_AGE_MINUTES` entry.** Both stay in const.py: the age table is
  declared there (const.py:327, entries at :1824-1899), and a feature module defining the key would make const.py
  import it to register the age (an upward import), or register it by import side effect. The `hybrid_source.py`
  precedent of module-owned keys does not apply: none of its keys has an age entry. Payments tried in const.py:
  an unread or once-defined constant (a scan of every const.py name against `git grep` over custom_components,
  tests, tools and www finds none); moving the `DEFAULT_PV_*` defaults into pv.py, refused as a move made only to
  fit (config_flow.py and entry_config.py would import a model module for defaults, which no other page does).
  **The +2 is paid by coordinator.py's net shrink below** (the metric is one sum); no const.py line moves.
- **coordinator.py, net negative.** `_pv_forecast`'s step-0 meter overwrite, baseline default and summary assembly
  move into one pure pv.py function (section 3), so its body shrinks; `_pv_config` gains one field line and
  `_pv_surplus_series` passes the grid (g1). The merge and summary are the PV model's concern (the reviewer held
  this seam), so the move is sound on its own terms; net, the coordinator loses more lines than const.py gains.
- **No budget raise is planned.** If the fixer's measured `module_excess_loc` still rises (a line count above
  differs once written), the owed step is CLAUDE.md rule 2's: stop and ask the owner before pushing, naming
  `module_excess_loc`, P1 and the const.py payments above with their `dS`. **decision: owner** only in that case.

## 1. Owning seam

**Owner: the PV model**, `custom_components/heatpump_optimizer/pv.py`, plus one new module beside it (suggested:
the PV-forecast module) that reads the forecast entities, maps them onto the plan grid, judges the save, and
returns a per-step series with a coverage mask and a reason. No coordinator method is added; `_pv_forecast`
(seam `core`, `tests/seam_map.json`) stays the only coordinator caller. Callers only: coordinator.py,
config_flow.py (field and binding, section 0), entry_config.py (the stored tuple), const.py (key, age),
replay_doc.py (section 5), `docs/configuration.md`. The irradiance path (`_weather_series`, `_apply_open_meteo`,
open_meteo.py), the solar gain and the roof-snow damping code do not change.

## 2. Inputs measured (read 2026-12-13; unchanged from round 1)

| source | entity / attribute | rows | unit | coverage |
|---|---|---|---|---|
| Solcast HACS, BJReplay/ha-solcast-solar at a88665354c9916c03ce9073b840deeb7b0a91a61, README lines 614-636 | day sensors; `detailedForecast` (30 min), `detailedHourly` (60 min) | period start, median, 10th/90th percentile | kW period average | one day per entity |
| Open-Meteo Solar Forecast HACS, rany2/ha-open-meteo-solar-forecast at 7af5d681c3ffeb7d8f678fd4eadd7f5aebd2a1ac, sensor.py | energy sensors per day; attribute `watts` | `{ISO time: W}` | W instantaneous sample | one day per entity |
| Forecast.Solar, home-assistant/core at 36d4228c090872feaf768ec908542d14eef353c2, forecast_solar/sensor.py | power now, energy today/tomorrow | state only | W / Wh | no horizon shape |

So the slot takes **a list of entities** (one day each), merged by timestamp.

## 3. Shape

**Config.** One optional key on the `solar_pv` page: a multiple entity selector, domain `sensor`, at most 8
entries (cap and error in the PV-forecast module), stored as a tuple by `entry_config.py`'s `_entities` like
`room_temperature_entities`. The key's presence is the selection (alternative B). With PV disabled it is inert.

**Accepted attributes**, per entity, first that parses wins: (1) the canonical series: rows with a `start`, an
optional `end` and a `value`, with a unit attribute or the entity's `unit_of_measurement` (W, kW, MW, mW through
`POWER_UNIT_TO_KW`; Wh, kWh, MWh through `ENERGY_UNIT_TO_KWH`); no unit refuses the entity, never a guess. This is
the documented template contract and what replay stores. (2) `detailedForecast`, then `detailedHourly` (kW period
averages). (3) `watts` (W samples).

**Mapping onto steps**, by each row's own timestamp, never position, onto `utc_step_starts(midnight, n_steps,
PLAN_STEP, step_offset)`. *Periods*: a period ends at its `end`, else the next row's start, else start plus the
median spacing (a lone row with no `end` is malformed); energy is divided by the period length in hours; a step
takes the overlap-weighted mean and is **covered** only when periods span all of it. *Samples* (g5): a step is
covered only when its whole interval lies within [first sample, last sample]; its value is the mean of the
linear interpolation over the step; a step straddling the last sample is uncovered. Entities overlapping on a
step: the earlier entity in the list wins.

**A state-only sensor is refused** at save and at read: one number has no horizon shape, and scaling the model to
it would present the model as the user's forecast (alternative C).

**Data flow** (g1: the grid is `_forecast_arrays`' own `midnight` and `step_offset`, from its single `now`, passed
down the way `_price_series` and `_weather_series` already take them):

```
_forecast_arrays(now) -> midnight, step_offset, solar (damped irradiance)
  -> _pv_surplus_series(solar, n_steps, midnight, step_offset) -> _pv_forecast(solar, n_steps, midnight, step_offset)
       modelled = pv.forecast_production_kw(solar, config)                         (unchanged)
       user, covered, reason = PV-forecast module(hass, reader, entities, midnight, step_offset, n_steps)  [new]
       production, surplus, summary = pv merge(modelled, user, covered, config, meter, baseline, dt)    [new, pure]
```

`_pv_forecast`'s grid parameters are keyword-optional: absent, no sensor is read (the model path exactly), which
keeps `tests/guard_pins.py`'s two calls (lines 5757 and 6079) valid; the production path always passes them.

**Merge rule (pv.py, pure).** Per step: the user value where covered, else modelled; then `min(., peak_kw)` when
`peak_kw > 0`. The meter (`CONF_PV_PRODUCTION_ENTITY`) still overwrites step 0, under the same `peak_kw > 0`
condition (g4): with `peak_kw` 0 the meter value is uncapped, never `min(meter, 0)` (today's
`min(self._pv_production, config.peak_kw)` sits behind a guard that returns before it at `peak_kw` 0, so this is
reachable only with the key set). With the key set and `peak_kw` 0, uncovered steps are 0. The guard becomes
"disabled, or `peak_kw <= 0` and no entities": unchanged with the key unset. System efficiency is unused on
covered steps (the docs say: AC production). **Snow damping is not applied to covered steps** (g3): it damps
irradiance, which covered steps never read; uncovered steps keep it through `solar`.

**Validation and fallback.** Each failure falls back per step to the modelled value, never raises, never invents
surplus, and sets a reason: missing or unavailable; older than the new `INPUT_MAX_AGE_MINUTES` entry (1440 min,
read through the `InputReader` age stage per entity; bugclass `N-staleness`); no accepted attribute; a row
non-finite, non-numeric or negative (row dropped; bugclass `P1`); no unit or an unknown unit; rows only in the
past; partial coverage. The cycle's worst reason goes through `log_held` under one key (logs once, clears on
recovery). The `pv` summary (`Pv` in payload.py) gains a source (model, sensor, mixed), the count of sensor steps
and the reason code; diagnostics carries it as it carries `pv` today. No repair: an outage is transient.

**Save check** (the PV-forecast module's, bound by P1): an entity that exists, has a state and has no accepted
attribute or no unit is refused on the field (unreadable; state-only for shape 2); over 8 entries is refused; a
missing or unavailable entity passes (integrations start in any order).

**Texts**: field label, description, three errors and the docs paragraph in
`custom_components/heatpump_optimizer/strings.json` and en, fi, sv, de, da, nb under `translations/`.
`docs/configuration.md` states the attribute contract with a template example, and that the house's solar gain
still needs irradiance from the weather source or Open-Meteo.

## 4. Alternatives

- **A. One entity.** Lost: both attribute-carrying integrations publish one day per entity (section 2).
- **B. A source select.** Lost: duplicates the key's presence, adds an `objective.json` axis and a "sensor with
  no entity" state.
- **C. Scale the model to a daily total.** Lost: the model's shape presented as the user's.
- **D. Raw attributes in replay.** Lost: `clean_value`'s `KEY` pattern drops `detailedForecast` and every ISO key;
  widening it weakens the privacy allowlist.
- **E. Save check as a `_PageCheck` in config_flow.py, or a new flow method.** Lost: `_PageCheck` has no `hass`;
  a method adds lines to a module past its limit and repeats `_registry_step`'s body a second time (section 0).

## 5. Replay and diagnostics (g2, stated once)

replay_doc.py imports the standard library only (its docstring). It holds **exactly two** parser pieces: the
spelling table and one function turning one entity's attributes into canonical rows (start, end, value) plus a
unit and a kind (period or sample). That function takes no grid, no clock and no fallback: step mapping, coverage,
age and fallback are the PV-forecast module's, which imports both from replay_doc.py (one definition; bugclasses
`I4`/`P2`). `sanitise` adds the canonical attribute to any state row carrying an accepted spelling;
`ATTRIBUTE_SHAPES` gains a `_series` shape for it, `_unit` for its unit and `_snake` for its kind. `mapped_entities`
already captures every entity id the entry holds. Invariant, tested in `tests/replay.py`: the series from raw
attributes equals, step by step, the series from sanitised ones; and `tools/replay/export.py`'s by-path load of
replay_doc.py still runs with no sibling import.

## 6. D12 matrix (`python3 tools/audit/enumerate.py d12-cells` at the base) and evidence

The `optional_entity` pattern (`CONF_[A-Z0-9_]+_ENTITY`) misses a list key, so the fixer registers the key in
`dev/audit/config/objective.json` as a binary entry and confirms enumerate prints both levels. No home battery
(battery.py reads none) and no third-party forecast provider exist in the tree, so neither is a cell.

| cell | behaviour | test (failing first) |
|---|---|---|
| PV off, key unset / set | zero surplus; set: no state read, no log | tests/features_inputs.py |
| PV on, key unset | byte-identical (null control) | tests/golden.py, every fixture |
| each accepted shape: canonical in W, kW, MW, mW, Wh, kWh, MWh (g6); `detailedForecast`; `detailedHourly`; `watts` | covered steps = user value | tests/features_inputs.py |
| `watts` step straddling the last sample (g5) | that step modelled | tests/features_inputs.py |
| two entities; overlapping rows | merged by time; earlier entity wins | tests/features_inputs.py |
| each failure in section 3 | per-step model, reason code, one held log | tests/features_inputs.py |
| `CONF_PV_PRODUCTION_ENTITY` present / absent | step 0 = meter / user value | tests/features.py |
| meter present, key set, `peak_kw` 0 (g4) | step 0 = meter, uncapped | tests/features.py |
| `peak_kw` 0, key set | covered uncapped, uncovered 0 | tests/features_inputs.py |
| `CONF_SNOW_ROOF_FACTOR_ENABLED` on, partial coverage (g3) | covered = user value; uncovered damped | tests/features.py |
| `CONF_PV_EXPORT_PRICE_ENTITY` present / absent; export price 0 | surplus unchanged; pricing as today | tests/features.py |
| `solar_source` weather / open_meteo; `CONF_SOLAR_RADIATION_ENTITY` present / absent | covered independent of irradiance | tests/features.py |
| `CONF_DHW_TEMP_ENTITY`, `CONF_BUFFER_TANK_TEMP_ENTITY` present / absent | both planners read the new `pv_surplus` | tests/features.py |
| `CONF_HOUSE_POWER_ENTITY` present / absent | baseline measured / `default_baseline_kw` | tests/features.py |
| config page: field, errors, unavailable passes, cap; heat_curve page unchanged under P1 | | tests/config_flow_steps.py |
| registry: key, age entry, objective population | | tests/entities.py |
| replay round trip and by-path load (section 5) | equal series | tests/replay.py |

**Goldens.** A new scenario beside `coord_all_features` (`tests/golden.py`) sets the key with a
`detailedForecast` fixture, recorded under `claim-files.md`; every existing fixture byte-identical, no claim line.
**Mutation targets**: the coverage predicate (periods and samples), the energy-to-power division, the row guard,
the age read, the `peak_kw > 0` cap condition on forecast and meter, the per-step choice, the step-0 overwrite
order, the `_pv_forecast` guard, the absent-grid branch, and P1's binding (a mutant passing the unbound check must
fail tests/config_flow_steps.py's heat_curve tests). Run the round note's vacuous probe before handoff.
`homeassistant` is not installed in this seat, so P1 was measured, not run against tests/config_flow_steps.py.

## 7. Sibling sites, hot files, carries

Sites: `grep -n "forecast_production_kw\|_pv_forecast\|_pv_summary\|surplus_kw(" custom_components/heatpump_optimizer/*.py`
prints coordinator.py and pv.py, all covered; `grep -n "partial(_.*self.hass)\|_registry_step(" custom_components/heatpump_optimizer/config_flow.py`
prints the one hand-bound check (heat_curve), covered by P1. `Pv` gains the three summary keys; sensor.py passes
`pv` through. Hot files: coordinator.py, config_flow.py, const.py, strings.json, six translations. No `after`
edge. A p1/p2 split only if a pinned grader refuses the population entry (`check_scopes.py --population`, base
and head): p1 the `objective.json` entry, p2 the feature.
Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR. The reporter's sensor shape, asked through the orchestrator; if it fits
none of section 3's spellings, the answer revises this note.
Carry: dismissed: Open-Meteo per-period energy attributes; which hour a key labels was not measured, and `watts`
covers that integration.

## Figures

P1 spike at 5c7dbfa9 (config_flow.py only, 4 insertions, 7 deletions): `python3 tools/audit/archscore/score.py
--diff HEAD` -> `Architecture score: dS +0.0000 NULL`; `python3 tests/structure.py` -> `module_excess_loc` 3 below
its budget. Feature lines planned: config_flow.py +3 (paid by P1), const.py +2 and coordinator.py a net loss
larger than 2 (`_pv_forecast`'s body loses the overwrite, baseline default and summary; `_pv_config` gains one).
