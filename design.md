# R11-OUTSIDE-WOOD-MASONRY-HEATER: one room-side heat source seam, the masonry heater its first preset (architect note, round 2)

Designer seat, round 2, answering the design review `revise 052dcc5585` (verdict ref design-verdict/r11-outside-wood-masonry-heater at 515fb16535) point by point in section 0; the rest is the round-1 note revised in place. Base a331d3f6988c0b5738ed975c3dce9c477e4c4af2 (= origin/main at dispatch); round 1 measured at 2c6ade6f92. Between the two, main changed only `duty_ledger.py`, `inputs.py` and `pump_arbiter.py` under custom_components (`git diff --stat 2c6ade6f92 a331d3f6 -- custom_components/`), none of them a site this note cites, so every round-1 `path:line` holds at the base and was re-read there (the 17 `_learning_frozen(` lines print at the same numbers). Predecessors: R11-D12-TWOZONE-NO-LOWER-LEARNER merged (#4252, 9761df93bf); R11-OUTSIDE-HYBRID-SOURCE-P3A merged (#4249); P3B handed off, unmerged; P3C not dispatched. This note's rows sit after P3B's and P3C's, and the fixer re-reads both merged diffs before dispatch (designer.md step 9). Request: issue 4244 by joonas141, read as data; credit joonas141 and issue 4244 in the pull request and the release note. Owner requirement (tvofi 2026-12-12): any heat source that warms room air and is not on the water loop; owner amendment: a learner pause is allowed where measured. No finder harness: outside report (section 7 names the fixture and failing test). Triage: handoff-body/outside-4244-triage b8c19935b2.

## 0. Answers to the verdict

1. **Freeze callers.** All 17 `_learning_frozen(` callers at the base are enumerated in section 5b by kind, with a freeze-or-pass decision and its reason each; the new local evidence is one `Evidence` field, the room-heat verdict (prose name: it is not in the tree), three values, and section 5b names the callers that receive each. METERED_SPACE_HEAT is off both rows; the buffer learner passes. The instant kinds' duty cycle is measured with its null arm (section 7, measuring script, second arm).
2. **Matrix.** Section 6 adds emitter floor and radiators, crosses kind × input × wood furnace configured/absent, states the freeze order against `REASON_EXTERNAL_HEAT` (learning_freeze.py:158 is in `_shared`, ahead of every additive row, so the wood freeze wins and is the reason reported), and names each row's null control.
3. **D4.** Ruled by the orchestrator while this seat ran (inbox NOTE, CMD 1), quoted in D4: the room source is excluded from the saving baseline. The counting variant is kept as the alternative with its one-line reason. The ruling is under mandate 6893738184 (scope all, cited at dev/audit/rca/R11-RCA-3729-OPEN-AXIS.md); the owner may override it, which the design reviewer quotes on its verdict.
4. **Size.** Section 8: the scope is over one L; split into part 1 and part 2 as the verdict proposes, with the files and churn estimate of each.
- Carried notes: units-both answered in section 3 (the core lead stated as stored kWh); house-power answered in section 4, D7 (out of scope, and why).

## 1. What holds at the base

- Room air takes exactly two exogenous terms: `q_internal` (`internal_gains_at`, thermal_model.py:3408, or the constant) and solar, in `_single_zone_rates` (thermal_model.py:4081), `_two_zone_rates` (thermal_model.py:4107) and the batch twin's `internal_gains_at` call (thermal_model.py:4629). `external_heat_kw` enters only at the hydronic mix (thermal_model.py:3685-3692, :3808-3813). `WeatherSeries` (thermal_model.py:3053 "class WeatherSeries"), `ForecastSeries` (optimizer.py:3177 "class ForecastSeries") and `_Horizon` (optimizer.py:3041 "class _Horizon") carry no room flux.
- The water-side flux's carry chain: `_external_heat_forecast` (coordinator.py:5223), the coordinator's `series` (coordinator.py:1636 "def series"), `_horizon_weather` (optimizer.py:3264), `WeatherSeries.from_horizon` (thermal_model.py:3082), the three trajectories (`simulate_trajectory` :4227, `simulate_trajectory_batch` :4387, `simulate_trajectory_with_dhw` :4663) and `_replay_end_state` (optimizer.py:6593).
- The saving baseline `_compute_baseline_power` (optimizer.py:6399) passes no exogenous heat to its step (optimizer.py:6474-6477).
- Every fabric replay (house loss, lower floor, the slab estimate `_propagated_slab` coordinator.py:1120, the #4252 lower-zone carry) runs `_replay_interval` (coordinator.py:1075) into `_replay_step` (coordinator.py:1024), which carries nothing room-side.
- Freezes: `REASON_EXTERNAL_HEAT` is the first `_shared` check (learning_freeze.py:158) and idles every kind but the delivered ratio; kind-scoped freezes are `_ADDITIVE` rows (learning_freeze.py:120), reached only when `_shared` returns None. The hybrid source's row covers ROOM_AIR, OCCUPANCY, COMFORT, SPACE_HEAT, METERED_SPACE_HEAT with no evidence exemption.
- `wood_furnace_inferred` (wood_fuel.py:78) turns the furnace on from `external_heat_entity` alone; `external_heat_active` holds back electric hot water at dhw_planner.py:1230.

## 2. Owning seam

Owner: a new pure module, room-source (no Home Assistant imports, beside `hybrid_source.py` and `external_heat.py`): the per-source specification, presets, estimator, bounded forecast, freeze facts, the room-heat evidence value, the store record and (part 2) the coefficient folds. Callers only: `thermal_model.py` and `optimizer.py` carry one array field and add it as a term; `coordinator.py` reads entities, holds state, passes the forecast and the interval's delivered heat, and hands each `_learning_frozen` caller the evidence room-source computes; `config_flow.py`, `entry_config.py`, `const.py` declare rows; `learning_freeze.py` gains two rows and one `Evidence` field; `payload.py` one diagnostics block. Beside, not inside, the P3C hybrid seam: no shared fact, row or key with `hybrid_source.py`. No concern needs two owners.

## 3. Shape

**Physics.** `WeatherSeries`, `ForecastSeries` and `_Horizon` gain one optional field, room heat in kW, shape (n_steps, 2), columns (upper, lower); None is off. `simulate_step` gains a keyword room heat (upper, lower) kW, default None; `_single_zone_rates` adds the row sum beside `q_internal`, `_two_zone_rates` each column to its zone, the batch twin and `simulate_trajectory_with_dhw` read the same array. With None no addition is made (not "+ 0.0"), so every float is the base's bit for bit. `_horizon_weather` pads it as it pads `external_heat_kw` and sets None when all zero; `_replay_end_state` passes the step's row. The baseline step is untouched (D4).

**Per-source specification** (one source = one options slot; slots a and b from one field list): kind (masonry, stove, fireplace, air-to-air, electric-panel, other-stored, other-instant) fixes the release law and defaults, every default user-editable. Stored law, first-order mass dE/dt = charge - E/tau, release E/tau: masonry (tau 10 h, 30 kWh a firing, burn 2 h), stove (1.5 h, 8 kWh, 1.5 h), fireplace (0.5 h, 5 kWh, 1.5 h), other-stored. Instant law, release = measured power × factor: air-to-air (3.0), electric-panel (1.0), other-instant. Zone (two-zone only): upper, lower, both by `upper_floor_area_ratio`. Optional entities: surface temperature (stored), heat or power sensor (instant; read through `inputs.normalize_power_kw`), on/off flag (any). Numbers: surface coefficient kW/K (entered; part 2 learns it when empty), energy per firing, burn hours, decay hours, rated kW.

**Estimator**, once per cycle: state (release kW, stored kWh, firing since, unknown flag and reason) and the interval's delivered kWh, plus an accuracy class per slot: measured (instant kind with a power sensor) or estimated (every other input).
- Surface: release = coefficient × max(0, surface - room); stored kWh = release × tau. A cold mass reads zero.
- Flag only: while on, charge = energy per firing / burn hours, for at most burn hours per on-period; stored decays at tau.
- Both (units-both): stored kWh = coefficient × (surface - room) × tau + the core lead, where the core lead in kWh = max(0, energy per firing × min(1, elapsed / burn hours) - coefficient × (surface rise since ignition) × tau). Every term is kWh; only heat already fired is counted.
- Power sensor: release = power × factor; flag only (instant): rated kW while on. Neither input: the slot is refused in the options.

**Bounds on a promise.** (B1) total over the horizon at most stored × 0.8, per step at most max(present release, rated kW); (B2) stored kinds: the present state's decay truncated at 3 tau and 24 h; instant kinds: present release held 1 h then zero; (B3) zero and unknown raised when a numeric probe is older than 60 min (`INPUT_MAX_AGE_MINUTES`, the wood probes' figure) or a flag has read on longer than 12 h; (B4) zero in cooling. Restart restores stored kWh from a new store domain room-source and decays it by exp(-age/tau).

**Learners.** `Facts` gains room source releasing (any slot delivered a mean above 0.05 kW over the interval, the noise floor; an exponential tail is never exactly zero) and room source unknown. `Evidence` gains the room-heat verdict, values unseen (default), accounted, excluded, computed by room-source per caller from the slots' state. Two `_ADDITIVE` rows, after the hybrid rows and before `REASON_UNPLANNED_CHARGE`, kinds ROOM_AIR, OCCUPANCY, COMFORT, SPACE_HEAT (not METERED_SPACE_HEAT, not CEILING, PLANT, TANK_DRAW, DELIVERED_RATIO):
- room-source-unmodelled: raised while unknown and the verdict is not excluded.
- room-source: raised while releasing and the verdict is unseen.
Accounted is returned to the profile caller (internal gains) only when every releasing slot is measured class; otherwise unseen. With no slot configured both facts are False, so no row raises whatever the evidence: the null arm.

`_replay_interval` gains the interval's delivered room heat (upper, lower mean kW) and `_replay_step` passes it to `simulate_step`: one site for all four replay readers, the slab estimate included, which is what makes accounted true for them (the boost tail, boost.py:524, shows the replay's plant state is propagated, so the heat must ride the propagation, not only the residual).

