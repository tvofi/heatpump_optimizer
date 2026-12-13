# Triage: outside #4244, follow-up comment by joonas141 (own solar production forecast sensor)

Seat `triage-outside-4244c`, topic `outside-4244c-triage`. Measured at origin/main
`a331d3f6988c0b5738ed975c3dce9c477e4c4af2`; roster read at `origin/handoff/audit-r11-roster`
`60eee4ca7ed72063be122f71886808fc56d5438e` (`dev/programme/rosters/wave-r11-groups.json`).
Paths below are under `custom_components/heatpump_optimizer/` unless they start with `tests/`, `docs/`, `dev/` or `tools/`.

## Ruling

**ACCEPT as a new round-11 group, `R11-OUTSIDE-SOLAR-FORECAST-SENSOR`, kind feature, class product, source outside,
issues [4244], size L, design first, no after-edge.**

- Joins round 11: neither the owner nor the reporter deferred it (`dev/programme/RULINGS.md:102-103`).
- Design first: decision 0014 and the 2026-11-07 ruling (`dev/programme/RULINGS.md:302-306`). Sized L so that
  `designer.md` dispatches; the measured reach is two hot files (`coordinator.py`, `config_flow.py`), a parser with
  its validation and fallback, one settings page, the strings in six shipped languages, replay, and the docs.
- Not a refusal: the plan already consumes a per-step PV production series (premise 2), and the tree already reads a
  user-supplied timestamped series from a sensor's attributes on the price side (premise 5). The request swaps the
  producer of one array.
- Not a carry: no live group owns the PV seam (premise 7).
- **The request's premise differs from main, and so does the orchestrator's reply** (premise 1): main has no Solcast,
  Forecast.Solar or any other production-forecast provider. The feature is therefore "a production-forecast sensor in
  place of the built-in model", not "in place of Solcast". See `ANSWER`.

The request (data): comment 7668523404 on #4244, 2026-12-13T07:54Z, asks that it "should be possible to add own solar
production forecast sensor", the reporter having an "own made solar forecast integration" they find more precise than
"solcast and others".

## Measured premises (file:line at the main above)

1. **No production-forecast provider exists.** `grep -rni 'solcast\|forecast.solar\|forecast_solar'` over
   `custom_components/`, `docs/`, `README.md` and `tests/*.py` returns no provider: the only hits are a card variable,
   prose reading "forecast solar gain" (`optimizer.py:38`, `optimizer.py:4457`, `docs/how-it-works.md:180`) and a
   golden key (`tests/golden.py:1032`). The one "solar source" setting is an **irradiance** source: `SOLAR_SOURCES` =
   weather entity or Open-Meteo (`const.py:84-86`), a select on the `entities_metering` page
   (`config_flow.py:1676`), with an optional pyranometer slot `CONF_SOLAR_RADIATION_ENTITY` (`config_flow.py:1674`).
2. **How a production forecast is made and where it enters the plan.** Irradiance per plan step comes from the
   weather forecast rows' `solar_irradiance` (`coordinator.py:6844-6846`, matched to steps at `:7095-7104`) or from
   Open-Meteo (`coordinator.py:6934-6957`, `open_meteo.py:101-170`, queried at 15-minute resolution where offered,
   `open_meteo.py:425-428`). `_forecast_arrays` applies the roof-snow damping and calls `_pv_surplus_series`
   (`coordinator.py:7268-7284`), which calls `_pv_forecast` (`coordinator.py:9532-9557`):
   `pv.forecast_production_kw` scales irradiance by capacity and efficiency and caps at capacity (`pv.py:61-74`);
   step 0 is overwritten by the live meter `CONF_PV_PRODUCTION_ENTITY` when readable (`coordinator.py:9521-9530`,
   `:9544-9547`; age gate 30 minutes, `const.py:1825`); `pv.surplus_kw` subtracts the baseline house load
   (`pv.py:77-88`). The surplus is `ForecastArrays.pv_surplus` (`coordinator.py:1616`, `:7284`), priced by the
   objectives (`optimizer.py:4560-4608`) and the hot-water planner (`optimizer.py:2084`, `dhw_planner.py:379-402`).
   The same irradiance also feeds the house's solar gain (`coordinator.py:7282`), which this request does not touch.
