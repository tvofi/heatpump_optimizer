# R11-OUTSIDE-WOOD-MASONRY-HEATER: one room-side heat source seam, the masonry heater its first preset (architect note, round 1)

Designer seat. Base 2c6ade6f92050c113e04bef97750dab70f43a447 (= origin/main at dispatch); every line below is measured there. Predecessors: R11-D12-TWOZONE-NO-LOWER-LEARNER merged as #4252 (9761df93bf, in the base); R11-OUTSIDE-HYBRID-SOURCE-P3A merged (in the base); P3B handed off at 1cb0f971b0, unmerged; P3C not yet dispatched (its seam is the hybrid surface, decided by design 558aa60aa6). P3B's diff, read at its handoff head: `learning_freeze.py` untouched (the hybrid rows, `REASON_HYBRID_SOURCE` at learning_freeze.py:125, are already on main), eight `group="hybrid"` rows after the wood rows in `config_flow.py`, keys moved into `const.py`, four typed keys in `entry_config.py`. This note places its own rows after P3B's and re-reads P3B's and P3C's merged diffs before the fixer dispatches (designer.md step 9). Request: issue 4244 by joonas141, read as data; credit joonas141 and issue 4244 in every commit message, the pull request and the release note. Owner requirement (tvofi 2026-12-12): any heat source that warms room air and is not on the water loop; owner amendment: a learner pause is allowed where measured. No finder harness: outside report (section 6 names the fixture and failing test). Triage: handoff-body/outside-4244-triage b8c19935b2, measured at edae518476 and re-measured here.

## 1. What holds at the base

