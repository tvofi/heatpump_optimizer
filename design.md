# R11-OUTSIDE-SOLAR-FORECAST-SENSOR: a user sensor as the source of the plan's PV production forecast

Designer seat, round 3 of 3 (answers verdict e3557e4319f929c7d6b8a33ae3111465c4850b5d, `revise
2649cad5ed654fa593d3fd773860a18a037f777a architecture-unsound`). Base 5c7dbfa97ddc23cdb91d9c6f0ade8e4ba96013e3
(`origin/main`). Predecessor: R11-AI-SETUP-ASSISTANT part 1, PR #4271, head b783d212ecd7264d53eb9953b9c37e455fa979c3
(open, in repair; its merge base a331d3f6988c0b5738ed975c3dce9c477e4c4af2). The config-flow shape below is read at
b783d212; every measurement is at a local merge of 5c7dbfa9 and b783d212, which merges with no conflict (not pushed).
`git diff 5c7dbfa9 b783d212 --stat` touches config_flow.py, tests and the budget file only, so coordinator.py, pv.py,
const.py and replay_doc.py read as on main. No finder harness: outside report (joonas141, #4244 comment 7668523404)
is the evidence; the fixer builds section 6's synthetic fixtures. Planned names are in prose (`brief_lint.mjs`
resolves backticked names against the tree, or at a cited SHA). No production code.

**Order (orchestrator decision 2026-12-13).** This group runs after R11-AI-SETUP-ASSISTANT (roster edge queued:
set-after R11-OUTSIDE-SOLAR-FORECAST-SENSOR -> R11-AI-SETUP-ASSISTANT). **The fixer starts from main once #4271
merges**, not from b783d212; step 9's revalidation re-reads #4271's merged diff, and a moved `_SAVES` or
`_registry_save` (both at b783d212) is `revalidation failed`.

## 0. Revise point (1), answered by its five parts

1. **`after` edge**: R11-AI-SETUP-ASSISTANT (above; section 7).
2. **The save check is one `_SAVES` row.** At b783d212 the solar_pv row is `"solar_pv": _registry_save,` and
   `_PageCheck` takes the flow first. The row becomes, in place, `partial(_registry_save, check=lambda flow,
   submit, stored: <the module's check>(flow.hass, submit, stored))`, the heat_curve row's form. The check
   function stays in the PV-forecast module, which owns the attribute contract it judges. It takes `hass`, not the
   flow, so the module imports nothing from config_flow.py. `async_step_solar_pv = _registry_step("solar_pv")`
   is unchanged.
3. **P1 is dropped.** `_registry_step` and the heat_curve page are #4271's. This group edits neither.
4. **config_flow.py on #4271's shape: +3, measured.** Field row +1; `_SAVES` row 0 (rewritten in place, 127
   columns, as long as the heat_curve row); imports +2 (the key in the `.const` list, the module in the
   `from . import (...)` block). Spike numstat: 4 insertions, 1 deletion.
5. **Payment: P2 and P3, both in coordinator.py, re-measured at 5c7dbfa9+b783d212.**
   - **P2. Move the step-0 meter overwrite, the baseline default and the summary out of `_pv_forecast`
     (coordinator.py:9525-9549) into one pure pv.py function** that takes the forecast production, the PV config,
     the meter value, the baseline series and the step length, and returns the surplus and the summary. These are
     the PV model's rules. The reviewer held this seam in round 2.
   - **P3. `_pv_production` becomes a local.** It is assigned at coordinator.py:3964 and read only inside
     `_pv_forecast` (`grep -rn "_pv_production\b"` over custom_components and tests prints nothing else outside
     the mutation ledger, doc_claims.py:5163's regex and guard_pins.py:6076's stub). The summary already carries
     the value as its measured production. This deletes one coordinator attribute and its init line.
   - P2+P3 alone: `Architecture score: dS +0.0196 IMPROVES` (coord_footprint 2488 -> 2479,
     coordinator_multiassigned_attrs 100 -> 99). `tests/structure.py`: `module_excess_loc` 14 below budget,
     `coordinator_attrs` 1 below.
   - P2+P3 plus every feature line in coordinator.py, config_flow.py and const.py (a stub PV-forecast module,
     under `MODULE_LOC_LIMIT`): `Architecture score: dS +0.0196 IMPROVES`; `module_excess_loc` 3 below budget,
     `class_excess_loc` 6 below, `coordinator_attrs` 1 below. Per file: coordinator.py 14+/22- (net -8),
     config_flow.py +3, const.py +2.
   - **No budget raise is planned.** If the fixer's measurement still rises, CLAUDE.md rule 2 binds: stop before
     pushing and state the raise case with P2, P3 and the const.py payments tried below, each with its dS,
     **decision: orchestrator (mandate)** under mandate 6893738184 (scope all).
   - const.py payments tried (round 2, unchanged): no unread or once-defined constant exists. Moving the
     `DEFAULT_PV_*` defaults into pv.py is refused as a move made only to fit. The key and its
     `INPUT_MAX_AGE_MINUTES` entry stay beside the table (const.py:327, :1825).

