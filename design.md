# R11-OWNER-FLOW-METER-HEAT: flow-derived heat as measured heat, its placement and guard, and a house-circuit meter

Architect note (decision 0014). Base: origin/main f213fba0a2. Predecessor R11-OUTSIDE-COP-SOURCE: PR #4013 code head 57207e9994 is its part 1 (the performance map) and does not touch `custom_components/heatpump_optimizer/flow_meter.py`; its part 2 (the observed-COP sensor), approved at `design/r11-outside-cop-source` 37fdcb7a13 and not yet built, owns `cop_evidence`, `InstallCapability`'s COP-sensor fields and a span accumulator on `flow_lift.FlowCurveBias`. This note composes with that approved shape; re-read both merged diffs before the fixer dispatches (designer.md step 9). Paths are under `custom_components/heatpump_optimizer/` unless they start with `tests/`, `dev/` or `docs/`. No finder harness: owner report (tvofi, 2026-12-04: heat pump to buffer tank, wood tank, 4-way mixing valve, circulation pump to the house; "investigate whether adding an optional sensor after the mixing valve will help the model, and design that implementation as well if it would be a significant improvement"; "account for al possible combination of setups"). Evidence: the synthetic fixtures and the measurement under (d).

## Owning seams, and the cut: two pull requests

- **P1, items (a)-(c).** Owner `flow_meter.py` (where an interval's heat evidence comes from), plus `probe_install` in `thermal_model.py` for the capability bit. `coordinator.py` (`_update_current_state`'s `observe_water` call) and `config_flow.py` only call.
- **P2, item (d).** Owner `thermal_model.py` (`ThermalModel.simulate_step` gains the house-side heat input). `flow_meter.py` reads the meter; `coordinator.py` `_interval_measured_heat_kw` passes it and computes nothing.

P2 is after P1; they share `const.py` and the strings only.

## Shape, P1