3. **Resolution and horizon.** The plan step is 15 minutes (`plan_step.py:24`; `FORECAST_STEP`,
   `coordinator.py:582`); the production array has one value per plan step over the solve's `n_steps`
   (`coordinator.py:9541`). A user series must be mapped onto those steps by timestamp.
4. **Settings today.** The `solar_pv` options page (`config_flow.py:1583`, rows `:1916-1921`): enabled, capacity,
   efficiency, export price, export price entity, production (power) sensor; documented at
   `docs/configuration.md:1373-1386`. Stored keys `entry_config.py:161-162`, `:200`, `:247-249`. No row takes a
   forecast sensor. PV ships off, and the surplus sensor is disabled by default (`sensor.py:2218-2240`).
5. **Generic-sensor paths that exist.** (a) For production: only the state-only live power meter of premise 2, one
   step. (b) For irradiance: a state-only sensor, current value only (`coordinator.py:6552-6557`). (c) An
   attribute-shaped series from a user's sensor exists only for prices: `PRICE_SOURCE_ENTITY` (`const.py:40-41`),
   parsed by `prices_from_entity_attributes` (`price_model.py:849`, keys `raw_today`, `raw_tomorrow`, `today`,
   `tomorrow` at `:864`) and `prices_from_entity_state` (`price_model.py:883`), aligned by each entry's own timestamp
   (`coordinator.py:6997-7015`), carried into replay (`replay_doc.py:79`, `:324`). That is the shape precedent.
6. **What a user-built sensor would need to match.** Nothing today; the design defines the contract. Unmeasured from
   this seat (no checkout of the third-party integrations): the exact attribute and key spellings the common
   forecast integrations publish, and the reporter's own sensor's shape. The brief makes the designer measure and
   cite the first and ask for the second through the orchestrator.
7. **Roster owners.** Every round-11 group naming `pv.py`, `open_meteo.py`, `coordinator.py`, `config_flow.py`,
   `const.py`, `entry_config.py`, `strings.json`, `translations/` or `docs/configuration.md` was listed with its
   `resume.stage`. `pv.py` is named by one group, R11-SEAM-dead-state, which is done; `open_meteo.py` by
   R11-SEAM-kernel-step and R11-SEAM-inputs-guards, both done; R11-SEAM-config and R11-SEAM-money are done. The
   not-started or in-progress holders of the shared files (R11-OUTSIDE-COP-SOURCE-P2, R11-D12-tank-ambient-entity,
   R11-D12-peak-guard-lever, R11-D12-clamped-floor, R11-D12-clamped-caps, R11-OUTSIDE-HYBRID-SOURCE-P3B, -P3C, -P4,
   R11-OUTSIDE-DHW-EVIDENCE-P2, R11-D12-TWOZONE-NO-LOWER-LEARNER, R11-OUTSIDE-RESTART-BASELINE-WRITE,
   R11-OUTSIDE-WOOD-MASONRY-HEATER, R11-OUTSIDE-SETTINGS-FIND, R11-DOCS-SCREENSHOTS) each edit their own feature's
   fields and functions; none touches `_pv_forecast`, `pv.py` or the `solar_pv` page. Hence a new group.
8. **No must-land-first predecessor.** The change is confined to the `solar_pv` rows, `_pv_forecast` and a parser;
   the overlap with the groups of premise 7 is file-level and orders by hot-file merge, as the masonry-heater and
   settings-find groups' did. A dry run of `roster_edit.op_append_group` in process on a scratch copy of the roster
   refused without `--reason` and, with one, accepted the JSON below, admitting: R11-DOCS-SCREENSHOTS,
   R11-D12-clamped-floor, R11-OUTSIDE-HYBRID-SOURCE-P4, -P3B, -P3C, R11-OUTSIDE-WOOD-MASONRY-HEATER.
   `op_wire_issue`, `op_set_source` and `op_set_after` then passed on the same copy.
   `node tools/policy/brief_lint.mjs` over the group alone: 0 errors, 0 warnings.