- Room air takes exactly two exogenous terms. `q_internal` (`internal_gains_at`, thermal_model.py:3408, or the constant) and solar enter `_single_zone_rates` (thermal_model.py:4081) and `_two_zone_rates` (thermal_model.py:4107; internal gains split by `upper_floor_area_ratio`, solar by its own fraction), and the batch twin's `internal_gains_at` call (thermal_model.py:4629). `external_heat_kw` enters only at the hydronic mix (thermal_model.py:3685-3692 single zone, :3808-3813 two zone, dropped into the wood tank when `two_tank_active`). `WeatherSeries` (thermal_model.py:3053 "class WeatherSeries"), `ForecastSeries` (optimizer.py:3177 "class ForecastSeries") and `_Horizon` (optimizer.py:3041 "class _Horizon") carry no room flux.
- Carry chain of the water-side flux: `_external_heat_forecast` (coordinator.py:5223), then the coordinator's `series` (coordinator.py:1636 "def series"), `_horizon_weather` (optimizer.py:3264, None when all zero), `WeatherSeries.from_horizon` (thermal_model.py:3082), and the three trajectories (`simulate_trajectory` :4227, `simulate_trajectory_batch` :4387, `simulate_trajectory_with_dhw` :4663), `_replay_end_state` (optimizer.py:6593). Both solve paths read the one `_Horizon` through `_solve_objectives`.
- The saving baseline `_compute_baseline_power` (optimizer.py:6399) passes no exogenous heat to its step (optimizer.py:6474-6477); the wood furnace is excluded from the reference by owner ruling, and its firewood cost is subtracted from the saving through `_planned_fuel_sek` (optimizer.py:3208).
- Every fabric replay (house loss, lower floor, slab estimate, the #4252 lower-zone carry) runs through `_replay_interval` (coordinator.py:1075) into `_replay_step` (coordinator.py:1024), which passes solar and `hour_of_day` and nothing room-side. The house residual (`_async_learn_house_heat_loss`, coordinator.py:5634) feeds `_fold_solar_aperture`, `_fold_internal_gains` (coordinator.py:9140) and `fold_house_heat_loss` (fabric_learning.py:213) in that order.
- Freezes: `REASON_EXTERNAL_HEAT` is the first `_shared` check (learning_freeze.py:158) and idles every `Sample` kind; kind-scoped freezes exist only as `_ADDITIVE` rows (learning_freeze.py:120), e.g. `REASON_HYBRID_SOURCE` over ROOM_AIR, OCCUPANCY, COMFORT, SPACE_HEAT, METERED_SPACE_HEAT.
- `wood_furnace_inferred` (wood_fuel.py:78 "def wood_furnace_inferred") turns the furnace on from `external_heat_entity` alone; the detector's `external_heat_active` holds back electric hot water at dhw_planner.py:1230.
- Other readers of the gains constant, the sibling sites of section 5: the valve curve's free heat in `valve_store.py`, seven demand estimates in `optimizer.py`, and `sysid.py`'s own gains term.

## 2. Owning seam

Owner: a new pure module, room-source (no Home Assistant imports, beside `hybrid_source.py` and `external_heat.py`). It owns the concern end to end: the per-source specification read from the options, the presets, the release estimator, the forecast with its bounds, the freeze facts, the store record, and the coefficient folds. Callers only: `thermal_model.py` and `optimizer.py` carry one new array field and add it as a term, exactly as they carry `external_heat_kw`; `coordinator.py` reads the entities, holds the per-source state, passes the forecast and the interval's delivered heat (its methods registered in `tests/seam_map.json`: the read and forecast `core`, the replay pass-through `learning`); `config_flow.py`, `entry_config.py`, `const.py` declare the rows; `learning_freeze.py` gains two rows; `payload.py` one diagnostics block. No concern needs two owners: the physics term is the existing exogenous-flux contract of `WeatherSeries`, not a second owner of the source.

## 3. Shape

**Physics.** WeatherSeries, ForecastSeries and `_Horizon` gain one optional field, room heat in kW, shape (n_steps, 2), columns (upper zone, lower zone); None is off. `simulate_step` gains a keyword room heat of (upper, lower) kW, default None. `_single_zone_rates` adds the row sum to room air beside `q_internal`; `_two_zone_rates` adds each column to its zone; the batch twin and `simulate_trajectory_with_dhw` read the same array. With None, no addition is made (not "+ 0.0"), so every float is the base's bit for bit. `_horizon_weather` pads it as it pads `external_heat_kw` and sets None when all zero. `_replay_end_state` passes the step's row. The baseline step (optimizer.py:6474) passes the same row (decision D4).

**Per-source specification** (room-source; one source = one options slot, two slots, a and b, built from one field list so a third slot is one constant):
- kind: masonry, stove, fireplace, air-to-air, electric-panel, other-stored, other-instant. A kind fixes the release law and the defaults below; every default is a user-editable option, and the docs say they are starting points.
- release law: stored (a first-order mass: dE/dt = charge - E/tau, release = E/tau) for masonry (tau 10 h, 30 kWh a firing, burn 2 h), stove (1.5 h, 8 kWh, 1.5 h), fireplace (0.5 h, 5 kWh, 1.5 h), other-stored; instant (release = measured power times a factor) for air-to-air (factor 3.0, the heat per electrical kW), electric-panel (1.0), other-instant.
- zone (two-zone installs only): upper, lower, or both by `upper_floor_area_ratio`.
- optional entities: surface temperature (stored kinds), heat or power sensor (instant kinds; a power unit read through `inputs.normalize_power_kw`), on/off flag (any kind; binary_sensor, switch, input_boolean).
- numbers: surface coefficient kW/K (entered; learned when left empty, D3), energy per firing kWh, burn hours, decay hours, rated kW (instant kinds without a power sensor: the flag gives on, rated kW the heat).

**Estimator** (room-source, called once per cycle by the coordinator): `step(spec, previous state, readings, room temperature, dt)` returns the state (release kW now, stored kWh, firing since, unknown flag and its reason) and the interval's delivered kWh. Room temperature is the indoor sensor, or the model's room state when none is mapped.
- surface sensor: release = coefficient × max(0, surface - room); stored = release × tau. A cold mass reads zero.
- flag only: while on, charge = energy per firing / burn hours, at most for burn hours per on-period; stored decays at tau.
- both: magnitude from the surface; while the flag is on, the charge already put in that the surface does not yet show (energy per firing × min(1, elapsed / burn hours) minus the rise since ignition) is added to stored, so the core's lead is counted only for heat already fired.
- power sensor (instant): release = power × factor. Flag only (instant): rated kW while on.
- neither input on a slot: the slot is refused in the options (error key, section 4), never estimated.

**Bounds on a promise (brief point 4).** A forecast the plan receives is: (B1) at most stored × 0.8 in total over the horizon and at most the larger of the present release and rated kW per step; (B2) for stored kinds the decay of the present state, truncated at 3 tau and 24 h; for instant kinds the present release held 1 h then zero, since the source's own thermostat is unseen; (B3) zero, with the unknown flag raised, when a numeric probe is older than its `INPUT_MAX_AGE_MINUTES` entry (60 min, the wood probes' figure) or a flag has read on longer than 12 h (the stuck helper: no further charge after burn hours, and no promise at all after 12 h); (B4) zero in cooling (`pump_arbiter.cooling_mode`: the plan is let go there already). An unknown source promises nothing, so the plan falls back to today's arithmetic and the measured room corrects the next solve. Restart: stored is restored from a new store domain room-source (stored kWh and its time per slot, via `store.save_held` / `store.load_mapping` as the hybrid flags are) and decayed by exp(-age/tau), which is the model's own law.

