# R11-OWNER-FLOW-METER-HEAT: flow-derived heat as measured heat, its placement and guard, and a house-circuit meter (round 2)

Architect note (decision 0014), revising 17a62c1444 against design-verdict 1ad1a65404 (`Design review: revise 17a62c1444 class-open`). Base: origin/main 9425e7af4f. Predecessor R11-OUTSIDE-COP-SOURCE: PR #4013, open at 40ba1497c8; its diff against the base leaves `custom_components/heatpump_optimizer/flow_meter.py` untouched and changes `thermal_model.py` in the COP law only. Its part 2, `design/r11-outside-cop-source` 37fdcb7a13, owns `cop_evidence` and `InstallCapability`'s COP-sensor fields. Sibling: `design/r11-outside-hybrid-source` 4f7c96badd, approved, which re-cuts the emitter node behind a valve. Paths are under `custom_components/heatpump_optimizer/` unless they start with `tests/`, `dev/` or `docs/`. No finder harness: owner report, tvofi 2026-12-04, items (a) to (f). Evidence for (d): the replay harness committed on this ref at acd3d9156f, `dev/audit/harnesses/r11_owner_flow_meter_house.py`.

## Owning seams; two pull requests, serial

- **P1, items (a) to (c).** Owner `flow_meter.py`, where an interval's heat evidence comes from, plus `probe_install` for the capability bit. Callers only: `coordinator.py` (the `observe_water` call) and `config_flow.py`.
- **P2, items (d) and (f).** Owner `thermal_model.py`: `simulate_step` gains the emitter-node input. `flow_meter.py` reads the house meter. `coordinator.py`'s `_replay_step` and `_interval_measured_heat_kw` pass the value and compute nothing.

Serial order: R11-OUTSIDE-COP-SOURCE (both parts), then P1, then R11-OUTSIDE-HYBRID-SOURCE part 1, then P2. P2 lands after hybrid part 1 because that part owns the emitter-node law at the three valve sites (revise point 3).

## P1

**(a) Rank.** `read_heat_output_kw` ranks its sources in this order:
1. the heat counter (alone, per span, unchanged);
2. the thermal power entity (alone, unchanged);
3. the flow meter with both water probes (alone);
4. nothing.

The `cap.measured_power or cap.frequency` exclusion at `flow_meter.py:70-74` is deleted. `InstallCapability` gains a flow-heat bit, true when the flow key and both `CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY` and `CONF_HEAT_PUMP_RETURN_TEMP_ENTITY` are set and neither a counter nor a thermal entity is. `measured_heat` becomes counter or thermal entity or flow heat. The branch at `flow_meter.py:66` keys on `CONF_THERMAL_POWER_ENTITY` itself, not on `cap.measured_heat`; otherwise a flow-only install reads an unset entity (n1).

One learner span never mixes two sources: the configuration fixes the source, never a reading. A flow-heat cycle that reads `None` stays `None`; the caller never falls back to inference. A COP sensor (predecessor part 2) still answers COP evidence alone; flow heat then feeds `heat_kw`'s other readers.

**Installs whose behaviour moves (n2).** Every install with the flow key and both probes and no counter or thermal entity. Today that is only the subset without power or frequency, and it already reads flow heat. Through the widened `measured_heat`, all of them now get three changes:
- `replay_freeze` lifts `UNMETERED_POWER_FREEZE` (the sentence at `flow_meter.py:95` is rewritten);
- `_async_earn_heat_basis` re-anchors once;
- `cop_sample(None)` returns `None` (refused) instead of `False`.

The release-note line names this whole set. The null set is every install without that key triple.

**(b) Placement.** The flow meter sits in the heat-pump loop, on the same water as the heat pump's supply and return probes, upstream of any mixing valve and secondary source. On a plant with a DHW diverting valve there are two valid places, stated in the `const.py:1330` comment, `strings.json`, `translations/en.json` (`de.json`/`sv.json` by claims.py C112) and `docs/configuration.md`:
- **space side, after the diverter** (the heat-pump-to-buffer leg; recommended): it never sees hot water, and the heat-reading-sees-hot-water option is left off;
- **common leg, before the diverter**: it sees DHW cycles, and the option must be on. That option is `CONF_HEAT_METER_SEES_DHW`; its label widens to "the heat reading (meter or flow sensor) sees the hot-water circuit".

The options flow refuses a flow key without both probes (new error key). Today such a key is a silent no-op. `tests/golden/config_flow.json:1071` seeds the flow key together with both probes at `:1088-1089`, so the seed passes the rule; that fixture moves only by schema (n4).