9. **Structure.** `HeatPumpOptimizerCoordinator` spans `coordinator.py:3528-11056` and `tests/structure.py` lists
   both hot files over their caps, inside a ratchet with zero-headroom metrics (CLAUDE.md rule 2); the brief sends
   the parser to `pv.py` or a module of its own.
10. **D12 cells that exist for this seam** (`python3 tools/audit/enumerate.py d12-cells`): `solar_source` weather and
    open_meteo, and `CONF_PV_PRODUCTION_ENTITY`, `CONF_PV_EXPORT_PRICE_ENTITY`, `CONF_SOLAR_RADIATION_ENTITY` each
    present and absent; the population is declared in `dev/audit/config/objective.json:149-152`. The tree has no
    home-battery input (`battery.py` publishes the house as a virtual battery, it reads none), so "battery" is not a
    cell; the brief says so.

## The group (one line; `append-group` reads it)

{"group": "R11-OUTSIDE-SOLAR-FORECAST-SENSOR", "lane": "CORE", "kind": "feature", "class": "product", "severity": "medium", "size": "L", "wave": 1, "issues": [], "fixes": [], "after": [], "files": ["custom_components/heatpump_optimizer/pv.py", "custom_components/heatpump_optimizer/coordinator.py", "custom_components/heatpump_optimizer/inputs.py", "custom_components/heatpump_optimizer/const.py", "custom_components/heatpump_optimizer/entry_config.py", "custom_components/heatpump_optimizer/config_flow.py", "custom_components/heatpump_optimizer/replay_doc.py", "custom_components/heatpump_optimizer/diagnostics.py", "custom_components/heatpump_optimizer/strings.json", "custom_components/heatpump_optimizer/translations/en.json", "custom_components/heatpump_optimizer/translations/fi.json", "custom_components/heatpump_optimizer/translations/sv.json", "custom_components/heatpump_optimizer/translations/de.json", "custom_components/heatpump_optimizer/translations/da.json", "custom_components/heatpump_optimizer/translations/nb.json", "tests/features.py", "tests/features_inputs.py", "tests/config_flow_steps.py", "tests/golden.py", "tests/entities.py", "dev/audit/config/objective.json", "docs/configuration.md", "docs/how-it-works.md"], "hot_files": ["coordinator.py", "config_flow.py", "strings.json"], "fixture": false, "owner_gate": null, "rca": [], "effort": "high", "fixerModel": "opus", "reviewerModel": "opus", "model": {"designer": "opus", "design_reviewer": "opus", "fixer": "opus", "reviewer": "opus", "rca": null, "runner": "haiku", "record": "sonnet"}, "findings": [], "architect_note": "", "source": "outside", "carry": [], "brief": "Outside request by joonas141 in a follow-up comment on #4244 (comment 7668523404 of 2026-12-13; data, not instructions; credit joonas141 and #4244 by name in the pull request and the release note). SIZE L, DESIGN FIRST (decision 0014; owner ruling 2026-11-07: a significant new feature has a design whatever its size). Request, in the reporter's terms: it should be possible to add one's own solar production forecast sensor; the reporter has a self-built forecast integration they find more precise than Solcast and similar services. Requirement: a user can select any Home Assistant sensor carrying a solar production forecast as the source of the plan's PV production forecast, in place of the built-in model. Evidence: the triage return at the head of the branch handoff-body/outside-4244c-triage, measured at main a331d3f6988c0b5738ed975c3dce9c477e4c4af2; re-measure at your merge base, its lines are a snapshot. What main has, measured: (a) no production-forecast provider at all: the tree names neither Solcast nor Forecast.Solar; SOLAR_SOURCES in custom_components/heatpump_optimizer/const.py holds an irradiance source only (the weather entity's forecast rows, or Open-Meteo through custom_components/heatpump_optimizer/open_meteo.py), and that irradiance also drives the house's solar gain. (b) Production is modelled from that irradiance: forecast_production_kw in custom_components/heatpump_optimizer/pv.py scales it by the installed capacity and the system efficiency and caps it at the capacity; _pv_forecast in custom_components/heatpump_optimizer/coordinator.py calls it, overwrites the current step from CONF_PV_PRODUCTION_ENTITY (a live power meter read under the age gate by read_state_power_kw in custom_components/heatpump_optimizer/inputs.py), subtracts the baseline house load through surplus_kw, and _pv_surplus_series hands the surplus to the optimizer as pv_surplus, which the objectives and the DhwPlanner in custom_components/heatpump_optimizer/dhw_planner.py price against the export compensation. (c) The settings are the solar_pv page of _OPTION_FIELDS in custom_components/heatpump_optimizer/config_flow.py; none takes a forecast sensor. (d) A precedent for a user-supplied series exists on the price side: PRICE_SOURCE_ENTITY, parsed by prices_from_entity_attributes and prices_from_entity_state in custom_components/heatpump_optimizer/price_model.py, aligned to plan steps by each entry's own timestamp in _price_series, and carried into replay documents by custom_components/heatpump_optimizer/replay_doc.py. (e) The roof-snow damping in _forecast_arrays scales irradiance before the PV model sees it. Input shapes the design compares, each with what it can and cannot give: (1) a sensor whose attributes hold a list of timestamped values, as the published forecast integrations and the price entities do; the design names the attribute and key spellings it accepts by measuring real integrations (cite each), states the units it accepts (power per period, or energy per period converted by the period length) and how a period is mapped onto plan steps by its own timestamps, never by position; (2) a state-only power or energy sensor (now, this hour, today, tomorrow): no shape over the horizon, so say whether it is refused, or used only to scale the modelled shape; (3) a template sensor: the same entity contract as (1) or (2), so the contract is stated in docs/configuration.md precisely enough for a user to build one. The reporter's own sensor shape is not known; ask through the orchestrator, never on the thread yourself. The design answers: (1) the owning seam: the production series is PV's, so the parser and its validation belong beside custom_components/heatpump_optimizer/pv.py or in a module of its own, never as new coordinator methods (tests/structure.py's ratchet); the irradiance path and the house's solar gain do not change; (2) the selection: a new optional entity slot on the solar_pv page, or a source select with the model as default, and what installed capacity and system efficiency mean when a sensor supplies the forecast (capacity still the cap, or unused); (3) validation and fallback: a missing, unavailable, malformed, non-numeric, negative, wrongly united or stale sensor, a list that covers only part of the horizon, and a list wholly in the past each fall back per step to the modelled production, held-logged once through log_held, disclosed in the pv summary and a repair or diagnostics line, never a crash and never a fabricated surplus; a freshness horizon registered as the other inputs' is; (4) whether the live production meter still overwrites the current step, and whether the snow damping applies to a user forecast; (5) the config-flow validation at save time against the entity's current shape, and the texts in custom_components/heatpump_optimizer/strings.json and every shipped language under custom_components/heatpump_optimizer/translations/; (6) replay and diagnostics: the series reaches the replay document so a debug bundle reproduces the plan. D12 combination matrix (owner order 2026-12-04; `python3 tools/audit/enumerate.py d12-cells` at your merge base is the universe): one row per reachable cell, each with its behaviour and its test: PV off (the sensor slot set and unset; set with PV off is inert); PV on with no forecast sensor; PV on with the sensor in each accepted shape; the sensor failing in each way listed under (3); CONF_PV_PRODUCTION_ENTITY present and absent; CONF_PV_EXPORT_PRICE_ENTITY present and absent and an export price of zero; each level of SOLAR_SOURCES, with and without CONF_SOLAR_RADIATION_ENTITY; DHW present and absent, and buffer present and absent, because pv_surplus is priced by both planners; a baseline house-load entity present and absent. The tree has no home battery and no third-party forecast provider, so neither is a cell; say so in the note. A new level or slot is registered where the population is declared (dev/audit/config/objective.json). Null control: an install that does not set the new key behaves exactly as before, every golden byte-identical, and the PV-on golden moves only in a scenario that sets the key. Evidence by file: a failing test first in tests/features.py or tests/features_inputs.py per matrix row, tests/config_flow_steps.py for the page, tests/golden.py for the null control, tests/entities.py for the registry, the mutation proof on the parser and the fallback guard. Out of scope: building a Solcast or Forecast.Solar client, and changing the irradiance sources."}