**Learners (D3).** `Facts` gains room source releasing (any slot delivered > 0 over the interval) and room source unknown. Two `_ADDITIVE` rows, never `_shared`:
- REASON room-source-unmodelled over ROOM_AIR, OCCUPANCY, COMFORT, SPACE_HEAT, METERED_SPACE_HEAT, raised while any slot is unknown (B3): the release is unmodelled.
- REASON room-source over the same kinds, raised while releasing and the caller does not pass evidence that its replay accounts for the release. The house-loss and lower-floor learners pass it (their replay carries the delivered kWh, below); the internal-gains learner, the comfort tracker, the quiet-comfort window and sysid do not, so they idle while a source releases.

`_replay_interval` gains the interval's delivered room heat (upper, lower mean kW) and `_replay_step` passes it to `simulate_step`; this one site covers all four replay readers. With nothing configured the argument is None and the replay is the base's.

**Hot water (brief point 5).** room-source never sets `external_heat_active`, never reads or writes `external_heat_entity`, and its keys are not in `wood_furnace_inferred`'s list, so the detector and dhw_planner.py:1230 see exactly the base's inputs. Pinned by test.

**Flow.**
```
options slot a/b -> room-source.specs(config)
entities --coordinator read--> room-source.step(...) -> state, delivered kWh
   delivered kWh -> _replay_interval -> _replay_step -> simulate_step(room heat) -> residual -> folds
   state -> room-source.forecast(...) (B1-B4) -> split by zone -> series(room heat) -> _horizon_weather
        -> _Horizon -> objective / objective_batch / baseline / _replay_end_state
   state -> freeze facts -> learning_freeze._ADDITIVE ; state -> payload block room-source
```

## 4. Decisions, each with the alternative that lost

- **D1 coexistence.** A room source and the hydronic wood furnace (or the hybrid source) are different devices and may coexist; the options refuse only one entity mapped both as a room-source input and as `external_heat_entity`, a wood tank probe or the hybrid availability entity (error key room-source-entity-shared), which would count one fire twice. Lost: refusing the wood group outright; a house with a wood boiler and a fireplace is a real D12 row and the two act on different nodes (tank vs room air).
- **D2 its own group.** Rows on the `building` step, a group named room-source, after P3B's hybrid rows; each slot's rows beyond its kind show only when the kind is set. Lost: reusing the stove or flue slot; `wood_furnace_inferred` (wood_fuel.py:78) turns the furnace on from it and with it the hot-water hold-back and the blanket freeze. The stove or flue row's description gains one sentence pointing room heaters to the new group (triage carry 1).
- **D3 fold, not freeze, for the house learners.** Measured on a daily-fired mass (command in section 6, figures from its output): a blanket freeze keyed to a surface probe idles the house learner on 82 % of the day's hours; keyed to a fire flag it idles 12 % but leaves 83 % of the day's release folding into the heat-loss scale; a freeze "while releasing" idles 100 %, because the decaying tail never reaches zero on a mass fired daily. Folding with the release accounted is the only option that learns at all. The internal-gains learner is paused while releasing: its profile is clock-indexed and clipped at three times the 0.3 kW constant, while a 30 % estimate error on that mass is 0.12 to 1.3 kW, at or above its whole range; the fixer measures it (section 6) and drops that kind from the row if the misscaled arm drifts no further than the null arm. Sysid and the comfort learners idle because their models take no room source. Lost: `REASON_EXTERNAL_HEAT`'s blanket freeze (above); a freeze-only design with no model term (the house learner would idle on every fired day).
- **D3b learned coefficient.** When the surface coefficient is left empty it is folded from the accepted dark house residual, regressed on the surface excess, behind the house learner's own gate, after `fold_house_heat_loss`; tau is folded from the surface's log cooling slope on flag-off intervals, a fit that needs no room residual. Decision rule for the fixer: from a misset start (coefficient × 0.5 and × 2) the fixture must converge on both the coefficient and the house scale; if the two are not separable there, the coefficient ships as entered-only (the preset default) and the docs say so. Lost: learning energy per firing from the flag alone; the flag carries no energy (brief).
- **D4 the baseline includes the room source.** The source's heat reaches the room whatever controller runs, as the sun's does, and none of these sources is priced here (D5), so a reference without it would book its whole heat as the optimizer's saving, and an air-to-air pump's heat without its electricity. The wood-furnace ruling pairs exclusion from the reference with subtracting the firewood's cost; this seam has no such cost. Lost: excluding it as the furnace is excluded. If the owner wants the furnace's rule here, the alternative is one line (the baseline step drops the row) plus D5's pricing; flagged for the design reviewer.
- **D5 firewood cost and the wood advisor are refused for room sources.** `wood_fuel_ready` (wood_fuel.py:163) requires a wood tank and a tank-side detector; the advisor's windows price a charge into that tank against the pump; nothing of either describes a mass in the room. The room source reads no `wood_*` key and adds no fuel to `_planned_fuel_sek`. Lost: pricing a masonry firing; it would need a fuel term in the objective for a source the plan does not dispatch.
- **D6 two-zone.** Per-slot zone option; the two-zone step adds each column to its zone. The #4252 lower-zone carry replays through `_replay_interval`, so it carries the room heat with no further site (triage carry 2).