**(c) Zero flow, low flow, and the diverter (revise point 1).** `thermal_output_kw` gains a metered-run argument, `True | False | None`. A pure helper in `flow_meter.py` resolves it from three inputs:
- the compressor's settled class, `running_signal.running_now(running_signal.signal_for(coord))`, already refreshed at `coordinator.py:6530` that cycle;
- this cycle's duty, `heat_energy.observed_duty(signals.mode.key, signals.mode_live)`: space, DHW, or `None` for a combined or unobserved mode;
- `heat_sees_dhw`.

The helper's rule: compressor stopped gives `False`. An unknown compressor gives `None`. A running compressor gives `True` when the meter sees DHW or the duty is space, and `None` for a DHW or unknown duty on a space-side meter.

`thermal_output_kw` then reads:

| metered run | flow below the new minimum (0.02 kg/s = 1.2 L/min) | flow at or above it |
|---|---|---|
| `True` | `None`, and the input problem flow-absent-while-running (pump fault, air lock, dead meter) | today's drop rule (drop ≤ 0 is `None`: defrost) |
| `False` | 0.0 | 0.0 |
| `None` | today's rule, unchanged | today's rule, unchanged |

A DHW run on a space-side meter therefore reads `None` with **no** input problem. The space leg carries none of the pump's heat then, so a 0.0 would enter the COP ratio as COP 0. It is a missing figure, not a fault.

A stopped compressor reads 0.0 at any circulation flow, so the idle reading no longer depends on the house pump (n3). Electric-element heat with the compressor off is excluded, by the same rule that keeps the element's draw out of the running signal (`running_signal.py` module docstring).

The `None` row keeps every install without a running signal byte-identical. That covers today's flow-only installs, which have no power and no frequency source and therefore no signal.

**Call site.** The `observe_water` call moves from `coordinator.py:6595` to just after `_observe_heat_energy` (`:6623`), so it reads this cycle's signals, not the previous cycle's. Nothing between the two lines reads `_flow_bias` or anything `observe_water` writes:
- `rooms.record` stores readings;
- `supply_hold.cycle_pass` reads `fault_hold`;
- `pump_arbiter.own` reads `signals.mode.key`.

## P2: the house-circuit meter (item d), measured

**Harness.** acd3d9156f: `PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r11_owner_flow_meter_house.py`. It replays the house fold (`fold_house_heat_loss` on `simulate_step`, residual on `learned_zone_temperature`) from the observed state, with the learner carrying its own slab as `_propagated_slab` does. The plant runs at 0 °C, 6 kW on/off hourly, 10 passes of 192 steps. Rows:
- **R2**: single-zone, 200 L buffer behind a manual valve.
- **R3**: the owner's topology, two-zone, 200 L buffer plus a 500 L wood tank behind a 4-way valve.

R1 (direct plant) is dropped: no heat enters between the two meters there. The emitter-node input is prototyped in the harness, not in production code. The replay runs once unforced to read the model's per-sub-step emitter heat. It runs again with each sub-step scaled by the metered mean over the modelled mean, split across circuits and both tanks in the model's proportions, with the store stepped by that draw.

Arms:
- `hp`: the heat-pump meter only, entering at the store;
- `house`: both meters;
- `house_only`: the house meter with the pump's heat inferred;
- `house_flat`: the metered mean applied flat to every sub-step (the alternative that lost).

Each figure is the converged `house_heat_loss_scale` bias, in %:

| perturbation | R2 hp → house | R3 hp → house | R3 house_only |
|---|---|---|---|
| P0 none (null) | 0.00 → 0.00 | 0.00 → 0.00 | +0.27 |
| PC true scale 1.3 (positive) | 0.00 → 0.00 | 0.00 → 0.00 | +0.27 |
| 0.2 kW unseen water-borne heat into the store | -0.65 → 0.00 | -1.76 → +0.37 | +0.64 |
| 1.0 kW of the same (R3: the wood fire) | -1.34 → 0.00 | **-9.08 → +0.57** | +0.63 |
| slab transfer ×1.2 | **-6.17 → 0.00** | +0.71 → **+3.28** | +3.57 |
| emitter design ΔT ×1.3 | **+12.03 → 0.00** | **+20.00 → 0.00** | +0.19 |

**Significance.** The threshold was stated in round 1: a realistic perturbation that moves the `hp` arm's scale by at least 5 %, which the house meter returns to within 1 %. It is met on R3 (wood fire -9.08, emitter ΔT +20.00) and on R2 (slab -6.17, emitter ΔT +12.03).

A second condition was added after the measurement. It is the stricter reading and is stated as post hoc: the house arm moves no row past 5 %. It is also met. R3's slab row worsens from +0.71 to +3.28. That model error sits downstream of the emitter node (slab to room), and fixing the emitter heat moves it into the loss scale. It is a recorded cost, under 5 %.

**Verdict: significant; P2 is designed.** Buffer state of charge and a separated wood-versus-buffer figure are refused as unmeasured: no learner consumes either today, and the buffer and wood probes already carry the stores.

