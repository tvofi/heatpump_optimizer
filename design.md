# R12-NZONE-CYCLE-SURFACE: the cycle and the entities read the zone groups

**Read at:** nzone-solver `8c4cc0581d0b` merged with nzone-learner part 2 `b8a33ef92862`, which stands on batch C `18316ac139aa`. Roster `fc89ffd3427a`, plan `85eb16f2da36` (ADR-R12-035), umbrella `b41ce49608a7`, M2's design `4c03bf2c1a4d`. Paths without a directory are under `custom_components/heatpump_optimizer/`. **Prototype:** `spike.patch` beside this note, on that merge with the solver's side taken in every conflict. It holds parts 1 and 2 and the `zones` rows of part 3. It never merges, and it has three faults this note corrects: the factory reset reads `two_floors`, the cut's hold skips the first heated group instead of the first, and `_sim_coldest` takes every group.

**Problem.** Physics, solver and learner run any number of groups. The cycle around them still knows one room and two floors: the comfort rails hold every zone to the house's one floor, the early cut-off looks at one other floor, the room lift is gated off, a room source has two columns, and no entity shows a group.

## The base: one merge, nine conflicts, none of them the learner's

Solver against batch C alone conflicts in the same nine files, so **the solver's fixer resolves them all**, by taking batch C into `handoff/r12-fix-nzone-solver`. This group then starts on (that head + learner part 2), which merges clean.

| File | Hunks | What to keep |
|---|---|---|
| `away.py` | 2 | both, see below |
| `optimizer.py` | 10 | batch C's `away_until`, served space and setpoints over time; the solver's `zones`, zone table and `judged` bounds. Batch C's `in_force_at(when)` has to run before `zone_configs`, step by step |
| `tests/features.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/physics_metamorphic.py` | 1, 2, 1, 2, 2 | unions, read by hand |
| `tests/features_frozen_budgets.json` | 1 | re-derived |
| `tests/golden/claimed_drift.txt` | 2 scenarios | `valve_storage_flat_prices`, `valve_storage_low_target`: one claim each, measured on the merge |

**The one that is not a union.** Batch C plans a return from away inside the horizon: the fields after the return stand in the config, the set-back ones in `away_band`. The solver adds `zone_bands` once. After the merge each side needs its own: `zone_bands` computed with the away target inside `away_band`, and without it outside. Otherwise every group stays set back after the return, or is never set back. A test with K = 1 against no groups over a return shows it; the solver's fixer owes it.

## Shape

**One predicate.** `ThermalParameters.two_floors` (`thermal_model.py`): `two_zone_enabled and not nzone_active`. An entry can store groups and still have the two-floor flag. Of the coordinator's 22 readings of the flag, the ones that mean "the older two floors" read `two_floors`, `async_factory_reset` keeps the raw flag, and the three that mean "more than one zone" (the blended-flow fold, the valve's flow target, the layout check in `services.py`) read `several_zones`. The flag itself stays: `zone_loss_bases` takes the house's loss from it. That is also why the factory reset must see it raw: `factory_settings` writes the zone mode from it and keeps `zone_groups`, so `two_floors` there would store "off" and change every group's loss.

