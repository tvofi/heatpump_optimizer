# R12-MOVE-M2-SOLVE-PIPELINE: the solve step leaves the coordinator in five parts

Read at fb6a588c058e (actuation-step on #4908's 1a9285d3d9af). Plan ADR-R12-041. Finding texts at 270ae5a772cb. Paths without a directory are under `custom_components/heatpump_optimizer/`; names that do not exist yet are said to be new. Probes are in `proto/`, the prototype as one patch per part. **P1 and P5 are complete below and can be approved alone.** P2, P3 and P4 follow in this file.

| part | edits `coordinator.py` | lines leaving it | finding | start |
|---|---|---|---|---|
| P1 solved payload | yes | 320 net | none | now |
| P5 one horizon | **no** | 0 | D9-s2-01 | when P1 is handed off |
| P2 solve record | yes | see P2 | D3-s1-02 | after P1 |
| P3 hub writer | yes | see P3 | none | after P2 |
| P4 pipeline and step tail | yes | see P4 | D16-s2-01 | after P3 and the predecessors P4 names |

P1, P2, P3 and P4 all edit `coordinator.py` and never run at once. P5 runs beside any of P2 to P4.

## P1. The solved half of the payload is built outside the coordinator

**Owner:** published_plan (new module). It owns what one plan looks like in the payload. Pure: it holds no state, reads no clock, no `hass` and no coordinator. `payload.py` keeps the types, `sensor.py` keeps the entities, the coordinator keeps the assembly of the other views.

**Interface.** One entrance for a solved plan and one for none; both return a `SolvedSlice` where today's two functions write into the caller's dict:

```python
def solved_payload(result, current_action, *, active: tuple[bool, bool], params: ThermalParameters, dt_hours: float,
                   dhw_accuracy: AccuracyTracker, source_field: SpaceForecastStep, cooling: bool) -> SolvedSlice
def unsolved_payload() -> SolvedSlice
```

**Moved:** `_build_plan_views` (as plan_views), `_dhw_confidence_band`, `_apply_result_payload`, `_apply_unsolved_payload`, `_plain_types`, each public there because a private name read across modules is counted. `_build_data_dict` stays and ends in one `return {**data, **slice}`. `active` is `action_heating_channels` of the running action, read by the caller, so the module does not import `entity.py`.

**One simplification, checked:** the rows took their zone flag from the payload key `two_zone_enabled`, which `_thermal_view` copies from the same `ThermalParameters`; no later view writes that key. They now read `params.two_zone_enabled` directly.

**Files:** `coordinator.py`, published_plan (new), `payload.py` (two docstrings), `entity.py` (one docstring), `tests/seam_map.json` (two entries leave), a closure for the new module, the module map in `docs/architecture.md`. Tests that name a moved function change the name and hand in the arguments: `tests/features.py` (22 lines), `tests/features_plan.py` (9), `tests/plan_view.py` (4), `tests/guard_pins.py` (2), `tests/entities.py` (1). Killed-by records of `tests/mutation_ledger/killed_by/coordinator.py/` for the five functions move with them. `tests/features.py` takes no new line; new checks go in `tests/features_plan.py`.

**Pins** (new checks): the solved and the unsolved slice carry the same key set (kept, now on return values); `solved_payload` called twice on one plan returns equal slices and changes neither the plan nor the action; the module imports neither `coordinator.py` nor Home Assistant.

**Null control.** No behaviour changes, so the control is the payload itself. `proto/payload_probe.py` runs one real solve per setup and hashes the whole published dict, `solve_time_ms` left out: table below, equal at the base and on P1 in each.

**In flight:** `proto/touch.py` lists the functions each open head changes. None of learners-admission-F 184f5c22, actuation-release 1099650a, entry-config-F 12d93629, services-repairs-F 72a1ee4c, config-validation 81c6c8d9 or the cycle-lifecycle snapshot 07eac4e9 changes a function P1 moves. P1 relies on nothing of cycle-lifecycle.

## P5. The payload carries the horizon once (D9-s2-01)

**What is true of the finding here.** The payload holds each planned step four times, in `schedule`, `dhw_schedule` and the two plans' `forecast`. The recorder half does not hold at this base: `schedule`, `dhw_schedule` and `forecast` are all in their sensors' `_unrecorded_attributes`, so none reaches the database. What is left is size and memory: the state machine keeps its own copy of every attribute (`entity.py`, `_finite` rebuilds each list on each write), so the payload's rows are a second set of the same dicts.

**Owner:** published_plan builds the horizon, plan_rows (new module, pure) projects it.

**Shape.** The payload gains one key, `horizon`, a `PlanHorizon` (new TypedDict in `payload.py`): one list per series, each on the solve's own unrounded value. It loses `schedule`, `dhw_schedule` and the `forecast` inside `space_plan` and `dhw_plan`; those two keep slots, totals and `active_now`. An unsolved payload carries an empty `horizon`.

```python
def horizon_of(data) -> PlanHorizon                 # {} before a plan
def schedule_rows(h) -> list[ScheduleStep]          # ScheduleSensor
def dhw_schedule_rows(h) -> list[DhwScheduleStep]   # DHWScheduleSensor
def space_forecast(h) -> list[SpaceForecastStep]    # SpaceHeatingPlanSensor
def dhw_forecast(h) -> list[DhwForecastStep]        # DHWHeatingPlanSensor
```

**No entity changes.** `ScheduleSensor` documents that its attribute stays as shipped, and automations read it. Every attribute keeps its name, rows, order, rounding and unrecorded flag; an entity asks the projection where it read the key.

**Every reader of the four keys** (`git grep -nE '"(schedule|dhw_schedule|space_plan|dhw_plan)"'` over the package): `sensor.py` (`ScheduleSensor`, `ScheduleStepsSensor`, `DHWScheduleSensor`, `_PlanSensorBase` and its two classes, `_next_slot_start`, the "first plan" reason), `binary_sensor.py` `_plan_outdoor_now`, `notifier.py` `_comfort` (it joined two row lists by time; the columns already are aligned, so `_comfort_cause` goes), `diagnostics.py` (step count). `debugger.py` reads neither. The card reads entity attributes only. The reload handover passes the payload inside one process, so it never meets the older shape.

**Failing test first**, in `tests/features_plan.py`: the compact JSON of a solved payload at the default horizon is under 50,000 bytes, and no planned step's time stands in it more than once outside the slots (today 80,458 bytes, four times).

**Null control:** the four projections equal, row for row, what the base publishes, in every setup of the table; an empty horizon gives the four empty attributes and "no schedule", "no plan". **Mutation targets:** the hot-water fill (0.0 in `schedule`, absent row in `dhw_schedule`), the one-decimal tank temperature, `schedule_steps` as the shortest series, the known-price fill, `heat_source_price` absent and present.

**Counts, one cycle at the default horizon (96 steps, four plan entities):** row dicts the payload retains fall from 384 to 0; the state machine keeps its 384 in both. Rows built: base 384 for the payload and 384 on each of the cycle's three entity writes, 1536; P5 builds 768 on each write (the projection, then `_finite`'s copy), 2304, all short-lived. Nothing in the solve changes.
Kept simple on purpose: a cache per entity would bring 2304 back to 1536 and keep a second set of rows alive again, which is the finding.