**Hot water.** room-source never sets `external_heat_active`, never reads `external_heat_entity`, and its keys are not in `wood_furnace_inferred`'s list. Pinned by test.

```
options slot a/b -> room-source.specs(config)
entities --coordinator--> room-source.step -> state, delivered kWh, accuracy class
  delivered -> _replay_interval -> _replay_step -> simulate_step(room heat) -> residual -> folds
  state -> room-source.forecast (B1-B4) -> by zone -> series -> _horizon_weather -> _Horizon -> objectives, _replay_end_state
  state -> Facts (releasing, unknown) ; room-source.evidence(caller) -> Evidence.room-heat -> learning_freeze rows
```

## 4. Decisions, each with the alternative that lost

- **D1 coexistence.** A room source, the hydronic wood furnace and the hybrid source may coexist; the options refuse one entity mapped both as a room-source input and as `external_heat_entity`, a wood tank probe or the hybrid availability entity (error key room-source-entity-shared). Lost: refusing the wood group; a wood boiler and a fireplace act on different nodes. Freeze order when both act: `REASON_EXTERNAL_HEAT` is `_shared` and returns first, so while the furnace's detector holds, every kind idles as on the base and the reported reason is external_heat_source; the room rows apply only on the intervals it does not hold.
- **D2 its own group.** Rows on the `building` step, group room-source, after P3B's hybrid rows; kind-dependent rows show only once a kind is set. Lost: reusing the stove or flue slot, which `wood_furnace_inferred` (wood_fuel.py:78) turns into the furnace, the hold-back and the blanket freeze.
- **D3 fold with the release accounted, per caller.** Measured (section 7, stored arm): a blanket freeze keyed to a surface probe idles 82 % of a daily-fired mass's intervals, one keyed to the flag idles 12 % but leaves 83 % of the release unaccounted, a freeze while releasing idles 100 %. The replay learners fold with it accounted; the callers whose models take no room term freeze (section 5b), and their cost is stated there from both arms. Lost: `REASON_EXTERNAL_HEAT`'s blanket freeze; a freeze-only design.
- **D3b learned coefficient** (part 2). With the coefficient empty, fold it from the accepted house residual regressed on the surface excess, behind the house learner's gate, after `fold_house_heat_loss`; tau from the surface's log cooling slope on flag-off intervals. From a misset start (× 0.5, × 2) the fixture must converge on both coefficient and house scale, or the coefficient ships entered-only. Part 1 ships entered-only (the preset default). Lost: energy per firing from the flag alone (it carries no energy).
- **D4 the baseline excludes the room source.** Orchestrator ruling, quoted: "room-source heat is EXCLUDED from the saving baseline, the same as the wood furnace reference exclusion. Adopt the exclusion as D4 in the round-2 design.md, and keep the counting variant only as the rejected alternative with its one-line reason." (inbox NOTE, CMD 1, under mandate 6893738184; the owner may override.) Effect: `_compute_baseline_power` is unchanged; the reference runs without the room heat while the plan runs with it, so the saving includes the pump energy the source displaced, and no fuel cost is netted (D5). Lost: counting it in the reference (the baseline step passes the same row, one line), rejected by the ruling to keep one rule for every non-pump source.
- **D5 firewood cost and the wood advisor are refused.** `wood_fuel_ready` (wood_fuel.py:163) needs a wood tank and its detector; the advisor prices a tank charge. room-source reads no `wood_*` key and adds nothing to `_planned_fuel_sek` (optimizer.py:3208). Lost: pricing a firing; it needs a fuel term for a source the plan does not dispatch.
- **D6 two-zone.** Per-slot zone; the #4252 lower-zone carry replays through `_replay_interval` and carries it with no further site.
- **D7 house meter and peak guard: out of scope.** `_measured_house_power` (coordinator.py:6541) already reads an air-to-air unit or panel's draw as it happens, and the peak guard (`_async_peak_guard_transition`, coordinator.py:8605) acts on that measured meter; room-source adds no electrical forecast and writes no load, so the guard's inputs are the base's. Lost: forecasting an instant source's draw into the peak guard; the source's own thermostat is unseen (B2), so a forecast draw has no bound to state. Carry: dismissed: no change to the guard's inputs, and no measurement of a gap.

