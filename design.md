# R11-OUTSIDE-SOLAR-FORECAST-SENSOR: a user sensor as the source of the plan's PV production forecast

Designer seat, round 1. Base a331d3f6988c0b5738ed975c3dce9c477e4c4af2 (`origin/main` = merge base); no
predecessor (`after` empty), so no handoff head. Brief: the dispatch payload at
afa3a84bd1cd33217d040edebfcdce74ce332d9e and the triage at 4f5cd4232dc74e55a28289fb383869f70df5e996
(`handoff-body/outside-4244c-triage`), re-measured here. No finder harness: outside report (joonas141, #4244
comment 7668523404) is the evidence; the fixer builds the synthetic fixtures named in section 6. The reporter's
own sensor shape is unknown: the triage's ANSWER asks it through the orchestrator; this note does not wait on it.
No production code. A spelling not in this tree (a planned key, an external integration's key) is named in
prose, because `brief_lint.mjs` resolves snake-case names against the tree only; the fixer picks the planned
spellings.

## 1. Owning seam

- **Owner: the PV model**, `custom_components/heatpump_optimizer/pv.py`, plus one new module beside it (the
  fixer names it; suggested name: the PV-forecast module), which reads the forecast entities and returns a
  per-step series. It gets no coordinator method: `_pv_forecast` (seam `core` in `tests/seam_map.json`) keeps
  its signature and calls the new module. Its step-0 meter overwrite, baseline default and summary move into one
  pure pv.py function, so the coordinator's line count does not grow (CLAUDE.md rule 2).
- **Callers only**: `custom_components/heatpump_optimizer/coordinator.py` (`_pv_forecast`), `config_flow.py`
  (the field and the save check), `entry_config.py` (the stored key), `const.py` (the key and its age limit),
  `replay_doc.py` (the allowlist, section 5), `docs/configuration.md`. The irradiance path (`_weather_series`,
  `_apply_open_meteo`, `open_meteo.py`), the solar gain and the roof-snow damping do not change.
- One owner. The concern is not split. Only the stdlib spelling table sits in `replay_doc.py`, because that file
  may import no sibling (section 5). The new module imports it from there and defines it nowhere else.

## 2. Inputs measured (one row per integration, read 2026-12-13)

| source | entity / attribute | row shape | unit | coverage |
|---|---|---|---|---|
| Solcast HACS, BJReplay/ha-solcast-solar at a88665354c9916c03ce9073b840deeb7b0a91a61, README "detailedForecast" | the day sensors (Forecast Today, Tomorrow, Day 3..7); attributes `detailedForecast` (30 min), `detailedHourly` (60 min) | list of rows: a period-start time, the median estimate and the 10th/90th percentile estimates (README lines 614-636 give the spellings) | kW, the period's average power (README: "units in kW, not kWh") | **one day per entity** |
| Open-Meteo Solar Forecast HACS, rany2/ha-open-meteo-solar-forecast at 7af5d681c3ffeb7d8f678fd4eadd7f5aebd2a1ac, sensor.py `extra_state_attributes` | the energy-production sensors for today, tomorrow and day N; attribute `watts` | dict `{ISO time: value}` | W, a power sample at that instant | one day per entity |
| Forecast.Solar, home-assistant/core at 36d4228c090872feaf768ec908542d14eef353c2, forecast_solar/sensor.py | power now, energy today, energy tomorrow, ... | state only, no attributes | W / Wh | now, next hour, today, tomorrow |

Measured consequence: the published series split the horizon across entities, so the slot takes **a list of
entities**, and their rows are merged by timestamp. The Open-Meteo per-period energy attributes are left out because
which hour a key labels was not measured; `watts` is unambiguous.

## 3. Shape

**Config.** One new optional key on the `solar_pv` page, a list of sensor entities (a multiple entity selector,
domain `sensor`, at most 8 entries, refused over that as `_fault_text_errors` refuses), stored as a tuple by
`entry_config.py`'s `_entities` like `room_temperature_entities`. No source select: whether the key is set is the
selection, and a select would add an axis that duplicates it (alternative B). With PV disabled the key is inert.

**What a sensor's attributes may carry**, checked in this order per entity; the first one that parses wins:
1. **The canonical series attribute**: a list of rows with a `start`, an optional `end` and a `value`, plus an optional unit attribute (W, kW, Wh, kWh, MW,
   MWh through `POWER_UNIT_TO_KW` / `ENERGY_UNIT_TO_KWH`), falling back to the entity's `unit_of_measurement`.
   With neither unit, the entity is refused, never guessed. This is the documented contract for a template
   sensor or a self-built integration. It is also what the replay document stores (section 5).
2. `detailedForecast`, then `detailedHourly`: rows of a period start and the median estimate, kW, period averages.
3. `watts`: `{ISO: W}`, instantaneous samples.

**Units and periods.** Power is a period average; energy per period is divided by the period length in hours.
A period ends at its `end`, else at the next row's start, else (last row) at the start plus the median spacing.
A single row with no `end` is malformed. Each plan step (15 min, `utc_step_starts`) takes the overlap-weighted
mean of the periods covering it, or, for samples, the mean of the linear interpolation over the step. Rows map
by their own timestamps, never by position. A step counts as covered only when the rows cover all of it.

**A state-only sensor (shape 2) is refused**: one number cannot give a shape over the horizon, and scaling the
modelled shape to a daily total would present the built-in model as the user's forecast. The save check says so.

**Data flow, after** (only steps 2 and 3 are new; the rest is unchanged):

```
_forecast_arrays -> solar (damped irradiance) -> _pv_surplus_series -> _pv_forecast
  _pv_forecast: modelled = pv.forecast_production_kw(solar)          (unchanged)
                user, covered, reason = new module(hass, reader, entities, step grid)  [2]
                production = pv merge(modelled, user, covered, peak_kw, meter)        [3]
                surplus = pv.surplus_kw(production, baseline) -> ForecastArrays.pv_surplus
```

**Merge rule (pv.py, pure).** Per step: the user value where covered, else the modelled value; then the cap
`min(., peak_kw)` when `peak_kw > 0`. The live meter (`CONF_PV_PRODUCTION_ENTITY`) still overwrites step 0,
because a measurement of the step being acted on beats any forecast. With the key set and `peak_kw` 0, the
covered steps are uncapped and the uncovered steps are 0 (the model has no array), so no surplus is made up.
The `_pv_forecast` guard becomes "disabled, or `peak_kw <= 0` and no entities", which is unchanged when the key
is unset. The system efficiency is unused on covered steps: the docs state the value must be AC production.
**Snow damping is not applied to user values**: it is a guess on irradiance, and the user's integration owns
its own model (Solcast applies its own dampening, README "dampening"). Uncovered steps keep it through `solar`.

**Validation and fallback.** Every failure falls back per step to the modelled value, never raises, and
publishes a reason: entity missing or unavailable; older than the age limit (a new entry in
`INPUT_MAX_AGE_MINUTES`, 1440 min, read through the `InputReader` age stage per entity; chosen to outlast an
overnight gap between polls, which was not measured here: bugclass `N-staleness`. Rows only in the past catch an
integration that died, whatever the age says); no accepted attribute; a row non-finite, non-numeric or negative (that
row is dropped: bugclass `P1`); no unit; rows only in the past; partial coverage (the remaining steps are
modelled). The cycle's worst reason goes through `log_held` under one new key: it logs once and clears
on recovery. The pv summary (`_pv_summary`, published as the `pv` attribute) gains a source field
(`model`, `sensor` or `mixed`), the count of sensor steps, and a fallback reason code; diagnostics
carries the summary as it carries `pv` today. No repair: a transient outage is not a repair.

**Save check** (a `_registry_step("solar_pv", ...)` validator): an entity that exists, has a state and has no
accepted attribute, or no unit, is refused on the field (an unreadable error, or a state-only error
for shape 2). A missing or unavailable entity passes, because Home Assistant starts integrations in any order.

**Texts.** The field label, description, the two errors and the docs paragraph go in
`custom_components/heatpump_optimizer/strings.json` and en, fi, sv, de, da, nb under `translations/`.
`docs/configuration.md`'s solar section states the attribute contract with a template example, and states the
triage's carried D12 fact: a user forecast replaces production only; the house's solar gain still needs
irradiance from the weather source or Open-Meteo.

## 4. Alternatives

- **A. One entity.** Lost: both measured attribute-carrying integrations publish one day per entity
  (section 2), so every evening the horizon past midnight would fall back to the model.
- **B. A source select (model / sensor).** Lost: it says what the key's presence already says, adds an axis to
  `dev/audit/config/objective.json`, and leaves a "sensor with no entity" state to validate.
- **C. Scale the model to a daily total.** Lost (section 3): it would present the model's shape as the user's.
- **D. Store the raw attributes in replay.** Lost: `replay_doc.py` `clean_value` drops any key failing its
  `KEY` pattern, which `detailedForecast` and every ISO dict key fail. Widening that pattern weakens the privacy
  allowlist.

## 5. Replay and diagnostics

`replay_doc.py` imports the standard library only (its docstring), so the stdlib part of the parser lives
there: the spelling table and a function turning an attribute set into canonical series rows plus a
unit. The new module imports both from it, so there is one definition (bugclasses `I4`/`P2`). `sanitise` adds
the canonical attribute to any state row whose attributes carry an accepted spelling. The canonical series attribute gets a
`_series` shape, its unit attribute a `_unit` shape and a kind attribute
(`period` or `sample`) a `_snake` shape in `ATTRIBUTE_SHAPES`. The forecast entities are captured already, because
`mapped_entities` collects every entity id the entry holds. Invariant, tested: the series parsed from the raw
attributes equals, step by step, the series parsed from the sanitised ones.

## 6. D12 matrix (`python3 tools/audit/enumerate.py d12-cells` at the base) and evidence

The `optional_entity` population matches `CONF_[A-Z0-9_]+_ENTITY`, which a list key does not match. So the
fixer registers the new key in `dev/audit/config/objective.json` as a binary `name` entry and confirms
enumerate prints both of its levels. The tree has no home battery (`battery.py` reads none) and no third-party
forecast provider, so neither is a cell.

| cell | behaviour | test (failing first) |
|---|---|---|
| PV off, key unset / set | zero surplus; with the key set, no state read and no log | tests/features_inputs.py |
| PV on, key unset | byte-identical to main (null control) | tests/golden.py, all fixtures |
| PV on, each accepted shape (canonical W/kW/Wh/kWh, `detailedForecast`, `detailedHourly`, `watts`) | covered steps = user value | tests/features_inputs.py |
| two entities (today + tomorrow); overlapping rows | merged by time; on overlap the earlier entity in the list wins | tests/features_inputs.py |
| each failure in section 3 | per-step model, reason code, one held log | tests/features_inputs.py |
| `power_unit` / `energy_unit` levels | converted; an unknown unit falls back | tests/features_inputs.py |
| `CONF_PV_PRODUCTION_ENTITY` present / absent | step 0 = meter / user value | tests/features.py |
| `CONF_PV_EXPORT_PRICE_ENTITY` present / absent; export price 0 | surplus unchanged; pricing as today | tests/features.py |
| `solar_source` weather / open_meteo, `CONF_SOLAR_RADIATION_ENTITY` present / absent | covered steps independent of irradiance; uncovered steps follow it | tests/features.py |
| DHW (`CONF_DHW_TEMP_ENTITY`) and buffer (`CONF_BUFFER_TANK_TEMP_ENTITY`) present / absent | both planners read the new `pv_surplus` | tests/features.py |
| `CONF_HOUSE_POWER_ENTITY` present / absent | baseline measured / `default_baseline_kw` | tests/features.py |
| `peak_kw` 0 with the key set | uncapped where covered, 0 elsewhere | tests/features_inputs.py |
| config page: field, the two errors, unavailable passes, the 8-entity cap | | tests/config_flow_steps.py |
| registry: new key, the age entry, objective population | | tests/entities.py |
| replay round trip (section 5) | equal series | tests/replay.py |

**Goldens.** A new scenario beside `coord_all_features` (`tests/golden.py`) sets the key with a
`detailedForecast` fixture. Every existing fixture stays byte-identical and has no claim line. The new fixture
is recorded under `claim-files.md`. **Mutation proof** targets: the coverage predicate, the energy-to-power
division, the row guard (negative and non-finite), the age read, the `peak_kw > 0` cap condition, the
per-step choice in the merge, the step-0 meter overwrite order, and the `_pv_forecast` guard. Run the round
note's vacuous probe before handoff.

## 7. Sibling sites, hot files, carries

Sites: `grep -n "forecast_production_kw\|_pv_forecast\|_pv_summary\|surplus_kw(" custom_components/heatpump_optimizer/*.py`
prints coordinator.py (`_pv_forecast`, `_pv_surplus_series`, the `"pv"` payload) and pv.py. All are covered.
`payload.py`'s `Pv` TypedDict gains the three summary keys. `sensor.py` passes `pv` through unchanged.
Hot files: `coordinator.py`, `config_flow.py`, `strings.json` and the six translations. No `after` edge: the
holders listed in the triage's premise 7 edit other rows and functions, so they order by hot-file merge. A
p1/p2 split applies only if a pinned grader refuses the population entry this head registers
(`check_scopes.py --population` run against base and head): then p1 is the `objective.json` entry and p2 the
feature.
Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR. The reporter's sensor shape, through the orchestrator; if it fits none
of section 3's spellings, the answer goes into this brief and the note is revised.
Carry: dismissed: Open-Meteo per-period energy support. Which hour a key labels was not measured, and `watts` covers
that integration.