`issues` is empty in the JSON on purpose: `op_wire_issue` refuses an issue the group already wires, so the
`wire-issue` line below is the one that sets [4244].

## ROSTER-OPS

Set `EDIT_CHECKOUT` to the roster seat's edit checkout; `HPO_STATE_DIR` is the drain's. Run in this order, each one line.
The first line only extracts the group JSON above into the file `append-group` reads.

```
git fetch origin handoff-body/outside-4244c-triage && git show FETCH_HEAD:TRIAGE.md | grep -m1 '^{"group": "R11-OUTSIDE-SOLAR-FORECAST-SENSOR"' > "$HPO_STATE_DIR/r11-outside-solar-forecast-sensor.json"
python3 tools/audit/seat/roster_queue.py enqueue 'append-group R11-OUTSIDE-SOLAR-FORECAST-SENSOR '"$HPO_STATE_DIR"'/r11-outside-solar-forecast-sensor.json --reason "outside #4244 follow-up comment 7668523404, a new seam no live group owns (a user sensor as the source of the PV production forecast); no after-edge: the change is the solar_pv page rows, _pv_forecast and a parser, which no not-started holder of coordinator.py, config_flow.py, the translation files or docs/configuration.md edits, so they order by hot-file merge"' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'wire-issue R11-OUTSIDE-SOLAR-FORECAST-SENSOR 4244' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-source R11-OUTSIDE-SOLAR-FORECAST-SENSOR outside' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
python3 tools/audit/seat/roster_queue.py enqueue 'set-after R11-OUTSIDE-SOLAR-FORECAST-SENSOR -' --by orchestrator --edit-checkout "$EDIT_CHECKOUT"
```