At the merge, `class_excess_loc` reads 3 over b783d212's re-recorded budget before any change of this group. That is
#4271's rebase and is refused on #4271 itself; this group's numbers are deltas against that tree. Carry: dismissed:
#4271 is in repair and its own ratchet run reads it.

## 1. Owning seam

**Owner: the PV model.** pv.py takes the pure merge (P2) and the per-step choice. A new PV-forecast module beside it
reads the forecast entities, maps them onto the plan grid, judges the save and returns a per-step series with a
coverage mask and a reason. It is also the one entry the coordinator calls. No coordinator method is added;
`_pv_forecast` (seam `core`, `tests/seam_map.json`) stays the only caller. Callers only: coordinator.py,
config_flow.py (field and `_SAVES` row), entry_config.py (the stored tuple), const.py (key, age), replay_doc.py
(section 5), `docs/configuration.md`. The irradiance path, the solar gain and the roof-snow damping code do not change.

## 2. Inputs measured (read 2026-12-13; unchanged from rounds 1-2)

| source | entity / attribute | rows | unit | coverage |
|---|---|---|---|---|
| Solcast HACS, BJReplay/ha-solcast-solar at a88665354c9916c03ce9073b840deeb7b0a91a61, README lines 614-636 | day sensors; `detailedForecast` (30 min), `detailedHourly` (60 min) | period start, median, 10th/90th percentile | kW period average | one day per entity |
| Open-Meteo Solar Forecast HACS, rany2/ha-open-meteo-solar-forecast at 7af5d681c3ffeb7d8f678fd4eadd7f5aebd2a1ac, sensor.py | energy sensors per day; attribute `watts` | `{ISO time: W}` | W instantaneous sample | one day per entity |
| Forecast.Solar, home-assistant/core at 36d4228c090872feaf768ec908542d14eef353c2, forecast_solar/sensor.py | power now, energy today/tomorrow | state only | W / Wh | no horizon shape |

So the slot takes **a list of entities** (one day each), merged by timestamp.

## 3. Shape

**Config.** One optional key on the `solar_pv` page: `_entity_of('sensor', multiple=True)`, as the fault-text row
does, at most 8 entries (the cap and its error live in the PV-forecast module). It is stored as a tuple by
`entry_config.py`'s `_entities`, like `room_temperature_entities`. The key's presence is the selection (alternative
B). With PV disabled the key is inert.

**Accepted attributes**, per entity; the first that parses wins:
1. The canonical series: rows with a `start`, an optional `end` and a `value`. The unit comes from a unit attribute
   or the entity's `unit_of_measurement`: W, kW, MW and mW through `POWER_UNIT_TO_KW`; Wh, kWh and MWh through
   `ENERGY_UNIT_TO_KWH`. No unit refuses the entity, never a guess. This is the documented template contract and
   what replay stores.
2. `detailedForecast`, then `detailedHourly` (kW period averages).
3. `watts` (W samples).

**Mapping onto steps** is by each row's own timestamp, never by position, onto `utc_step_starts(midnight, n_steps,
PLAN_STEP, step_offset)`.
- *Periods.* A period ends at its `end`, else at the next row's start, else at its start plus the median spacing.
  A lone row with no `end` is malformed. Energy is divided by the period length in hours. A step takes the
  overlap-weighted mean and is **covered** only when periods span all of it.
- *Samples* (g5). A step is covered only when its whole interval lies within [first sample, last sample]. Its
  value is the mean of the linear interpolation over the step. A step straddling the last sample is uncovered.
- Where two entities overlap on a step, the earlier entity in the list wins.

**A state-only sensor is refused** at save and at read: one number has no horizon shape (alternative C).

**Data flow** (g1: the grid is `_forecast_arrays`' own `midnight` and `step_offset`, passed down as
`_price_series` takes them; measured in the spike):

```
_forecast_arrays(now) -> midnight, step_offset, solar (damped irradiance)
  -> _pv_surplus_series(solar, n_steps, midnight, step_offset) -> _pv_forecast(solar, n_steps, midnight, step_offset)
       modelled = pv.forecast_production_kw(solar, config)                                   (unchanged)
       surplus, summary = PV-forecast module(owner, reader factory, config, (midnight, step_offset),
                                             modelled, meter, baseline, dt)                    [new]
         -> user, covered, reason = read(...)   (skipped when midnight is None or no entities)
         -> pv merge(modelled, user, covered, config, meter, baseline, dt)                   [P2, pure]