## 5. Sibling sites (enumerated)

**5a. Physics and carriers.** `git grep -n "internal_gains" -- custom_components/heatpump_optimizer/thermal_model.py custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/valve_store.py custom_components/heatpump_optimizer/sysid.py`: the rate sites by the field; both free-heat lines of `valve_store.py` add the step's room heat by the zone weights; each demand estimate in `optimizer.py` subtracts the step's room heat where it subtracts gains; sysid.py out of scope (stands down, 5b). `git grep -n "external_heat_kw" -- custom_components/heatpump_optimizer/optimizer.py custom_components/heatpump_optimizer/thermal_model.py custom_components/heatpump_optimizer/dhw_planner.py`: each carrier gains the field beside it except dhw_planner.py's `_Horizon` Protocol (the DHW plan reads no space flux).

**5b. Freeze callers**, `git grep -n "_learning_frozen(" -- custom_components/` (17 lines in coordinator.py, the definition at :6704 excluded; boost.py's `space_learning_frozen` is a separate predicate, not a caller). Verdict given: A accounted, X excluded, U unseen (default).

| line | caller | kind | verdict | freeze while releasing / unknown | reason |
|---|---|---|---|---|---|
| 983 | `_fold_flow_lift` | SPACE_HEAT | X | pass / pass | supply vs curve at the pump, read in water |
| 1165 | `_ceiling_frozen` | CEILING | none | not on the rows | electrical draw at the running floor |
| 1295 | `_freq_fold_blocked` | ROOM_AIR | X | pass / pass | kW-per-Hz map of the compressor; it reads only `":"` reasons anyway |
| 5310 | `_fold_measured_cop` | SPACE_HEAT or METERED | X | pass / pass | asked vs drawn at the pump; the metered kind is off the rows |
| 5563 | `_async_learn_buffer_cooling` | ROOM_AIR | X | pass / pass | tank standby, no room air; its kind is not changed (ventilation's freeze of it is the base's) |
| 5659 | `_async_learn_house_heat_loss` | SPACE_HEAT | A | fold / freeze | replay carries the delivered heat; unknown means it cannot |
| 5807 | `_async_learn_lower_floor_loss` | SPACE_HEAT | A | fold / freeze | same replay |
| 8968 | `_track_curve_comfort` | COMFORT | U | freeze / freeze | learns the curve that reaches target; a warmed room teaches a curve too low for an unfired day |
| 9163 | `_fold_internal_gains` | OCCUPANCY | A if all releasing slots measured, else U | fold or freeze / freeze | its residual is the replay's; an estimate error on a mass (30 % of 0.4-4.4 kW) exceeds its clip range |
| 9361 | `_inputs_unhealthy` | ROOM_AIR | X | pass / pass | snapshot health asks about three named readings; a daily fire must not block every rollback point |
| 9716 | defrost observe | DELIVERED_RATIO | none | not on the rows | delivered over asked |
| 9740 | `_record_accuracy` power gate | ROOM_AIR | X | pass / pass | electrical power, gates the defrost settlement (:9829) |
| 9747 | `_record_accuracy` draw-range fold | SPACE_HEAT | X | pass / pass | pump draw vs ask |
| 9758 | `_record_accuracy` lead scoring | ROOM_AIR | A | score / freeze | the scored plan carried the forecast; under unknown it promised zero while heat arrived |
| 9899 | DHW probe | PLANT | none | not on the rows | tank |
| 10709 | `_record_quiet_comfort_period` | OCCUPANCY | X | pass / pass | a temperature residents accepted is evidence whatever warmed the room |
| 10785 | `_run_system_identification` | SPACE_HEAT | U | stand down / stand down | its fit takes no room term |

Freeze cost, from section 7's script: U callers idle 100 % of intervals on a daily-fired mass, 50 % on a 1 kW panel at 15 % duty cycling every 40 min, 75 % at 40 %, and 100 % for a modulating air-to-air unit above 0.05 kW; every null arm (no release) 0 %. Internal gains on a panel or air-to-air with a power sensor fold (A). The curve tracker and sysid hold their last values through such a season; docs/configuration.md says so. Carry: R11-OUTSIDE-WOOD-MASONRY-HEATER (item room-term-in-curve-and-sysid: a room term in the curve tracker and sysid would lift both freezes; unmeasured, part 2's fixer measures it or dismisses it).

