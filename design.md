# R11-OWNER-FLOW-METER-HEAT-P2: the house-circuit meter at the emitter node, its probe slots, and sysid's heat input

Architect note (decision 0014) for part 2 of the approved design `design/r11-owner-flow-meter-heat` 2651b7376e (approved by `design-verdict/r11-owner-flow-meter-heat` 5d836fe014). **Revision 2**, answering `design-verdict/r11-owner-flow-meter-heat-p2` d7e2a83eb8 (revise 186a6afae3, class-open, four points and four notes; each is answered in the section it changes and indexed under "Answers to d7e2a83eb8").

Base: origin/main fadeb8cda1. Production at fadeb8cda1 equals 2d1d24a48c, the previous revision's base: `git diff --stat 2d1d24a48c fadeb8cda1 -- custom_components` lists only `manifest.json` and the card's version line, so every site and figure below carries. Both predecessors are merged into it: R11-OWNER-FLOW-METER-HEAT (#4108; `handoff/r11-owner-flow-meter-heat` 5be276d073 is an ancestor) and R11-OUTSIDE-HYBRID-SOURCE part 1 (#4106, merge c9ec8f16b5). Paths are under `custom_components/heatpump_optimizer/` unless they start with `tests/`, `dev/`, `tools/` or `docs/`. No finder harness for (d) and (f): owner report, tvofi 2026-12-04. G4's evidence is the measurement below.

## What the base moved (revalidation of the approved note)

Hybrid part 1 moved the single-zone valve law from `thermal_model.py` into `valve_store.py`. `single_valve_rates` now returns `(q_emitted, dT_buf, refused, source_kw)`; `q_emitted` is the store's share plus the source's. The two-zone store law stays in `thermal_model._valve_two_zone_delivery`. The source split is in `valve_store.lift_delivery` → `two_zone_lift` → `series_lift`. The batch twins are `thermal_model._valve_two_zone_batch` and the single-zone batch call in the trajectory loop. The approved composition still holds; only the sites moved. The harness at acd3d9156f patches the pre-move names `tm._single_valve_rates` and `tm._buffer_capacity`, so it raises `AttributeError` at this base.

**Port** (only the patch points change): `tm.single_valve_rates`; the wrapper unpacks and returns a fourth `source_kw` (0.0 when forced); `tm.buffer_capacity(p)`; `p.tank_room_temp`; `dt_hours = args[3]`. **Re-measured at 2d1d24a48c** (production-identical to fadeb8cda1): every `RESULT` line equals the approved table to the printed digit. R2 hp → house: U10 -1.34 → 0.00, SLAB -6.17 → 0.00, EDT +12.03 → 0.00. R3: U10 -9.08 → +0.57, SLAB +0.71 → +3.28, EDT +20.00 → 0.00, house_only P0 +0.27. The run exits 0: the house arm reads P0 0.00 and PC 0.00. The fixer re-runs it at their own merge base with the harness rebased onto the production keyword, and re-states each figure.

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

**Where the factor sits, per circuit (point 1, note dr-double).**
- Single zone: one circuit, `ua × (min(T_buf, flow_set) − T_slab)` with `ua = valve_ua(p)` (`valve_store.py:102-160`). The factor multiplies `drawn` before `_tank_bounded_draw`, and, with a source on, the circuit kW handed to `series_lift`. The emitter type does not enter this expression: a floor or a radiator install differs only in the emitter store's mass and transfer that `presets.py` derives (`presets.py:227-238`), so k is applied identically and only the zone's response to it differs.
- Two zones, store law: `q_rad_from_buf` and `q_floor_from_buf` (`thermal_model.py:2270`, UAs split by `radiator_power_fraction`) are each multiplied by k before `drawn` is summed. The circuit split stays the modelled proportion, and the bound's common `scale` and the wood/hp split (`wood_share`) act on the scaled draw.
- Two zones, source on: `lift_delivery` passes the factor to `two_zone_lift`, which multiplies each circuit kW in the list it hands `series_lift`. In `lift_delivery`'s no-source branch the `delivery` tuple is returned as given, already scaled by `_valve_two_zone_delivery`; the factor is never applied there a second time. One application per path: k, never k².

`simulate_step` gains a keyword for the house circuit's measured heat in kW, default `None`. On a valved step (single-zone, or two-zone not `TOPOLOGY_VALVE_UPPER_DIRECT_SLAB`), a value runs the sub-step loop once unforced. That run records each sub-step's emitter kW in a new per-step ledger attribute beside `_step_source_kw`. Then:
- k = metered ÷ mean modelled emitter kW;
- the state is restored, and the loop runs again with factor k.

The interval mean then equals the metered kW unless the tank bound binds. When it binds, the shortfall (metered less the delivered mean) stays in the ledger and no store goes below its floor. Two cases leave the step unforced: modelled mean ≤ 0 with metered > 0 (factor 1.0, ledger flag set, nothing fabricated), and an unvalved layout (the keyword is accepted and not read).

**Subdivided steps (note dr-nsub; amendment 1).** Amendment 1 answers the fixer's stop at `handoff-wip/r11-owner-flow-meter-heat-p2` 9ef39e8f35 (BLOCKED.md) under the orchestrator's option (a), mandate 6893738184. Base 8ce7daeccd; production there equals fadeb8cda1 (`git diff --stat fadeb8cda1 8ce7daeccd -- custom_components` is empty), so every other section carries unchanged. The probe below was re-run on the fixer's WIP 1fa1ae77f9 (base 11409a606b, an ancestor of 8ce7daeccd) and reproduces BLOCKED.md's table to the printed digit.

*Why one corrective pass is not enough.* The approved bound (|k − 1| × ua × dt_hours ÷ (2 × C_zone)) counted only the zone store. A valved step on a small tank is subdivided by the tank's own stability ratio (n_sub 26 at 10 L, 8 at 35 L, 3 at 100 L, 1 at 300 L), and the tank's sub-step feedback is first order: with k < 1 the tank keeps the heat not drawn, warms, and later sub-steps draw more through min(T_buf, flow_set). Measured single-pass error: +75.6 % at 10 L and +12.2 % at 35 L (k = 0.5), against a stated 0.6-1.5 %.

*What iterates.* Only the scalar k of the one metered step. Pass 0 runs the sub-step loop unforced from the opening state and books the modelled emitter mean m₀; k₁ = metered ÷ m₀ (today's second pass). Each forced pass i restores the opening state, runs the whole sub-step loop with k_i constant across its sub-steps, and books its delivered mean d_i; the next factor is k_{i+1} = k_i × metered ÷ d_i. The map converges where the delivered mean is monotone in k and the tank bound does not bind: every k < 1 row and every 100 L and 300 L row in the table.

*Stop rule.* Stop at the first forced pass with |d_i ÷ metered − 1| ≤ 1e-4, or after the third corrective pass (forced passes k₁ … k₄), whichever is first; also stop if d_i ≤ 0 (no division). The cap is the probe's: by the third correction every row that converges sits within 0.0019 (10 L, k 0.8, the slowest: +0.2403, +0.2286, +0.1518, +0.0019); the rows still outside are the k > 1 small-tank rows, which wander without trend across passes (10 L k 1.5: −0.3264, −0.3325, −0.3128, −0.3325), so a fourth correction buys nothing measured. Passes used under this rule: 300 L 2 (n_sub 1 converges on k₁, as approved); 100 L 3-4; 35 L k < 1 4; 10 L k 0.5 4; the rest 5.

*What the step publishes.* Always the last pass run: its end state, its delivered mean, k_last. The ledger's shortfall is metered less that pass's delivered mean, so the ledger and the published state describe the same pass. A new ledger flag beside the unforced flag, "not converged", is set when the cap is hit with the error above tolerance; on the k > 1 small-tank rows that is the tank-bound case the buffer-small row expects (shortfall > 0, no store below its floor, because `_tank_bounded_draw` caps every pass). k is not clamped: a large k on a tank-bound step only asks for heat the bound refuses. At n_sub == 1 pass k₁ reads the same temperatures as pass 0, so the mean equals metered exactly unless bounded; that equality stays pinned with `==`, and the iteration never runs there.

*Measured (iter column, ≤ 3 corrections; probe at the end of BLOCKED.md, command `PYTHONPATH=tests/hastub:custom_components python3 nsub_probe.py`):*

| buffer | n_sub | k 0.5 | k 0.8 | k 1.2 | k 1.5 |
|---|---|---|---|---|---|
| 10 L | 26 | +0.0000 | +0.0019 | −0.1581 tank-bound | −0.3325 tank-bound |
| 35 L | 8 | +0.0000 | +0.0000 | −0.1455 tank-bound | −0.3279 tank-bound |
| 100 L | 3 | +0.0000 | +0.0000 | −0.0000 | −0.0000 |
| 300 L (null) | 1 | +0.0000 | +0.0000 | +0.0000 | +0.0000 |

*Cost.* Sub-step loops per metered valved step: 1 on main, 2 in the approved note, at most 5 now (pass 0 plus four forced); the worst-case multiplier is 5× main's step and 2.5× the approved note's. Measured on the 10 L, k 0.8 cell (5 passes, n_sub 26, the table's worst) with the probe extended by a `perf_counter` loop over 2000 unforced steps: 345 µs a pass on this container, so about 1.7 ms per metered interval. The passes run only where the house keyword is set: `_replay_step` via `_replay_interval` (one step per closed interval, in the process worker) and `_propagated_slab`, the two interval learners' replays. The planning solve never passes the keyword (`optimizer.py`, `away.py`, `diagnosis.py`, `topology.py` and the trajectory loops are out of scope, as listed under sibling sites), so it runs one pass exactly as today. The fixer commits the extended probe under `dev/audit/harnesses/` as the cost and error harness, and states the per-pass time at both ends.

**House reader (point 3).** `flow_meter.py` gains a reader beside `read_heat_output_kw`: flow × cp × (house supply − house return). The flow goes through the reader call P1 uses, `read_flow_kg_s` (`inputs.py:1336`), which normalises the entity's unit through `normalize_flow_kg_s` and `const.FLOW_UNIT_TO_KG_S` (`const.py:232`); an unlisted unit is no reading (`unknown_unit`), never a guess. Its outputs:
- `None` when any of the three keys is unset or stale (`const.INPUT_MAX_AGE_MINUTES` entries for the three new keys), or the flow unit is unlisted;
- 0.0 at a flow below `MIN_RUN_FLOW_KG_S`, because the circuit pump is off and the emitters receive nothing (it does not depend on the compressor);
- `None` at a drop ≤ 0 with flow (a cooling circuit, or swapped probes);
- `None` in a cooling mode.

The value never enters `read_heat_output_kw`, `InstallCapability.measured_heat`, `cop_sample` or the COP learner.

**Data flow.** `coordinator` reads the house heat of the interval and passes it through `_replay_step` (a new parameter after `measured_heat_kw`) to `simulate_step`, and through `_propagated_slab`. The two interval learners (house scale, lower-floor ratio) get it through those two calls. The pump's `measured_heat_kw` still enters at the store. On a valved step with both values set, the store is charged by the pump's measured heat and drawn by the house meter's. `_replay_step` passes no `external_heat_kw` (`coordinator.py:1016-1042`) and P2 adds none.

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

**(g) sysid's heat input.** Today `SysIdSample.power_kw` is the commanded electric power times `compute_cop` (`sysid.py:2126`, `:2141`). The new input:
- on an install with a heat-pump heat source (`probe_install(...).measured_heat`), the coordinator passes the closed interval's measured kW, `_interval_measured_heat_kw`, with the interval's start time;
- **the lag (note dr-lagcite)**: the class docstring states a step sample "books the heat COMMANDED for the interval that begins at" its time (`sysid.py:456-457`), and the fit regresses `previous.power_kw` against the rate from that sample to the next (`sysid.py:2282`, `previous.power_kw`). So the measured kW of the interval just closed is written over the `power_kw` of the sample whose time equals the interval's start. Where no sample has that time (cadence mismatch, a relax sample, a restart), nothing is written. A test pins the pairing: the overwritten sample is the one the fit pairs with that interval's rate;
- **provenance per sample (note dr-provenance)**: `SysIdSample` gains a boolean field, default false, set true only by that overwrite. A `None` reading leaves the estimate and the flag false, sample by sample; the source is fixed per install by P1's rank;
- the throttling branch of `_valve_drive` (`sysid.py:302-307`) reads the flag per sample: a flagged sample passes its `power_kw` as `measured_heat_kw`; an unflagged one keeps today's division by `compute_cop`. A mixed series (part of an experiment read `None`) is booked sample by sample, and an install with no source has every flag false and runs today's path byte for byte.

The house meter is not a sysid input (see the matrix).

## Sibling sites (commands, at fadeb8cda1)

- `git grep -n "measured_heat\b" -- custom_components` (carry 3). It lists readers in `accuracy.py` (`cop_observability`, `ScaleProbe.reset`, `MeasuredCop._admits`, `judge_ratio`, `release`), in `coordinator.py` (`_async_earn_heat_basis`, the COP fold, the restore), and in `flow_meter.py`, `heat_energy.py` and `thermal_model.py`. The disposition is the same for every reader: **unchanged**, because P2 does not widen `measured_heat`. The house meter measures emitter heat, not the pump's output.
  - (g) reads the bit and writes nothing back.
  - Control: `MeasuredCop._admits` at both ends:
    - `{house flow, both house probes, power}`: True at base and head;
    - `{flow, both pump probes, power}` (P1's flip, already merged): False at base and head;
    - the one-probe twin: True at both ends.
- **Stored latch (carry 3, check B).** `ScaleProbe.from_dict` loads a stored `ASK_IGNORED` with `restore_due` set. On a measured-heat install, `release` calls `reset(True)` every cycle past the freeze gate, and `reset` drops `restore_due` by design (its docstring: "not measured heat"). `owed` stays `None` because the base is not stored, so the stored COP scale stays where it was saved until heat-reading folds walk it.
  - The fixer pins this reading with a test: a stored `does_not_follow` plus a `{flow, both probes, power}` config. It asserts the scale after load and the first folded heat cycle, at both ends.
  - P2 changes no `accuracy.py` line. Whether the configured scale should be restored instead is routed below as an owner decision.
- `git grep -n "simulate_step(" -- custom_components`. (d) passes the keyword only in `_replay_step`. (g) changes `sysid.py:302-307`. Out of scope, because none holds a metered interval: `optimizer.py`, `away.py`, `diagnosis.py`, `topology.py`, and the trajectory loops in `thermal_model.py`.
- `git grep -n -e "single_valve_rates(" -e "_valve_two_zone_delivery(" -e "lift_delivery(" -e "two_zone_lift(" -e "_valve_two_zone_batch(" -- custom_components`. Every scalar call keeps the default; the batch calls are untouched; `two_zone_lift` takes the factor from `lift_delivery` only.
- `git grep -n "SysIdSample(\|\.power_kw =" -- custom_components/heatpump_optimizer/sysid.py`: the two booking sites, both covered by (g).
- D12 cells: `python3 tools/audit/enumerate.py d12-cells`. Reached and enumerated below: layout (all five), emitter (floor, radiators; `presets.py` maps them to the emitter store and `radiator_power_fraction`), buffer (absent, present, small), two_zone_mode, flow_unit (all eight), `CONF_FLOW_METER_ENTITY`, `CONF_HEAT_ENERGY_ENTITY`, `CONF_EXTERNAL_HEAT_ENTITY`, `CONF_PV_PRODUCTION_ENTITY` (unreached), `CONF_FLOOR_RETURN_TEMP_ENTITY`, `CONF_BUFFER_TANK_TEMP_ENTITY`, `CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY`, `CONF_HEAT_PUMP_RETURN_TEMP_ENTITY`, combi_tank and the DHW wood coil, compressor_modulation (control surface).

## Combination matrix (null for every row: no house flow key and no pump heat source leaves today's figures)

Each row is a test in `tests/features.py`; a row marked unreached names its reason and the test that pins it.

| install | (d) emitter node | (f) slots | (g) sysid input |
|---|---|---|---|
| no keys (null) | today | nothing stored | commanded × COP, byte-identical |
| direct, no buffer, no valve | accepted, not read (pump heat is emitter heat) | pre-fill pump probes | measured if a pump source |
| buffer, no valve | accepted, not read (pass-through) | supply ← buffer probe, return user-entered | measured if a pump source |
| buffer behind a valve, single-zone (R2) | measured, scaled shape | valve outlet + floor return | measured; flagged samples pass `measured_heat_kw` |
| **single-zone, emitter floor** (preset slab mass and transfer) | interval emitter mean == metered at n_sub 1; k on the one circuit | as R2 | as R2 |
| **single-zone, emitter radiators** (preset radiator loop mass) | mean == metered, the same k as the floor twin at the same state and metered kW; the emitter store's temperature moves more within the step | as R2 | as R2 |
| **two-zone, radiator_power_fraction 0** | radiator UA 0: radiators get 0, the floor gets the whole metered mean | valve outlet only | as plant |
| **two-zone, radiator_power_fraction 0.4 (default)** | each circuit k × its modelled kW; radiator to floor ratio as modelled; sum == metered | valve outlet only | as plant |
| **two-zone, radiator_power_fraction 1** | floor UA 0: the floor gets 0, radiators the whole metered mean | valve outlet only | as plant |
| two-zone, buffer + wood behind a 4-way valve (R3) | measured; wood draw w × the scaled draw, each tank under its own bound | valve outlet only (return user-entered) | as above |
| valve upper, direct slab | refused at save | refused | unchanged |
| hybrid source on | q scaled once, store share f, source the rest; source off: k × the factor-1 law, not k² | as valve | measured q; source excluded by `source_lifts` as today |
| **buffer small** (10 L separator, R2 shape, metered above what it holds) | the bound binds first: delivered mean = the bound < metered; ledger shortfall = metered less delivered; the tank stays at or above the coldest zone it feeds | as valve | as plant |
| **external heat E > 0 into `simulate_step`** | k identical to E = 0 while the bound does not bind (the draw does not read the input); on the small buffer E raises the bound and the shortfall falls by up to E | - | - |
| **`CONF_EXTERNAL_HEAT_ENTITY` present** | unchanged: it is the fire-burning flag (`coordinator.py:5121-5124`), and `_replay_step` passes no external heat; pin: replay arguments identical with the flag on and off | - | unchanged |
| **PV, `CONF_PV_PRODUCTION_ENTITY`** | **unreached**: PV feeds the production forecast only (`coordinator.py:9574`), never a heat term of `simulate_step`; pin: replay arguments identical with PV on and off | - | unchanged |
| **DHW wood coil** | **unreached by the replay**: the coil is applied in the trajectory loop, not in `simulate_step`; pin: an R3 step's k and mean identical with `CONF_DHW_WOOD_COIL_ENABLED` on and off | - | unchanged |
| house meter alone (no pump source) | measured (R3 house_only, under 1 % but slab +3.57) | as plant | **estimate** (the house meter is not sysid's input) |
| pump counter / thermal entity / flow + both probes | unchanged store input; house meter as rows above | as plant | **measured** at that rank, flagged per sample |
| pump source reading `None` for part of an experiment | - | - | mixed: flagged samples measured, the rest the estimate |
| pump flow with one probe | unchanged | as plant | estimate |
| house flow, one or no house probe | `None`; refused at save | refused | unchanged |
| **house flow unit**: each of the eight in `FLOW_UNIT_TO_KG_S`, and one unlisted | the same kW for the same physical flow in every listed unit; unlisted: `None`, step unforced | - | - |
| shared probes (both pre-fills kept) | identical figures to separate probes on the same water | stored only on save | - |
| partly shared (one pre-fill, one new probe) | as above | one suggestion kept | - |
| separate (two new probes) | as above | user-entered | - |
| DHW: none / diverter / combi (the three `combi_tank` types) | the house meter is after the valve, on the space circuit, and never sees DHW | - | pump source per P1's `space_heat_kw` attribution |
| cooling circuit | reader `None` in a cooling mode or a negative drop | - | unchanged: (g) reads P1's source, whose rules already cover cooling |
| control surface: on/off, curve, frequency, power | not reached: the factor acts after the plant's delivery | - | power and frequency move only the estimate's input |

Perturbation for each reached row: dropping the house flow key, one house probe, the wood tank, the valve or the second zone moves its figures to the next row's; shrinking the buffer moves the shortfall from 0 to positive; moving `radiator_power_fraction` moves the circuit split and not the sum; switching the flow unit without rescaling the reading moves the kW by the unit's factor. An omitted optional entity leaves its dependents unused. No row invents a store, probe or zone.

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

The finding reproduces: UA bias tracks the COP error almost one for one. `compute_cop` carries the learned `cop_scale`, so on a converged install r is the COP law's shape error at the experiment's operating point, not its level. The fixer commits this harness under `dev/audit/harnesses/` and runs it at both ends through the production path, adding a mixed arm (every third sample's source `None`). It exits 2 unless r = 1 reads 0.00 on all arms, the booked arm moves at least 1 % at r = 1.15, and the mixed arm's bias lies between the booked and measured arms'.

## Evidence plan

- **Null first**: `tests/env_drift.py --all` byte-identical on every value-bearing fixture. Only `tests/golden/config_flow.json` moves (new keys and error keys), claimed in `tests/golden/claimed_drift.txt`.
- **Failing tests**, in `tests/features.py` beside the P1 `read_heat_output_kw` checks: one per matrix row above, and
  - (d) at n_sub 1 the mean `==` metered; at n_sub > 1, the dr-nsub grid: buffer 10 / 35 / 100 / 300 L × k {0.5, 0.8, 1.2, 1.5} on the probe's state, each row's relative error within 5e-4 of the measured table (5e-4 spans the tolerance stop at 100 L, where the rule stops at ±0.0001 to −0.0003 before the probe's fixed third pass); the converged rows also assert the not-converged flag false and, except 10 L k 0.8 (cap hit at +0.0019, flag true), error ≤ 1e-4; the four k > 1 rows at 10 and 35 L are pinned as tank-bound, not converged: flag true, error below −0.10, shortfall == metered less the published pass's mean, every store at or above its floor; the 300 L row is the null control, 2 passes and `==`; a pass-count assertion per row (cap: at most 5); and the single-pass arm (cap 0) reproduces the table's first column (+0.7563 at 10 L k 0.5), so a mutant that drops the iteration fails; source on, the store share equals f times the mean; source off with factor k equals k times the factor-1 law, not k²; the house fold on R3's emitter ΔT row converges within 1 %;
  - (d) the unvalved layout reads exactly as without the keyword; the modelled-zero step sets the flag and is unforced;
  - the reader's outputs, all eight units and an unlisted one on the house key;
  - (f) the three save rules, each pre-fill row, and suggestion-not-stored;
  - (g) the overwrite lands on the sample the fit pairs with that interval; `None` keeps the estimate and the flag false; a mixed series books per sample; the throttled `_valve_drive` passes `measured_heat_kw` for flagged samples only;
  - carry 3: the `_admits` triple and the latch reading.
- **Harnesses**: the ported acd3d9156f harness and the G4 harness, each run at both ends.
- **Mutation targets**: the factor's default and its multiplication at each of the three law sites and in `two_zone_lift`; k's division and the restore before every forced pass; the update k × metered ÷ delivered; the tolerance comparison; the cap's bound (3 corrections); the d ≤ 0 stop; the not-converged flag; the shortfall read from the last pass; the modelled-zero branch; the unvalved not-read branch; the reader's bound, drop rule and unit path; each save rule; the suggestion-only write; (g)'s overwrite, its pairing match, the flag and its `None` branch; the `_valve_drive` flag test.

## Hot files, serial position, carries

Hot files: `thermal_model.py` (`simulate_step`, `_simulate_step_single`, `_simulate_step_two_zone`, `_valve_two_zone_delivery`); `valve_store.py` (`single_valve_rates`, `lift_delivery`, `two_zone_lift`); `flow_meter.py`, `coordinator.py`, `sysid.py`, `config_flow.py`, `const.py`, `strings.json`, `translations/en.json`, `translations/de.json`, `translations/sv.json`, `docs/configuration.md`.

Serial position: after both predecessors, which are merged. This part starts from main. A later edit to `valve_store.py` by hybrid parts 2 and 3 rebases onto the factor argument.

Received: carries 0 to 3 (items 1cd00b95; G4; carry 3); the verdict's notes dr-nsub, dr-provenance, dr-double and dr-lagcite, each answered in the shape above.

Owed carries:
- the approved note's D8 re-decision stands. Carry: R11-OUTSIDE-HYBRID-SOURCE
- release note: P1's re-anchor line only; P2 stores nothing by pre-fill. Carry: R11-OWNER-FLOW-METER-HEAT-P2

## Answers to d7e2a83eb8

1. Emitter axis: rows for single-zone floor, single-zone radiators, and two-zone at fraction 0, 0.4 and 1, with the distribution in "Where the factor sits".
2. Secondary heat: an external-heat row (k unchanged while unbound; it relaxes the small store's bound), the production flag row, PV unreached with reason and pin, the DHW wood coil unreached by the replay with reason and pin; the wood tank stays the R3 row.
3. Flow unit: the house reader goes through `read_flow_kg_s`; all eight units and one unlisted are pinned on the house key.
4. Buffer small: its row, with the bound-binding expectation, the shortfall in the ledger and no store below its floor.

Notes: dr-nsub (exact at n_sub 1; at n_sub > 1 a bounded fixed-point iteration of k, amendment 1), dr-provenance (a per-sample flag), dr-double (one application per path, pinned against k²), dr-lagcite (re-cited to `sysid.py:456-457` and the fit pairing, pinned by a test).

## Alternatives that lost

- **Scale at the caller after the law returns.** The step would have to re-derive `dT_buf`, the clamp and the tank bound, creating a second owner of the store law beside `valve_store.py`.
- **The harness's wrapper shape** (replace q, rebuild `dT_buf`). It bypasses `_tank_bounded_draw` and the hybrid split.
- **One corrective pass, no iteration** (the approved note's choice, reversed by amendment 1). Its rejection of iteration rested on a bound that counted only the zone store; the tank's first-order sub-step feedback on a small buffer leaves +75.6 % at 10 L and +12.2 % at 35 L (k 0.5). Iteration is now the shape (dr-nsub).
- **Single pass with the pin restated as the measured error** (BLOCKED.md option b). Emitters over-deliver up to +75.6 % on small tanks, contrary to "the mean equals metered unless the tank bound binds".
- **Leave n_sub > 1 steps unforced** (option c). Exact where applied, but 10-100 L tanks get no metered evidence, and 100 L already converges.
- **Publish the best pass instead of the last.** It differs only on the four tank-bound rows (by up to 0.041, 35 L k 1.5), where the shortfall is booked either way, and needs a second saved end state per pass.
- **One provenance bit per experiment, not per sample.** A source reading `None` for part of an experiment would book estimates as measured heat, or drop measured samples.
- **The house meter as a sysid input.** On unvalved layouts it equals the pump's heat already read. On valved layouts it would need the emitter keyword in `_valve_drive`, and G4's finding names pump heat only.
- **Widening `measured_heat` with the house meter.** The COP learner would read emitter heat as the pump's output, and carry 3's readers would move with no measured reason.

## Decisions routed

- decision: owner. A stored `does_not_follow` latch on a newly measured-heat install keeps the stored COP scale until heat folds walk it (the reading above). The default kept is today's `ScaleProbe.reset` rule; the alternative restores the configured scale on that reset. Open; per the verdict, no fixer is dispatched before its ruling is quoted on the approving verdict.

Seat tokens: the harness reports none for this seat.
