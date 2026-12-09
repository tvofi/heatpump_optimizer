# R11-OWNER-FLOW-METER-HEAT-P2: the house-circuit meter at the emitter node, its probe slots, and sysid's heat input

Architect note (decision 0014) for part 2 of the approved design `design/r11-owner-flow-meter-heat` 2651b7376e (approved by `design-verdict/r11-owner-flow-meter-heat` 5d836fe014). Base: origin/main 2d1d24a48c. Both predecessors are merged into it: R11-OWNER-FLOW-METER-HEAT (#4108; `handoff/r11-owner-flow-meter-heat` 5be276d073 is an ancestor) and R11-OUTSIDE-HYBRID-SOURCE part 1 (#4106, merge c9ec8f16b5). This note keeps the approved design's items (d) and (f) and their alternatives, and records only what the base moved, the carries this group received, and the evidence. Paths are under `custom_components/heatpump_optimizer/` unless they start with `tests/`, `dev/` or `docs/`. No finder harness for (d) and (f): owner report, tvofi 2026-12-04. G4's evidence is the measurement below.

## What the base moved (revalidation of the approved note)

Hybrid part 1 moved the single-zone valve law from `thermal_model.py` into `valve_store.py`. `single_valve_rates` now returns `(q_emitted, dT_buf, refused, source_kw)`; `q_emitted` is the store's share plus the source's. The two-zone store law stays in `thermal_model._valve_two_zone_delivery`. The source split is in `valve_store.lift_delivery` → `two_zone_lift` → `series_lift`. The batch twins are `thermal_model._valve_two_zone_batch` and the single-zone call at `thermal_model.py:4609`. The approved composition still holds; only the sites moved. The harness at acd3d9156f patches the pre-move names `tm._single_valve_rates` and `tm._buffer_capacity`, so it raises `AttributeError` at this base.

**Port** (only the patch points change): `tm.single_valve_rates`; the wrapper unpacks and returns a fourth `source_kw` (0.0 when forced); `tm.buffer_capacity(p)`; `p.tank_room_temp`; `dt_hours = args[3]`. **Re-measured at 2d1d24a48c**: every `RESULT` line equals the approved table to the printed digit. R2 hp → house: U10 -1.34 → 0.00, SLAB -6.17 → 0.00, EDT +12.03 → 0.00. R3: U10 -9.08 → +0.57, SLAB +0.71 → +3.28, EDT +20.00 → 0.00, house_only P0 +0.27. The run exits 0: the house arm reads P0 0.00 and PC 0.00. Equality is the expected outcome, because the harness runs with no second source and the move preserves behaviour with the source off. The fixer re-runs it at their own merge base with the harness rebased onto the production keyword.

## Owning seams

- **(d)**: owner `thermal_model.py`. `simulate_step` gains the emitter-node keyword. The factor is applied inside the three law functions; `valve_store.py` is called and owns no new law. `flow_meter.py` reads the house meter. `coordinator.py` (`_replay_step`, and a sibling of `_interval_measured_heat_kw`) passes the value and computes nothing.
- **(f)**: owner `config_flow.py`, plus `flow_meter.py` for the three-key rule, which sits beside `needs_probes`.
- **(g)**, carry G4: owner `sysid.py`. The coordinator passes the interval's measured heat and computes nothing.

(g) is a separate concern on a separate seam: a different learner, reading the same P1 evidence. It is built as its own commits in this pull request, which is the brief's routing. It is never folded into (d)'s code.

## Shape

**(d) The emitter-node factor.** `single_valve_rates`, `_valve_two_zone_delivery` and `lift_delivery` each gain one keyword-only argument, an emitter-heat factor (default `1.0`). It multiplies each circuit's emitter kW at the curve before the store/source split and before the tank bound. Two things follow:
- the hybrid store share f still divides the scaled q;
- `_tank_bounded_draw` still caps the store.

So the store gives f times the metered q, and the source gives the rest (composition as approved). Multiplying by `1.0` is exact in IEEE arithmetic, so every caller that passes nothing is bit-identical. The batch twins take no factor, and batch parity holds at the default.

`simulate_step` gains a keyword for the house circuit's measured heat in kW, default `None`. On a valved step (single-zone, or two-zone not `TOPOLOGY_VALVE_UPPER_DIRECT_SLAB`), a value runs the sub-step loop once unforced. That run records each sub-step's emitter kW in a new per-step ledger attribute beside `_step_source_kw`. Then:
- k = metered ÷ mean modelled emitter kW;
- the state is restored, and the loop runs again with factor k.

The interval mean then equals the metered kW unless the tank bound binds. When it binds, the shortfall stays in the ledger and no store goes below its floor. Two cases leave the step unforced: modelled mean ≤ 0 with metered > 0 (factor 1.0, ledger flag set, nothing fabricated), and an unvalved layout (the keyword is accepted and not read).

**House reader.** `flow_meter.py` gains a reader beside `read_heat_output_kw`: flow × cp × (house supply − house return). Its outputs:
- `None` when any of the three keys is unset or stale (`const.INPUT_MAX_AGE_MINUTES` entries for the three new keys);
- 0.0 at a flow below `MIN_RUN_FLOW_KG_S`, because the circuit pump is off and the emitters receive nothing (it does not depend on the compressor);
- `None` at a drop ≤ 0 with flow (a cooling circuit, or swapped probes);
- `None` in a cooling mode.

The value never enters `read_heat_output_kw`, `InstallCapability.measured_heat`, `cop_sample` or the COP learner.

**Data flow.** `coordinator` reads the house heat of the interval and passes it through `_replay_step` (a new parameter after `measured_heat_kw`) to `simulate_step`, and through `_propagated_slab`. The two interval learners (house scale, lower-floor ratio) get it through those two calls. The pump's `measured_heat_kw` still enters at the store. On a valved step with both values set, the store is charged by the pump's measured heat and drawn by the house meter's.

**(f) Slots.** Three new optional keys: the house flow sensor and the house supply and return probes. They go on the metering page beside `CONF_FLOW_METER_ENTITY` (`config_flow.py:1710`). The pre-fill uses `suggested_value` (`config_flow.py:791`), per the approved (f) table:

| plant | house supply pre-fill | house return pre-fill |
|---|---|---|
| valve | `CONF_VALVE_OUTLET_TEMP_ENTITY` | `CONF_FLOOR_RETURN_TEMP_ENTITY`, single-zone only |
| no valve, buffer | `CONF_BUFFER_TANK_TEMP_ENTITY` | none |
| direct | `CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY` | `CONF_HEAT_PUMP_RETURN_TEMP_ENTITY` |

A suggestion is rendered and never written. A save with the house flow key unset drops both house probe values, so no stored config gains a key unless the user sets the house flow sensor. Hence **no release note for (f)**.

Refusals at save, each with its own new error key in `strings.json` and the three translations, as P1 did:
- house flow without both house probes;
- house flow on `TOPOLOGY_VALVE_UPPER_DIRECT_SLAB`.

Warning: a heat-pump-loop probe in a house slot while a valve or buffer separates the loops, using the non-blocking form of `_dhw_legionella_warning` (`config_flow.py:1081`).

**(g) sysid's heat input.** Today `SysIdSample.power_kw` is the commanded electric power times `compute_cop` (`sysid.py:2126`, `:2141`, with the COP passed at `coordinator.py:10827`). The new input works as follows:
- on an install with a heat-pump heat source (`probe_install(...).measured_heat`), the coordinator passes the closed interval's measured kW, `_interval_measured_heat_kw`;
- the identifier writes it over the previous sample's booked `power_kw`, the interval that kW covers (the class docstring at `sysid.py:449` states the one-cycle lag);
- a `None` reading leaves the estimate in place, sample by sample, and the source is fixed per install by P1's rank;
- the throttling branch of `_valve_drive` passes a measured q as `measured_heat_kw` instead of dividing it back by `compute_cop`.

The house meter is not a sysid input (see the matrix).

## Sibling sites (commands, at 2d1d24a48c)

- `git grep -n "measured_heat\b" -- custom_components` (carry 3). It lists readers in `accuracy.py` (`cop_observability`, `ScaleProbe.reset`, `MeasuredCop._admits`, `judge_ratio`, `release`), in `coordinator.py` (`_async_earn_heat_basis`, the COP fold at `:5295-5330`, the restore at `:5497`, `:7777`), and in `flow_meter.py:158`, `heat_energy.py:605-616` and `thermal_model.py:1340-1383`, `:1463`, `:1668`. The disposition is the same for every reader: **unchanged**, because P2 does not widen `measured_heat`. The house meter measures emitter heat, not the pump's output.
  - (g) reads the bit and writes nothing back.
  - Control: `MeasuredCop._admits` at both ends:
    - `{house flow, both house probes, power}`: True at base and head;
    - `{flow, both pump probes, power}` (P1's flip, already merged): False at base and head;
    - the one-probe twin: True at both ends.
- **Stored latch (carry 3, check B).** `ScaleProbe.from_dict` loads a stored `ASK_IGNORED` with `restore_due` set. On a measured-heat install, `release` calls `reset(True)` every cycle past the freeze gate, and `reset` drops `restore_due` by design (its docstring: "not measured heat"). `owed` stays `None` because the base is not stored, so the stored COP scale stays where it was saved until heat-reading folds walk it.
  - The fixer pins this reading with a test: a stored `does_not_follow` plus a `{flow, both probes, power}` config. It asserts the scale after load and the first folded heat cycle, at both ends.
  - P2 changes no `accuracy.py` line. Whether the configured scale should be restored instead is routed below as an owner decision.
- `git grep -n "simulate_step(" -- custom_components`. (d) passes the keyword only at `coordinator.py:1028`. (g) changes `sysid.py:302-307`. Out of scope, because none holds a metered interval: `optimizer.py`, `away.py`, `diagnosis.py`, `topology.py`, and the trajectory loops in `thermal_model.py`.
- `git grep -n -e "single_valve_rates(" -e "_valve_two_zone_delivery(" -e "lift_delivery(" -e "_valve_two_zone_batch(" -- custom_components`. Every scalar call keeps the default; the batch calls are untouched.
- `git grep -n "SysIdSample(\|\.power_kw =" -- custom_components/heatpump_optimizer/sysid.py`: the two booking sites, both covered by (g).
- D12 cells: `python3 tools/audit/enumerate.py d12-cells`. The rows below cover the flow, house, buffer, valve, external-heat, energy and heat-energy cells this change reaches.

## Combination matrix (null for every row: no house flow key and no pump heat source leaves today's figures)

| install | (d) emitter node | (f) slots | (g) sysid input |
|---|---|---|---|
| no keys (null) | today | nothing stored | commanded × COP, byte-identical |
| direct, no buffer, no valve | accepted, not read (pump heat is emitter heat) | pre-fill pump probes | measured if a pump source |
| buffer, no valve | accepted, not read (pass-through) | supply ← buffer probe, return user-entered | measured if a pump source |
| buffer behind a valve, single-zone (R2) | measured, scaled shape | valve outlet + floor return | measured; throttled branch passes it as `measured_heat_kw` |
| two-zone, buffer + wood behind a 4-way valve (R3) | measured; wood draw scaled in the model's proportion | valve outlet only (return user-entered) | as above |
| valve upper, direct slab | refused at save | refused | unchanged |
| hybrid source on | q scaled, store share f, source the rest | as valve | measured q; source excluded by `source_lifts` as today |
| house meter alone (no pump source) | measured (R3 house_only, under 1 % but slab +3.57) | as plant | **estimate** (the house meter is not sysid's input) |
| pump counter / thermal entity / flow + both probes | unchanged store input; house meter as rows above | as plant | **measured** at that rank |
| pump flow with one probe | unchanged | as plant | estimate |
| house flow, one or no house probe | `None`; refused at save | refused | unchanged |
| shared probes (both pre-fills kept) | identical figures to separate probes on the same water | stored only on save | - |
| partly shared (one pre-fill, one new probe) | as above | one suggestion kept | - |
| separate (two new probes) | as above | user-entered | - |
| DHW: none / diverter / combi / wood coil | the house meter is after the valve, on the space circuit, and never sees DHW | - | pump source per P1's `space_heat_kw` attribution |
| cooling circuit | reader `None` in a cooling mode or a negative drop | - | unchanged: (g) reads P1's source, whose rules already cover cooling |
| control surface: on/off, curve, frequency, power | not reached: the factor acts after the plant's delivery | - | power and frequency move only the estimate's input |
| zones one / two | rows R2 / R3 | return pre-fill single-zone only | as plant |

Perturbation for each reached row: dropping the house flow key, one house probe, the wood tank, the valve or the second zone moves its figures to the next row's. An omitted optional entity leaves its dependents unused. No row invents a store, probe or zone.

## G4 measured (the carry's "measure first")

Harness: `m5_sysid.py`'s `truth_series` and `fit` (`dev/audit/rounds/round11/D2/s3/m5_sysid.py`), noise-free. Every sample's `power_kw` is multiplied by 1/r, with r = true COP ÷ the modelled COP.
- Arms: booked (today) and measured (`power_kw` exact).
- Grid: s_true {0.8, 1.0, 1.25} × capacity {0.7, 1.4}.
- Command: `PYTHONPATH=tests/hastub:custom_components:tests:dev/audit/rounds/round11/D2/s3 python3 <file>`.

UA bias in %, worst across the grid:

| r | booked | measured |
|---|---|---|
| 1.00 (null) | 0.00 | 0.00 |
| 0.85 | +16.32 to +17.17 | 0.00 |
| 1.15 | -12.09 to -12.70 | 0.00 |

The finding reproduces: UA bias tracks the COP error almost one for one. `compute_cop` carries the learned `cop_scale`, so on a converged install r is the COP law's shape error at the experiment's operating point, not its level. That is why the fix reads measured heat rather than relying on the scale. The fixer commits this harness as r11_owner_flow_meter_sysid.py under dev/audit/harnesses and runs it at both ends through the production path. It exits 2 unless r = 1 reads 0.00 on both arms and the booked arm moves at least 1 % at r = 1.15.

## Evidence plan

- **Null first**: `tests/env_drift.py --all` byte-identical on every value-bearing fixture. Only `tests/golden/config_flow.json` moves (new keys and error keys), claimed in `tests/golden/claimed_drift.txt`.
- **Failing tests**, in `tests/features.py` beside the P1 `read_heat_output_kw` checks:
  - (d) one valved step with the keyword gives an interval emitter mean equal to the metered kW. With a second source on, the store share equals f times that mean. The house fold on R3's emitter ΔT row converges within 1 %.
  - (d) the unvalved layout reads exactly as without the keyword; the modelled-zero step sets the flag and is unforced.
  - The reader's four outputs.
  - (f) the three save rules, each pre-fill row, and suggestion-not-stored: save with the house flow unset leaves the config's key set unchanged.
  - (g) an identifier given the measured interval kW books it over the estimate. With `None` it books the estimate. The throttled `_valve_drive` passes `measured_heat_kw`.
  - Carry 3: the `_admits` triple and the latch reading.
- **Harnesses**: the ported acd3d9156f harness and the G4 harness, each run at both ends.
- **Mutation targets**:
  - the factor's default and its multiplication at each of the three law sites;
  - k's division and the restore before the second pass;
  - the modelled-zero branch;
  - the unvalved not-read branch;
  - the reader's bound and drop rule;
  - each save rule;
  - the suggestion-only write;
  - (g)'s overwrite and its `None` branch;
  - the `_valve_drive` keyword.

## Hot files, serial position, carries

Hot files:
- `thermal_model.py`: `simulate_step`, `_simulate_step_single`, `_simulate_step_two_zone`, `_valve_two_zone_delivery`;
- `valve_store.py`: `single_valve_rates`, `lift_delivery`;
- `flow_meter.py`, `coordinator.py`, `sysid.py`, `config_flow.py`, `const.py`, `strings.json`, `translations/en.json`, `translations/de.json`, `translations/sv.json`, `docs/configuration.md`.

Serial position: after both predecessors, which are merged. This part starts from main. A later edit to `valve_store.py` by hybrid parts 2 and 3 rebases onto the factor argument.

Received: carries 0 to 3 (items 1cd00b95; G4; carry 3).

Owed carries:
- the approved note's D8 re-decision stands. Carry: R11-OUTSIDE-HYBRID-SOURCE
- release note: P1's re-anchor line only; P2 stores nothing by pre-fill. Carry: R11-OWNER-FLOW-METER-HEAT-P2

## Alternatives that lost

- **Scale at the caller after the law returns.** The step would have to re-derive `dT_buf`, the clamp and the tank bound, creating a second owner of the store law beside `valve_store.py`.
- **The harness's wrapper shape** (replace q, rebuild `dT_buf`). It bypasses `_tank_bounded_draw` and the hybrid split.
- **The house meter as a sysid input.** On unvalved layouts it equals the pump's heat already read. On valved layouts it would need the emitter keyword in `_valve_drive`, and G4's finding names pump heat only.
- **Widening `measured_heat` with the house meter.** The COP learner would read emitter heat as the pump's output, and carry 3's readers would move with no measured reason.

## Decisions routed

- decision: owner. A stored `does_not_follow` latch on a newly measured-heat install keeps the stored COP scale until heat folds walk it (the reading above). The default kept is today's `ScaleProbe.reset` rule; the alternative restores the configured scale on that reset.

Seat tokens: the harness reports none for this seat.