**5c. Class checks:** `python3 -I tools/audit/enumerate.py d14-classes`, run by the fixer on the new call sites.

## 6. D12 matrix (`python3 -I tools/audit/enumerate.py d12-cells`; room-source axes first)

Null control of every row unless stated: the same cell with the slot configured but reading zero release (surface at room temperature, flag off, power 0) plans and folds byte-identically to the unconfigured arm.

| axis, level | behaviour | test |
|---|---|---|
| no slot configured, every cell | plans, savings, payload, entity set, freeze reasons byte-identical; goldens, `tests/golden/claimed_drift.txt` and `tests/golden/card_claimed_drift.txt` byte-identical; no store file | golden.py, features_model.py |
| stored × {surface, flag, both} × furnace absent | estimator as section 3; rows as 5b | features_inputs.py |
| stored × {surface, flag, both} × furnace configured (`CONF_EXTERNAL_HEAT_ENTITY` or `CONF_WOOD_TANK_TOP_ENTITY`) | detector, hold-back and blanket freeze as the base; while it holds, reason external_heat_source for every caller; otherwise room rows as 5b; null: room slot at zero release equals furnace-only arm | features_inputs.py |
| instant × {power, flag, both} × furnace absent / configured | power × factor; rated kW while on; both: power; furnace as above; accuracy class measured only with power | features_inputs.py |
| any kind × neither input | refused (room-source-needs-input); null: options unchanged | config_flow_steps.py |
| same entity on room source and furnace or hybrid | refused (room-source-entity-shared) | config_flow_steps.py |
| probe stale / flag on > 12 h | unknown: zero forecast, unmodelled row on U and A callers, X pass | features_inputs.py |
| `CONF_INDOOR_TEMP_ENTITY` present / absent | present: room from the sensor; absent: room from the model, learners idle as today (`learner_room_unread`), forecast unchanged | features_model.py |
| hybrid source configured | coexist; hybrid row and room rows independent, hybrid first | config_flow_steps.py |
| emitter radiators | flux into room air; emitter output falls with the warmer room by the existing coupling | features_model.py |
| emitter floor (layout slab_shunt, valve_upper_direct_slab) | flux into room air only, never the slab node; the slab-to-room exchange falls through the coupling; `_propagated_slab` replays it via `_replay_interval`; test: fired day vs release removed moves the slab estimate, null arm byte-identical | features_model.py |
| layout no_valve / single_tank_valve / two_tank_4way | room term independent of the water path; with a valve, valve_store free heat includes it | features_model.py |
| combi_tank each; `CONF_DHW_TEMP_ENTITY` present / absent; hot water on / off | never held back (`external_heat_active` False) | features_plan.py |
| two_zone_mode off / on / auto × zone upper / lower / both × `CONF_LOWER_FLOOR_TEMP_ENTITY` present / absent | flux in its zone; lower absent: the #4252 carry replays it | features_model.py |
| compressor_modulation, pump_duty_mode, heat_curve_target_kind, mixing_valve_mode, valve_write_target, operation_mode each | the source changes the schedule and the valve's free heat only; observe and off write nothing | features_plan.py |
| climate summer_cool | no forecast (B4); learners idle by the cooling signal | features_inputs.py |