| Module (owner) | Interface | Behaviour with groups |
|---|---|---|
| `away.py` | `delivered_floors_c(...) -> tuple[float, ...]`, over today's `delivered_floor_c` | one floor per group, from its own figures through `own_figures` and `zone_configs`; without groups the one figure of today |
| `pump_schedule.py` | `floor_rails(params, state, floors) -> list[(temperature, floor)]` replaces `zone_temps`; `space_pump_should_run(rails=)` | a zone's temperature and its floor travel together. **A group no emitter heats is left out:** the pump cannot warm it, and its cold would hold the pump on for ever |
| `manual_plan.py` | `judge_now(..., rails, dhw_below_min)` | the same pairs; an empty list still counts as cold |
| `early_cutoff.py` | `threshold` and the `zone_cold` hold | listens to the first group's thermometer, or the indoor one where it has none; its limit is that group's target and plan (`sensor_trajectory`). Any other heated group under its own target holds the cut; the first group is skipped by its place, before the groups without emitter are, or an unheated first group would hide the first heated one |
| `room_source.py` | `_zone_weights(zone, params) -> tuple`, `interval_kw`, `forecast` | one column per group. A source names a group's id; `upper` and `lower` are the first and second; `both`, or an id that is gone, goes by floor area |
| `optimizer.py` | `_horizon_weather`, `_day_mean_weather` | both take room heat of any width: today `_horizon_weather` drops every series that has not exactly two columns, and the day mean reads columns 0 and 1, so a source's heat would vanish from the plan at one group and from three on |
| `entry_config.py` | the room-source zone's reader | takes a stored group's id beside the three names; anything else falls back to `both`, as today |
| `battery.py` | `build(..., bands)`, `label_measured` | one store per group, named `zone_place(id)`, on its own mass, loss and band |
| `payload.py` | `ZoneView`, `ZonesView` (`TypedDict`) | `zones`: a list, absent without groups |
| `zone_view.py` (**new**, pure, under 150 lines) | `view(params, config, state, read, report, when) -> ZonesView` | the only builder of the rows: id, label, temperature, `measured`, `heated`, target, lowest, emitter kind, verdict, call share |
| `published_plan.py` | `PlanHorizon.zone_temps` (M2's P5), projected as `zone_forecast` | one series per group id, on the plan sensor |
| `sensor.py` | `ZoneGroupTempSensor`; the two floor sensors | below |
| `services.py` | calls `zone_groups.refused_field(asked, config)` | `set_thermal_parameters` with a house or floor field on a house of groups changes nothing today and is acknowledged. It is refused, and the text names the groups. No new `.const` import |
| `diagnostics.py` | `"label"` in `TO_REDACT` | the per-group report, collinear pairs and call shares are already in `room_history` from `room_record.report_of`; only the label's redaction is missing. `a_per_h` keeps its name and gains the note "a rate, not a loss" |
| `coordinator.py` | wires only | `_floor_rails(now)` replaces `_delivered_floor`; `rooms.resolve(..., zone_temps=state.zone_temperatures)` with `two_zone=params.two_floors`; `_space_demand_kw` reads `house_heat_loss_base`; `_sim_coldest` reads the heated groups of `zone_temps`; `house_level` follows `sensor_trajectory` |

`state.zone_temperatures` already holds each group's reading, or the model's value where nothing reads it. No module reads `sensor_entity` again.

**Entities.** All on the one service device.
- `UpperFloorTempSensor` and `LowerFloorTempSensor` keep their unique ids. With groups they show `zones[0]` and `zones[1]`, available while that group is `measured`; with one group the lower one is unavailable. The payload's `upper_floor_temperature` stays the indoor thermometer, because `climate.py` shows it as the house's.
- From three groups on, one `ZoneGroupTempSensor` for every group, unique id `zone_group_<id>_temp`, made at the entry's reload. On by default for three and four groups where the group has a thermometer, off otherwise. Unavailable while its thermometer does not read; never another zone's value.
- A group taken away leaves its registry entry; `_async_remove_retired_entities` in `__init__.py` removes `zone_group_*` ids that no stored group has.
- `zones` and `zone_forecast` are attributes of the plan sensor, both in `_unrecorded_attributes`. Measured: 5,847 bytes of `zones` at 32 groups, none in the database.

```mermaid
sequenceDiagram
  participant C as coordinator.py
  participant A as away.py
  participant S as pump_schedule.py
  participant R as rooms.py
  participant V as zone_view.py
  C->>C: readings, state.zone_temperatures
  C->>A: delivered_floors_c, one per zone
  A-->>S: floors
  S-->>C: rails: pump, power guard, fixed pin
  C->>R: resolve(zone_temps)
  R-->>C: lift per group, into the solve
  C->>V: view(params, config, state, read, report)
  V-->>C: zones, into the payload
```

**Actuation: a proposed deviation from ADR-R12-035** (the orchestrator agrees, 24 December; the design review rules on it). The ADR asks for "target descriptors parameterized by actuation target id". `off_restore.py` already has that: every consumer has a key, its entity and its restorer, and a per-room valve registers a further key. `pump_arbiter.py` maps slots to entities, and `early_cutoff.py` has one switch. A `target_id="heat_pump"` with one value and one caller would be a dead parameter, which ADR-R12-033's amendment of 24 December refused for the solver's hooks. The sentence would read: *"Stage A writes to the heat pump alone, and a test holds that. `off_restore.py` restores by consumer key; whoever adds a second target in Round 13 adds its parameter with its caller."* **The test:** a house whose groups store climates and valves (`ZoneActuationSlot`) sends no call to any of them through a cycle, a cut, an unload and the end of the unload's grace (`_due` in `off_restore.py`). `pump_arbiter.py` and `off_restore.py` then need no edit.

## Each setup, what it shows and does (D12)

| Setup | No groups stored: the null | Groups stored |
|---|---|---|
| One zone | **bit-identical**: plan, payload, entities, service calls | one group: rails, cut and lift equal the house's; no new entity |
| Two floors | bit-identical; lift stays gated `two_zone` | two groups: each its own floor; the two floor sensors show them |
| Zone without emitter | does not exist | shown, `heated` false; asks for no pump, holds no cut, not in the coldest figure; its cold still moves heat in the model |
| Every zone with emitter | as today | each one can hold the pump and the cut |
| Valve none, manual, read, write | as today | the flow target is allowed from two groups on, as from two floors |
| Buffer none, small, store; wood tank | as today | one tank row in the battery view |
| Hot water off, separate, combi | as today | unchanged: tank rails know no zone |
| No room list, no group thermometers | as today | rows show the model's value, `measured` false; entities unavailable; the lift is gated by its quorum |
| No indoor thermometer | as today | the first group's own thermometer carries the cut; without one there is no cut |
| Room source none, upper, lower, both | as today | first, second, by area; or a group's id |
| Away, holiday, economy, mold guard | as today | each group's floor by its own figures; economy's widening stays out of the rails |

## Prototype

- **Archscore against the merge: dS +0.0018, admissible.** `coord_footprint` 2471 to **2468**; `untyped_payload_keys` stays at **0**; no other metric moves.
- The changed helpers against the old ones on houses without groups: 1,000 random states and 30 room-source settings, 0 differences.
- Three groups (floor-heated; radiators, lowest 17; store without emitter, lowest 5) give the floors 19, 17 and 5 and two rails. Away at 16 gives 16, 16 and 5.
- Not run: a whole cycle on the prototype, the suites, the figures of `tests/structure.py` (the seam map first needs `_floor_rails` in the place of `_delivered_floor`). The fixer reads structure first, on the base and on each part; no budget is raised.

## Parts, each green alone

| Part | Holds | Needs | Release note |
|---|---|---|---|
| 1 | `two_floors`, rails, cut-off, lift, held level, demand | solver, learner part 2, **P3** (moves the solve's assembly out of the function that calls `resolve`) and **P4** (the write half that calls `judge_now` and the space pump) | none: no form stores groups yet |
| 2 | `room_source.py`, `entry_config.py`, the two weather functions of `optimizer.py` | the solver's join with batch C, since `optimizer.py` conflicts there; **no line of `coordinator.py`** | none |
| 3 | `zones`, `zone_forecast`, sensors, battery, services, diagnostics, `strings.json` and six translations | part 1, **P5** (the horizon the series joins) | yes, with CONFIG-FLOW's form |

If M2 slips, parts 1 and 3 still build on the base above; the two calls then move with P3 and P4 as text, and `zone_forecast` is built in `plan_views` instead. The order in `after` stays.

**Open work on the same files.**

| Work | Shared files | Order |
|---|---|---|
| inputs-freshness-F (`handoff-wip/r12-fix-inputs-freshness-f-comms`, running) | `coordinator.py` | before part 1; no shared function |
| M2 P5 (running) | `payload.py`, `published_plan.py`, `sensor.py`'s plan classes | before part 3 |
| M2 P4 | `coordinator.py`'s write half | before part 1 |
| actuation-release-F | `pump_schedule.py`, `coordinator.py` | either side; its hunk in `space_pump_should_run` is a union |
| R12-NZONE-CONFIG-FLOW (claimed today) | `strings.json`, translations; it offers the group ids in the room-source select, part 2 reads them | union; part 2 before its select |
| card-visual-F `b9de86c4b7ad` | none; it edits the card, `accuracy.py` and `docs/dashboard-card.md` | free |

## Evidence

**Failing tests first.** Part 1, `tests/features_actuation.py`: three groups, one under its own floor and the house warm, keeps the space pump on; the store at 3 °C does not; a cold second group holds the cut, a cold store does not; the calls of the actuation test above. `tests/features_cycle.py`: a cycle with a short room in the second group lifts that group's row only, end to end; its null is the same cycle with two old floors, gate `two_zone`. Part 2, `tests/features_plan.py`, through `optimize()` and not the model alone: a source in the third of three groups warms that group in the plan and no other, and with one group the plan equals, to rounding, the house's without groups; the day-mean reference reads the same columns. Its null is two floors with a source upstairs, equal to the bit. Part 3, `tests/entities.py` and `tests/features_surface.py`: the sensors at 1, 2, 3, 4 and 5 groups, with and without a thermometer; one device; a removed group's entity is gone; the refused service; no label in a diagnostics export.

**Null controls.** Goldens and both claim files untouched in every part. A payload of one zone and one of two floors, equal byte for byte before and after. One group equal to no group for rails, cut and lift.

**Mutation targets.** `emitter_share > 0` in `floor_rails`; the first group skipped in the cut's hold; `<` at the floor and at the target; the fallback of an unknown id; three and four groups, and the thermometer, in the sensor's default; `"label"` in `TO_REDACT`; the pair (weekday, own floor) in `delivered_floors_c`. Carried tests: `COEFF_ALPHA` (9abf7252), a slot at exactly `COEFF_MIN_EXCESS_K` (97963251); da9e8e97 is recorded as equivalent. Part 2 rewrites `fold_coefficient`'s loop, so all three are re-read there.

**Class checks over the seam** (`dev/audit/config/bugclasses.json`): N-mode-coupled-write, N-unload-return, N-stale-step-actuation, N-entity-metadata, N-restart.

## Siblings

`git grep -nE 'two_zone|upper_temp|lower_temp|upper_floor|lower_floor|room_temp_trajectory' b8a33ef92862 -- custom_components/heatpump_optimizer`

| Site | Disposition |
|---|---|
| `coordinator.py`, 22 readings of the flag | covered: 15 read `two_floors`, 2 `several_zones`, 3 are gone into the rails, the demand reads `house_heat_loss_base`, and **one keeps the raw flag**: `async_factory_reset`, tested by a reset of a house with groups and floors, whose `zone_loss_bases` stay |
| payload `two_zone_enabled`, `climate.py`'s floor attributes | false with groups, so the card draws one house until CARD-DOCS |
| `coordinator.py` comfort learner's quiet period, `scenario_savings.py`, the fixed modes' set-points | the house's one figure by intent: they judge the house |
| `accuracy` promises | through `sensor_trajectory`, the first group's |
| `diagnosis.py`, `slab_seed.py`, `learner_progress.py`, `fabric_learning.py`, `topology.py`, `presets.py`, `flow_meter.py`, `modbus_prefill.py` | done, or owned, by physics, solver and learner |
| `lower_floor_modelled` notice | silent with groups: the row says `measured` false |

## Alternatives that lost

- **Clearing `two_zone_enabled` when groups are stored.** One line instead of 22, but `zone_loss_bases` then takes the one-zone loss for a house configured by floors, and its loss changes the day groups are saved.
- **One floor for the pump rails, the highest of the groups'.** A cellar with its own target of 15 would hold the pump on all winter.
- **`zone_upper`/`zone_lower` payload keys filled from groups.** `climate.py` and the card would show a group as the house.
- **Group series in every forecast row.** Ninety-six copies of each id.
- **A `zones` block built in the coordinator.** It raises `coord_footprint`; the builder takes six values instead.

## Carries

- **Received and placed:** solver ns-6 (rails), its two lift arguments, `_sim_coldest`, K source columns, the room-lift row of `docs/configuration.md` (part 1 rewrites it when the lift is live); learner nzl-1; umbrella nz-4, nz-10, nz-11 (as above).
- **Not taken: the mold cap of a what-if while away** (`capped_mold_floors` gets the banded target). By reading it is so on houses without groups too, no finding names it, and changing it breaks the null control. The orchestrator ruled that it is measured apart from this group: a finding of its own if it is real, dropped if not.
- `Carry: R12-NZONE-CARD-DOCS`: draw `zones` and `zone_forecast` from the plan sensor; `learner_progress` holds one row per group under `zone_place(id)`; a row with `measured` false says so.
- `Carry: R12-NZONE-CONFIG-FLOW`: the room-source select offers `both` and the stored groups' ids when groups are stored.
- **Text rule (ADR-R12-049):** part 1 changes sentences in `early_cutoff.py`, `pump_schedule.py` and `docs/configuration.md`, part 3 in `sensor.py`, `battery.py` and README's entity table. The fixer checks the roster row's list of findings against those and names each one it rewrites.