**(a) Rank.** `read_heat_output_kw` becomes: heat counter (alone, per span, `None` per cycle, unchanged) > thermal power entity (alone, unchanged) > **flow meter with both water probes** (alone) > nothing (`None`: the caller's commanded inference, unchanged). The `cap.measured_power or cap.frequency` exclusion is deleted: a power or frequency signal is the electrical side of the ratio, not a heat source, so it never outranks a heat measurement. `InstallCapability` gains `flow_heat: bool` = flow key and `CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY` and `CONF_HEAT_PUMP_RETURN_TEMP_ENTITY` all set, no counter, no thermal entity. `measured_heat` becomes `counter or thermal entity or flow_heat`; `heat_estimated` stays `False` for `flow_heat` (computed from a meter); `heat_sees_dhw` keeps its one option (`CONF_HEAT_METER_SEES_DHW`), whose label widens to "the heat reading (meter or flow sensor) sees the hot-water circuit". So `cop_measured`, `cop_sample`, `replay_freeze`'s lift, `_async_earn_heat_basis` and `MeasuredCop`'s admission all read the flow heat through the existing bit, with no new branch. One learner span never mixes two sources, because each install has exactly one ranked source by configuration, never by reading: a `flow_heat` cycle whose flow reads `None` is `None` (refused, `cop_sample` returns `None`), never the inference. Composition with the predecessor's part 2: a COP sensor still answers alone for COP evidence; the flow heat then feeds `heat_kw`'s other uses (replay, basis, flow bias), as a thermal entity does there.

**(b) Placement.** The flow meter sits in the heat-pump-to-buffer loop (direct plant: the heat-pump-to-emitter loop), on the same water as the heat pump's supply and return probes, upstream of any mixing valve and of any secondary source. Stated in the `CONF_FLOW_METER_ENTITY` comment (`const.py:1330`), `strings.json` and `translations/en.json` (`flow_meter_entity` label and description; `de.json`/`sv.json` by claims.py C112), and the `docs/configuration.md` rows for the water flow sensor, the thermal power meter and the heat energy meter (the rank above replaces "used only while there is no power or frequency signal"). The options flow refuses a flow key without both probes (error key `flow_meter_needs_probes`): today such a key is a silent no-op.

**(c) Zero and low flow.** `thermal_output_kw(flow, supply, return, running)` gains `running: bool | None`, the caller's `running_signal.running_now` (passed in: `flow_meter` stays free of Home Assistant imports). Below `FLOW_MIN_KG_S` (new, `const.py`, 0.02 kg/s = 1.2 L/min, under the smallest heat-pump nominal flow by an order of magnitude): `running is False` reads **0.0 kW** (pump off: a true zero); `running is True` reads `None` with the input problem `flow_absent_while_running` (pump fault, air lock or dead meter: a configured source refused, never a zero folded into COP or the replay); `running is None` (no signal) reads `None`. At or above the bound, the drop rule is unchanged. `observe_water` takes `running` and passes it through; `coordinator.py:6595` passes this pump's `running_now`.

## Shape, P2 (item d): the house-circuit meter

`CONF_HOUSE_FLOW_METER_ENTITY`, `CONF_HOUSE_SUPPLY_TEMP_ENTITY`, `CONF_HOUSE_RETURN_TEMP_ENTITY` (new, optional, all three or none, refused at save otherwise; `meters` group): the circuit feeding the emitters, after any mixing valve and secondary source, before no DHW branch. `flow_meter.read_house_heat_kw(reader, config, running)` reuses `thermal_output_kw` with the circulation pump's switch (`CONF_SPACE_PUMP_ENTITY`) as `running` where set, else `None`. `simulate_step` gains a house-side measured heat keyword: when given, it is the heat the emitters deliver to the zones, replacing the valve law, `wood_share` and the buffer's emitter draw for that one step; the buffer and wood stores are stepped with that draw, so energy stays conserved. Default `None`: byte-identical. `_interval_measured_heat_kw` passes it to the two interval learners (house heat-loss scale, lower-floor ratio) only; the COP learner never reads it (it is not the heat pump's heat), and no plan call passes it.

**Why: the measurement.** Harness: a replay of the production fold (`fabric_learning.fold_house_heat_loss` on `ThermalModel.simulate_step`), 192 steps of 15 min at 0 °C, 2 kW on/off every hour, 10 passes, the learner carrying its own slab estimate as the coordinator does; rows R1 direct (`tests/profiles.py` `house`, no buffer), R2 buffer 200 L, R3 buffer + wood tank 500 L + manual valve. Converged `house_heat_loss_scale` bias, heat-pump-loop meter → house meter:

| perturbation | R1 | R2 | R3 |
|---|---|---|---|
| P0 none (null control) | 0.00 → 0.00 | 0.00 → 0.00 | 0.00 → 0.00 |
| PC truth scale 1.3 (positive control) | +30.00 → +30.00 | +30.00 → +30.00 | +30.00 → +30.00 |
| 0.2 kW water-borne heat the model does not see | -6.25 → 0.00 | -6.25 → 0.00 | -0.50 → 0.00 |
| 1.0 kW of the same | -29.23 → 0.00 | -29.23 → 0.00 | 0.00 → 0.00 |
| slab transfer +20 % | -0.40 | -0.40 | **-8.71** |
| emitter design ΔT ×1.3 | 0.00 | 0.00 | **+10.72** |

(The house-meter arm on R1/R2 feeds the existing measured-heat input; on R3 that input enters at the buffer, so the last two rows on R3 are what the new emitter-node input exists to remove, and P2's own harness must show it.) **Significant** = a realistic perturbation moves the converged scale by at least 5 % with every heat-pump-side source in place, and the house meter returns it within 1 %. Met: unseen water-borne heat on R1/R2 (6.25 % at 0.2 kW) and the emitter law on the valve row (8.71 %, 10.72 %); the heat-pump-loop meter moves none of them. Wood-versus-buffer separation and buffer state of charge: refused as unmeasured; the buffer probe already carries the store (R3's 0.2 kW row reads -0.50), and no learner consumes a separated wood figure today.

## Combination matrix (heat source read; learners; null)

| install | P1 heat source | COP learner | house learners | P2 |
|---|---|---|---|---|
| no flow, no thermal, no counter (any power/frequency) | none | inference | commanded | absent |
| counter (any others) | counter span | counter span | counter span | house meter outranks for house learners |
| thermal entity (any flow) | thermal entity | measured | measured | as above |
| flow + both probes, power or frequency | **flow (new)** | measured | measured | as above |
| flow + both probes, no electrical signal | flow (today) | no power: refused as today | measured | as above |
| flow, one or no probe | none; refused at save | inference | commanded | - |
| flow sees DHW (meter ahead of diverter) | flow, `heat_sees_dhw` declares it; `heat_energy.space_heat_kw` splits | DHW only if declared | space share | house meter never sees DHW |
| direct (no buffer), valve absent | flow = house circuit | measured | measured | redundant; allowed |
| buffer and/or wood and/or valve | flow (heat-pump loop) | measured | measured | house meter at emitter node |
| combi tank | flow, DHW share by attribution | as declared | space share | house meter after the tank |
| house meter alone (no heat-pump flow) | none | inference | house meter | yes |

Null control for every row: an install with none of the new or newly-read keys (`CONF_FLOW_METER_ENTITY` unset, the three house keys unset) reads exactly what it reads today. Cross-checked against `dev/governance/dimensions/D12.md` methods 4-6: no row invents a store, valve or sensor; an omitted optional entity leaves its dependents unused.

## Alternatives, and why each lost

- **Flow heat as a fourth source mixed per cycle with the inference** (fill gaps): lost; breaks `flow_meter.py`'s one-source invariant and the `cop_sample` refusal contract.
- **A new capability flag beside `measured_heat` read at each site**: lost; six call sites gain a branch where `measured_heat` already carries the meaning.
- **Reading compressor state inside `flow_meter`**: lost; `running_signal.py` imports Home Assistant, and the module is unit-tested free of it.
- **House meter as `measured_heat_kw`**: lost on every valve or buffer install (the table's R3 rows): that input enters at the buffer.
- **Reusing `CONF_VALVE_OUTLET_TEMP_ENTITY` and `CONF_FLOOR_RETURN_TEMP_ENTITY` as house probes**: lost; the first is the wood displacement estimator's, absent on a valve-less plant, the second is the lower floor's slab return in two-zone.

## Sibling sites (enumerated)

`grep -rn "read_heat_output_kw\|heat_output_kw\|thermal_output_kw\|observe_water\|CONF_FLOW_METER_ENTITY" custom_components --include=*.py`: `flow_meter.py` (all), `coordinator.py:1014`, `:5232`, `:5263`, `:6595`, `:7837`, `payload.py:898`, `sensor.py:686`, `thermal_model.py:4115` (docstring: rank sentence updated), `config_flow.py:1700`, `const.py:120`, `:1330-1338`: covered. `grep -rn "measured_heat\b" custom_components --include=*.py`: each reads the widened bit; `_async_earn_heat_basis` re-anchors once on the first flow replay of a power-metered install (the documented basis change; release note).

## Evidence plan

- **Failing tests, `tests/features.py`** beside the `read_heat_output_kw` checks at `tests/features.py:83790`: (a) a stub reader with power, flow 0.2 kg/s, supply 40, return 35 reads `thermal_output_kw(0.2, 40, 35, True)` (production call), `None` at base; (c) flow 0.0: running `True` → `None` and the `flow_absent_while_running` problem, running `False` → 0.0, `None` → `None`; base reads 0.0 for all three; `probe_install` on the same config has `measured_heat` true. P2: a single replay step with the house keyword equals the step with the valve law replaced, and the house scale fold on the R3 rows above returns within 1 %.
- **Harness**: the replay above, committed under `dev/audit/harnesses/` as P2's, run at both ends; prints `RESULT` per row and perturbation; the null (P0) and positive (PC) controls must read 0.00 and +30.00 or the run is void.
- **Null control**: `tests/env_drift.py --all` byte-identical on every value-bearing fixture (`coord_*` list the flow key as an input slot, unconfigured); only `tests/golden/config_flow.json` moves (new keys, an error key), re-recorded and claimed in `tests/golden/claimed_drift.txt`.
- **Mutation targets**: the deleted exclusion (restoring it must fail (a)), `flow_heat`'s three-key conjunction, `FLOW_MIN_KG_S`'s bound, each `running` branch, the three-key save rule, and P2's `None` default branch in `simulate_step`.

## Hot files, serial position, carries

Hot: `flow_meter.py`, `thermal_model.py`, `coordinator.py`, `const.py`, `config_flow.py`, `strings.json`, `translations/en.json`. Serial: after both pull requests of R11-OUTSIDE-COP-SOURCE (its part 2 edits `InstallCapability` and `flow_meter.py`). Owed carries: none received; none owed.

## Notes for the fixer

- Pin `FLOW_MIN_KG_S` and the probe rule in `docs/configuration.md`, with the placement sentence of (b). Carry: R11-OWNER-FLOW-METER-HEAT
- `_async_earn_heat_basis` voids the commanded-basis evidence on the first flow replay: state it in the release notes as a one-time re-learning on installs with power and flow. Carry: R11-OWNER-FLOW-METER-HEAT
- The house-meter step keyword must be exercised in both zone steps and the batch twin, or batch/scalar parity breaks. Carry: R11-OWNER-FLOW-METER-HEAT

## Decisions routed

- decision: owner. Flow-derived heat ranks below a thermal power entity. Default taken: the entity first (it already answers alone today; reversing it would move a configured install).
- decision: owner. P2's harness on the valve row is a prediction until P2's emitter input exists; if it does not return the scale within 1 % there, P2 stops and reports.