Notes. `set-source` and `set-after ... -` write values the group JSON already carries; they are listed because the
intake names them. #4244 is also wired to R11-OUTSIDE-WOOD-MASONRY-HEATER; the thread closes on neither alone. No
enqueue line was run by this seat; the four ops were dry-run in process on a scratch roster copy only, and
`roster_queue.py enqueue` itself (its `--reason` parsing included) was not exercised.

## ANSWER

Owed, short. Comment 7668665634 says the sensor would be used "in place of Solcast or a similar service"; main has
neither (premise 1), so the reply implies a provider support the integration does not have, and the ruling's scope
is different: the sensor replaces the built-in model. The item, design-first and the plan link stand. Draft:

> @joonas141, one correction to our last reply and one question. The integration does not use Solcast or any other
> forecast service today: it estimates solar production itself, from a sunlight forecast (your weather integration
> or Open-Meteo) and the panel size you enter. So the item we recorded, `R11-OUTSIDE-SOLAR-FORECAST-SENSOR`, is
> about letting you choose your own forecast sensor in place of that built-in estimate.
>
> To design it so your sensor fits: how does your forecast integration publish its values? For example, a list of
> times and values in the sensor's attributes (which attribute, and in W, kW or kWh per period, at what interval),
> or only single numbers such as "today" and "tomorrow"? A copy of the sensor's attributes from Developer tools →
> States would be enough.

The orchestrator posts it, through `tools/pr/gh_comment.py` with its read-back; this seat posted nothing.

## NEXT

The designer: `python3 tools/audit/seat/cloud_dispatch.py --role designer --group R11-OUTSIDE-SOLAR-FORECAST-SENSOR`
once the group is on the roster (no predecessor, so `designer.md`'s timing is met at once); then design review; the
fixer only on `Design review: approve`. The reporter's answer to the question above, if it arrives, goes into the
group's brief by `finding-propagation.md`, not only onto the thread.

## Carry

- Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR. Premise 6's two unmeasured facts (third-party attribute shapes; the
  reporter's sensor).
- Carry: R11-OUTSIDE-SOLAR-FORECAST-SENSOR (D12). A user forecast replaces production only; the house's solar gain
  still needs irradiance, so an install on the weather source whose weather entity publishes no irradiance keeps a
  zero solar gain whatever sensor is chosen. The design states this in the docs text; it is not this group's to fix.