## 5. Sibling sites (enumerated)

- Readers of a room-side gain: `git grep -n "internal_gains" -- custom_components/heatpump_optimizer/thermal_model.py custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/valve_store.py custom_components/heatpump_optimizer/sysid.py`. Covered: the three rate sites, by the field; both free-heat lines of `valve_store.py` add the step's room heat by the same zone weights (the valve curve needs less flow under a warm mass); each of the seven demand estimates the grep prints in `optimizer.py` subtracts the step's room heat per zone where it subtracts gains. Out of scope: sysid.py (idled by the room-source row, D3).
- Carriers of `external_heat_kw`: `git grep -n "external_heat_kw" -- custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/thermal_model.py custom_components/heatpump_optimizer/dhw_planner.py`. Each carrier gains the room field beside it, except dhw_planner.py's `_Horizon` Protocol: the DHW plan reads no space flux.
- Freeze callers: `git grep -n "_learning_frozen(" -- custom_components/heatpump_optimizer/coordinator.py`, each a row of the matrix below by its kind.
- Class checks over the seam: `python3 -I tools/audit/enumerate.py d14-classes`, run by the fixer on the new call sites; dev/audit/config/bugclasses.json carries no seam field, so the run is by class mechanism.

## 6. D12 matrix (`python3 -I tools/audit/enumerate.py d12-cells`; room-source axes are new and listed first)

| axis, level | behaviour | test |
|---|---|---|
| null: no slot configured, every cell | plans, savings, payload, entity set, freeze reasons byte-identical; goldens byte-identical, both claim files byte-identical; no store file | golden.py, features_model.py |
| kind stored × input surface / flag / both / neither | estimator as section 3; neither refused (room-source-needs-input) | features_inputs.py |
| kind instant × power sensor / flag / both / neither | power × factor; rated kW while on; both: power; neither refused | features_inputs.py |
| probe stale / flag on > 12 h | unknown: zero forecast, room-source-unmodelled raised, a once-per-outage warning | features_inputs.py |
| CONF_INDOOR_TEMP_ENTITY present / absent | present: room from the sensor, house learner folds with the release; absent: room from the model, learners learn nothing as today (`learner_room_unread`), forecast unchanged | features_model.py |
| CONF_EXTERNAL_HEAT_ENTITY / CONF_WOOD_TANK_TOP_ENTITY present (wood furnace) | coexist; detector and hold-back as the base; same entity refused (D1) | config_flow_steps.py, features_inputs.py |
| hybrid source configured | coexist; same entity refused | config_flow_steps.py |
| layout no_valve / single_tank_valve / slab_shunt / two_tank_4way / valve_upper_direct_slab | room term is independent of the water path; with a valve, valve_store free heat includes it | features_model.py |
| combi_tank each level; CONF_DHW_TEMP_ENTITY present / absent | hot water never held back by a room source (`external_heat_active` False) | features_plan.py |
| two_zone_mode off / on / auto × zone upper / lower / both × CONF_LOWER_FLOOR_TEMP_ENTITY present / absent | flux in its zone; lower absent: the #4252 carry replays it | features_model.py |
| compressor_modulation each; pump_duty_mode control / observe / off; heat_curve_target_kind; mixing_valve_mode, valve_write_target each; operation_mode each | the source changes only the schedule and the valve's free heat; observe and off write nothing | features_plan.py |
| climate summer_cool (cooling) | no forecast (B4); cold mass reads zero; learners already idle by the cooling signal | features_inputs.py |