**Files:** published_plan, plan_rows (new), `payload.py`, `sensor.py`, `binary_sensor.py`, `notifier.py`, `diagnostics.py`, `docs/architecture.md`, a closure for plan_rows. Tests that build a payload by hand (`tests/entities.py`, `tests/features.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/replay.py`) go through one helper in `tests/harness.py` that turns rows into a horizon. No golden moves: `tests/golden.py` records the solver's result, not the payload.

**Order:** before R12-NZONE-CYCLE-SURFACE, which adds zone views to the payload: a zone's trajectory is then one more column, not a fifth row list. M1 also edits `payload.py`, in other types; either order.

### Alternatives that lost

- **Retire the two legacy sensors' attributes.** Smallest payload, but it takes away an attribute the code promises to keep. An owner's decision, not this finding's.
- **Derive `schedule` from the two forecasts.** Those are rounded to two decimals and `schedule` is not, so its values would change.
- **Put an object with cached rows in the payload.** The byte count would fall because the serializer no longer sees the rows, while they stay in memory.

## Readings, P1 and P5

One real solve per setup, prices and weather injected, clock frozen, worker replaced by the in-process solve (`proto/payload_probe.py`). The hash is over the payload with the rows projected back into the four old keys.

| setup | payload hash at base | P1 | P5 | bytes base / P1 / P5 | plan row dicts held, base / P5 |
|---|---|---|---|---|---|
| single zone, hot water | 81f644160de3ac37 | equal | equal | 80,458 / 80,459 / 32,493 | 391 / 7 |
| two zones | be20d1f14373bd4d | equal | equal | 85,678 / 85,677 / 37,442 | 393 / 9 |
| no hot water | 39d8dbc430d18828 | equal | equal | 69,742 / 69,742 / 27,208 | 291 / 3 |
| combi store | not read yet | | | | |
| heat meter, pump and house power configured, unread | 7e4d145275888d3d | equal | equal | 80,456 / 80,455 / 32,491 | 391 / 7 |
| duty mode observe | 81f644160de3ac37 | equal | equal | 80,458 / 80,458 / 32,493 | 391 / 7 |

The setups without a meter are the null for the meter row. The finding read 81,409 bytes, and 47,411 with half the horizon. The one-byte differences are `solve_time_ms`. The dicts P5 still holds are the plans' slots. Combi store: the first configuration did not make the store active, so its row is open and no figure is claimed.

Architecture score and structure metrics of P1 and P5: running, added here when read.