## 7. Evidence plan, by file

- Fixture: a fired-mass builder in `tests/plants.py` (40 kWh a day, tau 10 h, fired 07:00 for 1.5 h) and an instant builder (1 kW panel at a set duty, with and without a power sensor), simulated as truth and observed through the coordinator's replay for seven days.
- Failing test first (`tests/features_model.py`): on the fired fixture the plan schedules less pump heat than the same day with the release removed, and the house scale folds inside the null arm's band of truth while the release-removed arm folds below it. Red at the base.
- Freeze rows (`tests/features.py`, beside the hybrid row's pins): each 5b line's verdict under releasing and unknown, the external_heat_source precedence, and the zero-release null arm.
- Null control: no slot; `GOLDEN_MODE=drift` byte-identical; both claim files byte-identical (no claim).
- Mutation targets: the room term in each rate site; `_replay_step`'s pass-through; B1's 0.8, B2's truncation, B3's 12 h and staleness; the 0.05 kW floor; each row predicate; the evidence mapping for 9163 (measured vs estimated) and 9758; the shared-entity refusal; the zone split.
- Measuring script (`python3 -I <file>` prints the figures of D3 and 5b; first line the mass, second its null arm, then the instant arm by duty as panel %, air-to-air %):
```
import math
dt,N,thr=0.25,96,0.05
def stored(E,tau=10.0,b0=7.0,bh=1.5,k=0.08,room=21.0,n=6):
    rel=lambda t:sum(E/tau*math.exp(-s/tau) for d in range(6) if (s:=(t-b0)%24+24*d-bh)>=0)
    ts=[i*dt for i in range(N)];r=[rel(t) for t in ts]
    hold=lambda on:[any(on[(i-j)%N] for j in range(n+1)) for i in range(N)]
    p=hold([room+x/k>30 for x in r]);f=hold([E>0 and (t-b0)%24<bh for t in ts])
    tot=sum(r) or 1
    return round(100*sum(p)/N),round(100*sum(f)/N),round(100*sum(x for x,y in zip(r,f) if not y)/tot),round(100*sum(x>thr for x in r)/N)
def instant(d,period_min=40.0,kw=1.0,sub=60):
    pan=[];a2a=[]
    for i in range(N):
        on=sum(((i*15+m*15/sub)%period_min)<d*period_min for m in range(sub))/sub
        pan.append(kw*on>thr);a2a.append(kw*d>thr)
    return round(100*sum(pan)/N),round(100*sum(a2a)/N)
print("stored E=40",*stored(40.0));print("stored null E=0",*stored(0.0))
for d in (0.0,0.04,0.15,0.4,0.7,1.0):print("instant duty",d,*instant(d))
```

## 8. Size, split, hot files, words

- Size: one L is 3.0 h p75 (`tools/plan/durations.json`); the whole scope is about 25 files and 1800 changed lines (estimate by file: room-source module 350, coordinator 60, optimizer 50, thermal_model 40, config_flow 80, entry_config 30, const 40, learning_freeze 25, payload 15, valve_store 10, store 10, strings and six translations 420, two docs 80, tests 600), over one L. Split as the verdict proposes. **Part 1** (L): seam, physics, estimator with entered coefficients, bounds B1-B4, both freeze rows and the evidence field, options, words, docs; about 23 files, 1450 lines. **Part 2** (M, after part 1): D3b's coefficient and tau folds, their store fields and convergence tests, and the curve-tracker and sysid carry; about 5 files (room-source module, coordinator, store, docs/configuration.md, tests), 350 lines. Part 1 is complete without part 2 (entered-only coefficient, D3b's fallback).
- Hot files: `coordinator.py`, `thermal_model.py`, `optimizer.py`, `config_flow.py`, `learning_freeze.py`. Serial position: after P3B and P3C; other holders by hot-file merge. No sensor entity is added, so `sensor.py` stays P3C's.
- Words: row labels, descriptions, kind and zone options and the error keys in `strings.json` and the six translations; `docs/configuration.md` a "Room heat sources" subsection (each input's limits, defaults as starting points, which learners pause and when); `docs/how-it-works.md` one paragraph.
- Structure: the fixer runs `tests/structure.py` and `tools/audit/archscore/` before and after and asks before any budget raise.
- No p1/p2 grader split: no grader a restoring job registers is added.
- Carry: dismissed: unmeasured with a null control by this seat (finding-propagation.md): `_compute_baseline_power`'s step (optimizer.py:6474) passes no `hour_of_day`, so with a learned gains profile the reference reads the constant; for the orchestrator to measure.