```

The reader is passed as a zero-argument factory, `lambda: entry_reader(...)`, the same line count as building it
eagerly. The module calls it only when it reads. So `tests/guard_pins.py:6076`'s stub host, which has no
`hass` and no `_config`, still runs `_pv_forecast` unchanged. The grid parameters are keyword-optional, so the call
at guard_pins.py:5757 is unchanged too. The production path always passes them.

**Merge rule (pv.py, pure).**
- Per step: the user value where covered, else the modelled value; then `min(., peak_kw)` when `peak_kw > 0`.
- The meter (`CONF_PV_PRODUCTION_ENTITY`) still overwrites step 0, under the same `peak_kw > 0` condition (g4).
  With `peak_kw` 0 the meter value is uncapped, never `min(meter, 0)`.
- With the key set and `peak_kw` 0, uncovered steps are 0. The guard becomes "disabled, or `peak_kw <= 0` and no
  entities", which is unchanged with the key unset.
- System efficiency is unused on covered steps (the docs say: AC production).
- **Snow damping is not applied to covered steps** (g3). It damps irradiance, which covered steps never read.

**Validation and fallback.** Each failure falls back per step to the modelled value, never raises, never invents
surplus, and sets a reason. The failures:
- the entity is missing or unavailable;
- the entity is older than the new `INPUT_MAX_AGE_MINUTES` entry (1440 min, read per entity through the
  `InputReader` age stage; bugclass `N-staleness`);
- no accepted attribute;
- a row that is non-finite, non-numeric or negative (the row is dropped; bugclass `P1`);
- no unit, or an unknown unit;
- rows only in the past;
- partial coverage.

The cycle's worst reason goes through `log_held` with the coordinator as owner under one key: it logs once and
clears on recovery. The `pv` summary (`Pv` in payload.py) gains a source (model, sensor, mixed), the count of sensor
steps and the reason code. Diagnostics carries it as it carries `pv` today. No repair issue: an outage is transient.

**Save check** (the `_SAVES` row, part 2 above):
- An entity that exists, has a state and has no accepted attribute or no unit is refused on the field (unreadable;
  state-only for shape 2).
- More than 8 entries is refused.
- A missing or unavailable entity passes (integrations start in any order).

**Texts**: the field label, the description, three errors and the docs paragraph go in
`custom_components/heatpump_optimizer/strings.json` and in en, fi, sv, de, da and nb under `translations/`.
`docs/configuration.md` states the attribute contract with a template example. It also says that the house's solar
gain still needs irradiance from the weather source or Open-Meteo.

## 4. Alternatives

- **A. One entity.** Lost: both integrations that carry attributes publish one day per entity (section 2).
- **B. A source select.** Lost: it duplicates the key's presence, adds an `objective.json` axis and a "sensor with
  no entity" state.
- **C. Scale the model to a daily total.** Lost: the model's shape would be presented as the user's.
- **D. Raw attributes in replay.** Lost: `clean_value`'s `KEY` pattern drops `detailedForecast` and every ISO key.
  Widening it weakens the privacy allowlist.
- **E. The check as a flow method in config_flow.py.** Lost: it adds lines past the module limit. It is also not
  the flow's concern; at b783d212 a `_SAVES` row binds any `(flow, submit, stored)` callable, so placing the check
  in its owner costs nothing.
- **F. Keep `_pv_production` as an attribute, or keep the eager reader.** Lost: the attribute has no reader
  outside the method (P3). An eager reader breaks guard_pins.py:6076's stub host, or else forces a test edit to
  a pin.

## 5. Replay and diagnostics (g2, stated once)

replay_doc.py imports the standard library only (its docstring). It holds **exactly two** parser pieces:
- the spelling table;
- one function that turns one entity's attributes into canonical rows (start, end, value) plus a unit and a kind
  (period or sample).

That function takes no grid, no clock and no fallback. Step mapping, coverage, age and fallback belong to the
PV-forecast module, which imports both pieces from replay_doc.py (one definition; bugclasses `I4`/`P2`).
`sanitise` adds the canonical attribute to any state row that carries an accepted spelling. `ATTRIBUTE_SHAPES` gains
a `_series` shape for it, `_unit` for its unit and `_snake` for its kind. `mapped_entities` already captures every
entity id the entry holds. Invariants, tested in `tests/replay.py`:
- the series from raw attributes equals, step by step, the series from sanitised ones;
- `tools/replay/export.py`'s by-path load of replay_doc.py still runs with no sibling import.

## 6. D12 matrix (`python3 tools/audit/enumerate.py d12-cells` at the base) and evidence

The `optional_entity` pattern (`CONF_[A-Z0-9_]+_ENTITY`) misses a list key. So the fixer registers the key in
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
| guard_pins.py:6079 stub host, no grid | `_pv_forecast` runs, factory never called | tests/guard_pins.py (unchanged) |
| config page: field, errors, unavailable passes, cap; the `_SAVES` row reaches `flow.hass` | | tests/config_flow_steps.py |
| registry: key, age entry, objective population | | tests/entities.py |
| replay round trip and by-path load (section 5) | equal series | tests/replay.py |

**Goldens.** A new scenario beside `coord_all_features` (`tests/golden.py`) sets the key with a `detailedForecast`
fixture, recorded under `claim-files.md`. Every existing fixture stays byte-identical, with no claim line.

**Moved anchors (P2, P3).** doc_claims.py:5163's regex anchors the step-0 cap in coordinator.py's source. It is
re-pointed at pv.py's merge, and its claim text stays the same. The coordinator `_pv_forecast` entries under
`tests/mutation_ledger/killed_by/` for the moved lines (GUARD_OFF/BOOLOP 4fdd8846, CLAMP_DROP f4adce60,
GUARD_OFF e0ce883c) are re-earned at pv.py by `mutation_table.py --drain`, never hand-copied.

**Mutation targets**:
- the coverage predicate (periods and samples);
- the energy-to-power division;
- the row guard;
- the age read;
- the `peak_kw > 0` cap condition, on the forecast and on the meter;
- the per-step choice;
- the step-0 overwrite order;
- the `_pv_forecast` guard;
- the absent-grid and no-entities branch (a mutant that calls the factory must fail guard_pins.py:6079);
- the `_SAVES` row (a mutant that drops `check=` must fail tests/config_flow_steps.py's solar_pv refusal).

Run the round note's vacuous probe before handoff.

## 7. Sibling sites, hot files, carries

Sites: `grep -n "forecast_production_kw\|_pv_forecast\|_pv_summary\|_pv_production\|surplus_kw(" custom_components/heatpump_optimizer/*.py`
prints coordinator.py and pv.py, all covered. `git show b783d212:custom_components/heatpump_optimizer/config_flow.py
| grep -n '"solar_pv"'` prints the page row and the one `_SAVES` row, both covered. `Pv` gains the three summary
keys, and sensor.py passes `pv` through.

Hot files: coordinator.py, config_flow.py (after #4271), const.py, pv.py, strings.json, six translations.

**Serial position: after R11-AI-SETUP-ASSISTANT; the fixer starts from main once #4271 merges.** The new tracked
module is classified in a measured closure (`tests/entities.py`), and its functions get `tests/seam_map.json`
rows. A p1/p2 split applies only if a pinned grader refuses the population entry (`check_scopes.py --population`,
base and head): p1 is the `objective.json` entry, p2 the feature.

Carries bound on the fixer, unchanged:
- **r2a** (verdict e3557e43, design.md:42-45): measure coordinator.py's net with `python3 tests/structure.py` before
  handoff. Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR
- **r2b** (verdict e3557e43, design.md:117): pin the 1440 min forecast age with a boundary test, like the other
  `INPUT_MAX_AGE_MINUTES` entries. Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR
- **g1-g6** (verdict ef6167a6d115ead61445fbd617b90bb55a73a359): stay bound, answered in sections 3, 5 and 6.
  Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR

Other carries:
- The reporter's sensor shape is asked through the orchestrator. If it fits none of section 3's spellings, the
  answer revises this note. Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR
- Open-Meteo's per-period energy attributes are not taken. Which hour a key labels was not measured, and `watts`
  covers that integration. Carry: dismissed: not measured; `watts` covers the integration.

## Figures

Measured tree: local merge 8ab536e4 (5c7dbfa9 + b783d212), with a stub PV-forecast module; not pushed.
- `tests/structure.py` at the merge alone: `module_excess_loc 21457 <= 21457`, `FAIL class_excess_loc 16668 > 16665 (+3)`.
- P2+P3: `score.py --diff HEAD` -> `Architecture score: dS +0.0196 IMPROVES`; `structure.py` -> `module_excess_loc`
  -14, `class_excess_loc` -11, `coordinator_attrs` -1 against the budgets.
- P2+P3+feature lines: `Architecture score: dS +0.0196 IMPROVES`; `module_excess_loc` -3, `class_excess_loc` -6,
  `coordinator_attrs` -1. numstat: coordinator.py 14/22, config_flow.py 4/1, const.py 2/0, pv.py 28/0.