## 7. Evidence plan, by file

- Fixture: a fired-mass builder in `tests/plants.py`, a plant whose true room receives the first-order release of the measuring script below (40 kWh a day, tau 10 h, fired 07:00 for 1.5 h), simulated as the truth and observed through the coordinator's replay over at least seven days.
- Failing test first (`tests/features_model.py`): on the fired fixture, the plan with the room source configured schedules less pump heat than the same day with the release removed (the brief's perturbation), and the house heat-loss scale folds within the null arm's band of the truth while the release-removed arm folds below it. Both fail at the base (no field, no slot).
- Null control: no slot configured; `GOLDEN_MODE=drift` byte-identical, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` byte-identical (no claim at all; the card is untouched).
- D3 measurement: the internal-gains profile on the fixture with the estimate misscaled ±30 %, with and without the OCCUPANCY kind in the room-source row, against the null arm (D3's drop rule).
- Mutation targets: the room term in each of `_single_zone_rates`, `_two_zone_rates`, the batch twin; the baseline row; `_replay_step`'s pass-through; B1's 0.8 cap, B2's truncation, B3's 12 h and staleness branches; the two freeze predicates and the accounted evidence; the shared-entity refusal; zone split.
- Measuring script (the freeze figures of D3; run as `python3 -I <file>`):
```
import math
E,tau,b0,bh,k,room,dt=40.0,10.0,7.0,1.5,0.08,21.0,0.25
rel=lambda t:sum(E/tau*math.exp(-s/tau) for d in range(6) if (s:=(t-b0)%24+24*d-bh)>=0)
ts=[i*dt for i in range(96)];r=[rel(t) for t in ts];n=6
hold=lambda on:[any(on[(i-j)%96] for j in range(n+1)) for i in range(96)]
p=hold([room+x/k>30 for x in r]);f=hold([(t-b0)%24<bh for t in ts])
print(round(100*sum(p)/96),round(100*sum(f)/96),round(100*sum(x for x,y in zip(r,f) if not y)/sum(r)),round(100*sum(x>0.1 for x in r)/96))
```

## 8. Hot files, order, words, carries

- Hot files: `coordinator.py`, `thermal_model.py`, `optimizer.py`, `config_flow.py`. Serial position: after P3B (rows and keys beside the wood group) and P3C (coordinator, `sensor.py`, strings); other holders by hot-file merge. This group adds no sensor entity (the payload block is diagnostics), so `sensor.py` stays P3C's.
- Words: every row label, description, the kind and zone select options and the three error keys in `strings.json` and the six translations (en, fi, sv, de, da, nb); `docs/configuration.md` a "Room heat sources" subsection under "Heating system and heat storage" stating each input's limits (the triage table) and that defaults are starting points; `docs/how-it-works.md` one paragraph on the room term and the learner rows.
- Structure: logic lives in room-source, so `coordinator.py` gains reads and call sites only; the fixer runs `tests/structure.py` and `tools/audit/archscore/` before and after, and asks before any budget raise.
- No p1/p2 split: the change adds no grader a restoring job registers.
- Carry: dismissed: unmeasured with a null control by this seat, so not carried (finding-propagation.md): `_compute_baseline_power`'s step (optimizer.py:6474) passes no `hour_of_day`, so with the gains profile learned the reference reads the flat constant where the plan reads the profile; for the orchestrator to measure.