**Shape.** `simulate_step` gains one keyword, the house circuit's measured heat in kW (default `None`: byte-identical). When given on a valved step, the step function runs its sub-step loop once to read its own emitter heat, through a per-step ledger attribute beside `_step_buffer_refused`. It runs again with every sub-step's emitter delivery scaled so the interval mean equals the metered kW. The stores are stepped with the scaled draw, which conserves energy.

On unvalved layouts the model has no node between store and emitters: the tank is a pass-through and the existing `measured_heat_kw` is already the emitter input. There the house meter is accepted and not read.

The options flow refuses the house meter on `TOPOLOGY_VALVE_UPPER_DIRECT_SLAB`, with its own error key: the meter after the valve sees one of two circuits. `TOPOLOGY_SLAB_SHUNT` is never selectable, so nothing refuses it. Only the scalar step takes the keyword. No plan or batch caller passes it, so batch parity holds at `None`.

`_interval_measured_heat_kw`'s sibling passes the value through `_replay_step` to the two interval learners (house scale, lower-floor ratio) and to `_propagated_slab`. The COP learner never reads it.

**Composition with R11-OUTSIDE-HYBRID-SOURCE (revise point 3).** The one owner of the emitter-node law is hybrid part 1, in `_single_valve_rates`, `_valve_two_zone_delivery` and the inlined batch branch. P2 adds no law. Where hybrid's D2 computes emitter heat q, P2 multiplies q by the metered-over-modelled factor at the point those functions return it.

At a step where both keywords are set, measured heat wins for q, and hybrid's store share f divides it: the store gives f times the metered q, and the source gives the rest.

A house meter after the valve sits downstream of both the store and the source, so its place is known. Hybrid D8's refusal of `Sample.METERED_SPACE_HEAT` ("the meter's place relative to the source is not known") does not hold for it. Admitting that sample is hybrid part 3's decision, carried below.

**(f) Probes: only the flow sensor is new.** The house supply and return slots are two new optional keys. The options flow pre-fills them through `suggested_value`, from entities already configured on the same water:

| plant | house supply pre-fill | house return pre-fill |
|---|---|---|
| valve | `CONF_VALVE_OUTLET_TEMP_ENTITY` | `CONF_FLOOR_RETURN_TEMP_ENTITY`, single-zone only (on two-zone it is the lower floor's slab return alone) |
| no valve, buffer | `CONF_BUFFER_TANK_TEMP_ENTITY` | none |
| direct | heat-pump supply probe | heat-pump return probe |

The user may override any pre-fill. No rule refuses one entity id in two slots today (`config_flow.py` has none), and P2 adds none.

The house flow key requires both house probe slots to be resolved (refused at save otherwise). The options flow warns only on a physically wrong pairing, with the non-blocking form `_dhw_legionella_warning` uses: a heat-pump-loop probe in a house slot while a valve or buffer separates the loops.

## Combination matrix

Null for every row: with the flow key and the house flow key unset, every install reads exactly today's figures, and the pre-filled house slots are suggestions, never stored.

| install | heat source read (P1) | COP learner | house learners | P2 |
|---|---|---|---|---|
| no flow, no thermal entity, no counter; any power or frequency | inference | inference | commanded | - |
| counter (any others) | counter span | counter span | counter span | house meter at the emitter node, store input unchanged |
| thermal entity (any flow) | entity | measured | measured | as above |
| flow, both probes, power or frequency | **flow (new)** | measured | measured | as above |
| flow, both probes, no electrical signal | flow (today) | refused, no power | measured; freeze lift, basis, `cop_sample` per n2 | as above |
| flow with one or no probe; or probes without flow | none; refused at save, a stored one reads `None` as today | inference | commanded | - |
| flow on the space side of a diverter | flow; DHW run reads `None`, no problem | space runs only | space | house meter never sees DHW |
| flow before the diverter (sees DHW) | flow; option on; `heat_energy.space_heat_kw` splits | DHW only if declared | space share | as above |
| no DHW tank | flow | measured | measured | as above |
| combi tank | flow, option on, DHW share by attribution | as declared | space share | house meter after the tank |
| direct, no buffer, no valve | flow equals emitter heat | measured | measured | redundant; accepted, not read |
| buffer, no valve | flow | measured | measured | accepted, not read (pass-through) |
| buffer and/or wood behind a valve (R2, R3) | flow, heat-pump loop | measured | measured, store input | emitter node, measured |
| valve upper, direct slab | as above | measured | measured | refused at save |
| hybrid source on | as above | measured | per hybrid D8 | measured q, divided by f |
| house meter alone (no heat-pump flow) | inference | inference | emitter node (R3 house_only, under 1 % except slab +3.57) | yes |
| house probes shared (valve outlet plus floor return) | as row | as row | identical to separate probes: same water | pre-filled |
| partly shared (one pre-fill kept, one new probe) | as row | as row | as above | pre-fill kept for one slot |
| separate (two new probes) | as row | as row | as above | user-entered |

Cross-checked against `dev/governance/dimensions/D12.md` methods 4 to 6. No row invents a store, valve or probe. An omitted optional entity leaves its dependents unused. The power, frequency and electrical-counter columns move only the COP learner's admission, never the heat source.

## Alternatives that lost

- **Metered mean applied flat to every sub-step** (`house_flat`). It fails its own null on R3 (+2.06 at P0): the error in the sub-step shape integrates in the unsensed slab.
- **House meter as `measured_heat_kw`.** That input enters at the store on valved layouts. It is kept only where the model has no node (unvalved).
- **Mode from the previous cycle's signals.** It reads a DHW-to-space edge one cycle late and raises the false fault on that cycle; moving the call costs nothing.
- **Gate on the compressor alone, ignoring duty.** It raises the false fault on every DHW run (revise point 1).
- **A new capability flag read at each site.** Six sites would gain a branch that `measured_heat` already carries.
- **House probes as three new entities.** Overruled by owner item (f).

## Sibling sites

- `git grep -n -e "read_heat_output_kw" -e "thermal_output_kw" -e "observe_water(" -e "CONF_FLOW_METER_ENTITY" -- custom_components`. All in: `flow_meter.py`, `coordinator.py:1006`, `:6595`, `config_flow.py:1700`, `const.py:120`, `:1332-1338`, `:1897`, `:1925`, `thermal_model.py:1539` and `:4115` (rank sentence).
- `git grep -n "measured_heat\b" -- custom_components`. Each reads the widened bit, and `accuracy.py`'s `cop_observability` now reads flow as observable. The changed set is n2.
- `git grep -n "simulate_step(" -- custom_components`. P2 is in `coordinator.py:1029` only. Out: `optimizer.py`, `away.py`, `sysid.py`, `diagnosis.py`, `topology.py` and the trajectory loops; none holds a measured interval.

## Evidence plan

- **Failing tests**, in `tests/features.py`, beside the `read_heat_output_kw` checks.
  - (a): a stub reader with power, flow 0.2 kg/s, supply 40 and return 35 reads the production `thermal_output_kw` value, where the base reads `None`. `probe_install` on that config has `measured_heat`.
  - (c): every cell of the guard table; a DHW duty on a space-side meter with flow 0 reads `None` and no problem, and with the option on it reads the problem; the observe call sits after the mode read.
  - n3: idle with flow 0.3 reads 0.0.
  - P2: one valved step with the keyword gives interval emitter heat equal to the metered kW, and the house fold on the harness's R3 emitter ΔT row converges within 1 %.
- **Harness**: acd3d9156f, run at both ends. The run is void unless the `house` arm reads P0 0.00 and PC 0.00 on every row (exit 2).
- **Null control**: `tests/env_drift.py --all` byte-identical on every value-bearing fixture. Only `tests/golden/config_flow.json` moves (new keys and error keys); it is claimed in `tests/golden/claimed_drift.txt`.
- **Mutation targets**: the deleted exclusion, the flow-heat conjunction, the `:66` key, the minimum-flow bound, each cell of the metered-run rule, the three-key save rule, P2's `None` branch, and the scale factor.

## Hot files, serial position, carries

Hot: `flow_meter.py`, `thermal_model.py` (`_single_valve_rates`, `_valve_two_zone_delivery`, the inlined batch branch, `simulate_step`), `coordinator.py`, `const.py`, `config_flow.py`, `strings.json`, `translations/en.json`, `docs/configuration.md`. Serial position as stated under the owning seams. Owed carry: hybrid D8's metered-space-heat refusal, below. Received: none.

## Notes for the fixer

- Pin the minimum-flow bound, both placements and the probe rule in `docs/configuration.md`. Carry: R11-OWNER-FLOW-METER-HEAT
- Release notes: a one-time re-learning on every install in n2's set. Carry: R11-OWNER-FLOW-METER-HEAT
- Re-measure every figure above at P2's own merge base, after hybrid part 1, with the harness rebased onto the production keyword. The scaled-shape construction is the claim; the numbers are snapshots. Carry: R11-OWNER-FLOW-METER-HEAT
- R11-OUTSIDE-HYBRID-SOURCE part 3: with a house meter configured after the valve, `Sample.METERED_SPACE_HEAT` has a known place downstream of the source. Re-decide D8's refusal for that case, measured. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Decisions routed

- decision: owner. The thermal power entity ranks above flow heat (default kept; it answers alone today).
- decision: owner. P2 trades R3's slab-transfer row (+0.71 → +3.28) for the emitter and wood rows (+20.00 and -9.08 → under 1 %). The default taken is to build.

Seat tokens: the harness reports none for this seat.
