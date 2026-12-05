# R11-D12-wood-plant: wood layouts, the mix law, the top-only bulk, and external heat that is not wood (architect note, round 1)

Designer seat. Base 7eec6bb935f0f5dc56f15f63b86de564611cc82d, as the dispatch names it; the code was read at origin/main 3d17024009, which contains it. Predecessors: R11-D12-wood-hp-tank-probe at its handoff head 5af3fc5e52 (unmerged). It changes the detector's `hp_tank_temp` to the buffer probe when that reads ok, else the two-tank model's plan value through `tank_levels`, else none. R11-OUTSIDE-HYBRID-SOURCE: the approved design design/r11-outside-hybrid-source 4f7c96badd (verdict b1dd93f5df); its part 1 is pull request 4106, which touches no file of this seam. Sibling on `wood_fuel.py`: R11-OWNER-WOOD-COST-SAVING at handoff 2b35061372, pull request 4067. Evidence: survey 645103d828, gaps G3 (READ) and G1 (MEASURED, harness `dev/audit/harnesses/wood_hp_tank_level.py` at 5af3fc5e52), lead L1, and the roster carries (pass 2 at 3a1d949694, item 889297f5). No finder harness for G3 or L1, because both are READ; section 8 names the synthetic harness the fixer builds.

## 1. Facts at the base

- The 4-way layout is the only one with a wood tank of its own (`two_tank_modelled`). `topology_layout_valid` admits it only with a throttling valve, two zones and a wood top probe (`wood_tank_configured`). Every other layout draws the wood tank as charging the heat-pump tank, and `thermal_model.py` folds the detector's free heat into that tank. A one-zone 4-way house therefore resolves to `TOPOLOGY_SINGLE_TANK_VALVE`. No 3-way key exists, and a 3-way plant resolves the same way.
- The mix law `(outlet − hp) / (wood_top − hp)` in `ExternalHeatDetector._update_displacement` is clamped to [0, 1]. It needs outlet, hp and wood top, and gives 0 when wood top − hp < `WOOD_TANK_MIN_MARGIN`. It does not read the layout. The setup text at main calls the outlet slot "Temperature after the wood/heat-pump mixing valve", so on every layout a mapped outlet means a two-source wood/HP mix.
- `wood_mean_temperature` returns top − 5.0 with only a top probe. It is the one law for the detector's energy figure and for the two-tank seed in `coordinator.py`.
- `wood_furnace_inferred` returns true on `CONF_EXTERNAL_HEAT_ENABLED` or `CONF_EXTERNAL_HEAT_ENTITY`. The four generic external-heat rows sit in the options flow's wood group, shown only `when=wood_furnace_on`.
- Suppression (`blocking`) gates discretionary hot water in `dhw_planner.py` and the free-heat forecast. `facts.external_heat` freezes every learner.
- Hybrid D7 refuses the hybrid mode together with the wood furnace group. Hybrid D8 builds the detector disabled while the mode is on.

## 2. Owning seam

`external_heat.py` owns the change: the mix law's precondition, the top-only bulk, the observation's electric-heat field and a new config predicate for which source the detector watches. These callers only call it: `wood_fuel.py` (`wood_furnace_inferred` reads the new predicate), `coordinator.py` (`_external_heat_config`, `_update_external_heat_detection`, `_external_heat_override` and the seed read, all `core` in `tests/seam_map.json`), `thermal_model.py` (`ThermalParameters.from_config` reads `wood_tank_configured`), `topology.py`, `config_flow.py`, and the two string files. No second owner is needed.

## 3. Decisions

**W1, layouts and the law (L1).** The law is correct wherever the outlet probe measures a wood/HP mix: the 4-way valve, or a 3-way valve in a single-tank layout. Both are already admitted, and the design keeps them. On each layout:
- 4-way, model on: the measured share. The free heat charges the modelled wood tank, and the forecast is unbudgeted (`tank_modelled`).
- 3-way or one-zone 4-way (folded): the measured share. The free heat goes into the HP tank, budgeted by the wood energy.
- Wood into the HP buffer as a single store: there is no wood tank and no outlet on a mix, so displacement is 0 and wood energy is None, by the contract. The fire reaches the plan as the measured buffer level and as suppression.
- Wood coil into hot water only: no outlet, so displacement is 0. Hot-water rise evidence suppresses discretionary hot water. The coil's preheat is modelled only under the 4-way model (`dhw_coil_active`).
Two guards are added, one per mis-mapping that over-promises:
- (a) An outlet above wood top + `WOOD_TANK_MIN_MARGIN` is no mix of the two tanks, so displacement is 0 and the evidence says so. At main it clamps to 1, which books the whole demand as free.
- (b) A wood probe that is the buffer probe's own entity is a single store. The options flow refuses it, and `ThermalParameters.from_config` reads `wood_tank_configured` false there. At main, a two-zone valve house with that mapping resolves to the 4-way model and simulates a second tank that does not exist.

**W2, top-only bulk (G3).** No stratification law follows from the volume: the offset depends on the thermocline and the fire phase, and the volume only scales the kWh error. So the offset becomes an option: the wood tank's top-to-bulk offset in kelvin, default 5.0, shown when the top probe is mapped. `wood_mean_temperature` takes it as an argument at both callers. The same offset is the fallback when the bottom probe is stale. The setup text says how to measure it (top minus the mean of a one-off bottom reading) and that energy left is an estimate without the bottom probe.

**W3, external heat that is not wood.** One new option, the external heat source kind: wood (also when the key is absent) or other, for an unpriced free source such as solar thermal or waste heat.
- A priced or controllable source is the hybrid mode. The options flow refuses kind other together with the hybrid mode, because the detector's rise evidence cannot tell the boiler's heat from the other source (hybrid D8 turns the detector off).
- `wood_furnace_inferred` infers wood from the generic keys only under kind wood. A new predicate in `external_heat.py` is true for wood, or for kind other with `CONF_EXTERNAL_HEAT_ENABLED` or `CONF_EXTERNAL_HEAT_ENTITY` set. `_external_heat_config` enables the detector on that predicate.
- The four generic rows move to their own group, shown on that predicate or while the kind row is visible. The kind row shows while the wood furnace switch is off.
- Under kind other, every wood-only site drops out, because `wood_furnace_on` is false: wood probes, wood volume, the fuel and what-if block, `saving_includes_wood`, the wood-cost fuel supplier and the wood tank in `describe_setup`.
- The settlement still books the interval flag that `SAVINGS_WOOD_FREE_LINES` calibrates from, with no fuel line. `savings_months` takes the predicate as its `wood_configured`, so unmetered heat does not lower the calibration ratio. The stored line names stay, and no migration is needed.
- Free heat stays 0, because no wood probes are offered. The detector suppresses and freezes only.

**W4, G1's general rule.** It is answered by the predecessor and dismissed with the enumeration (section 6). Every `ExternalHeatObservation` field the detector reads as measured is a probe gated on `.ok`, or the model's own state (`hp_tank_temp` at 5af3fc5e52). `space_demand_kw` is a modelled demand, not a level, and is documented as such.

**W5, setup surface (carry 889297f5).** The descriptions of the outlet and buffer probes state that the buffer probe is the mix's cold side outside the 4-way model, and that without it the fire earns no free heat. The wood probe text states the single-store case: leave the wood probes empty when the fire heats the heat-pump tank itself (W1b).

**W6, the pass-2 rows.**
- (a) The override entity's numeric read:
  - a temperature unit keeps the over-30 rule;
  - with no unit, a value of exactly 0 or 1 is read as a boolean, and any other value keeps the over-30 rule;
  - any other unit (kW, W, %) is refused as None and warned once per outage, and the options flow refuses a sensor whose unit is not a temperature.
- (b) The observation gains one field: electric heat on the tank. It is true while `CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY` or `CONF_DHW_DISINFECTION_SWITCH_ENTITY` reads ok and on. While it is true, hot-water rise evidence is refused. Buffer evidence is unaffected.

## 4. Shape

- `wood_mean_temperature(top, bottom, offset)`, with the offset as a keyword argument defaulting to 5.0.
- `ExternalHeatObservation` gains the electric-heat flag, default False.
- `ExternalHeatConfig` gains the top-to-bulk offset, default 5.0.
- The new external-heat predicate lives in `external_heat.py`. It reads a config mapping and imports nothing from Home Assistant.
- Two options, both absent by default: the offset and the source kind. There are no new payload keys. The evidence string of guard W1a is published in the existing `evidence` list only while a fire is active.

Flow: coordinator reads the probes and the booster/disinfection entities → observation → detector (activation, then displacement under the W1a guard, energy under W2) → forecast → solve. The config predicates are W3's and W1b's.

Invariants:
- (i) With no source kind, no offset and no booster or disinfection entity, every output is bit for bit today's.
- (ii) Displacement stays in [0, 1], and is 0 whenever outlet, hp or wood top is missing, or the outlet is above wood top + margin.
- (iii) The two-tank seed and the energy figure read one bulk law.
- (iv) Kind other never sets `wood_furnace_on`.

## 5. Alternatives that lost

- **A layout key per wood plumbing (3-way, single store, coil-only).** The law does not depend on it, and the outlet probe's presence already says whether a mix is measured. A key would change `topology_layout_valid` and the catalog for no difference in output.
- **Top-only bulk = None.** This turns off the two-tank model on the documented top-probe-only 4-way setup, because `topology_layout_valid` admits it with the top probe alone.
- **A learned offset, an average of top minus mean while both probes read.** It never runs on a top-only install, which is the case G3 is about, and it adds a stored learner.
- **Re-reading the generic keys as not wood.** That breaks the null control: existing installs with only the generic keys are wood houses today.
- **Kind other as a zero-price fuel supplier.** It would put a fuel line and a wood-cost label on a house with no fuel. The calibration flag alone carries what the ledger needs.

## 6. Sibling sites (commands at the merge base)

- Observation fields: `git grep -n -A20 "ExternalHeatObservation(" -- custom_components`. There is one constructor, `_update_external_heat_detection`. Its fields: dhw, buffer, outlet, wood top and bottom are probes on `.ok`; `measured_power_kw` is on `.ok` (`power_reading.ok`); `hp_tank_temp` is from the predecessor; commanded power and demand come from the model and are not read as levels.
- Bulk law callers: `git grep -n "wood_mean_temperature(" -- custom_components`. There are two, the detector and the seed, and both pass the offset.
- Wood predicate readers: `git grep -n -e "wood_furnace_on(" -e "wood_furnace_inferred(" -- custom_components`. All of them are in scope under W3: `config_flow.py`, the `coordinator.py` sites (1521, 5016, 7880, 9881), `thermal_model.py`'s `from_config`, `topology.py` and `wood_fuel.py`. Each one keeps its wood meaning, and three move to the new predicate: the detector's enable, the settlement flag and `savings_months`.
- The detector's volume (`wood_tank_volume_l`) is read only by the energy figure, which needs wood probes. That makes it inert under kind other, which is stated and tested. Carry row (3) is dismissed with that test.

## 7. Combination matrix (each row a test; F = free heat, E = wood energy)

| # | setup | behaviour |
|---|---|---|
| 1 | 4-way, model on, buffer probe, outlet, top+bottom, DHW | null control: F and E as today, bit for bit |
| 2 | as 1, no buffer probe | hp from the model's plan value (predecessor); F and E follow it |
| 3 | as 1, top only | bulk = top − offset; offset 5 = today; offset 8 moves E by 3 K × V × c_w |
| 4 | folded (one zone, or single_tank stored), buffer probe, outlet, top+bottom | same law; F into the HP tank; forecast budgeted by E |
| 5 | folded, no buffer probe | F = 0, E = None; the setup text says why (W5) |
| 6 | any layout, no outlet | F = 0; E by the probes and hp |
| 7 | no wood probes | F = 0, E = None; model off (top probe required) |
| 8 | single store: wood probe = buffer entity | flow refuses; stored: model off, F = 0 (denominator under the margin) |
| 9 | outlet above wood top + margin | F = 0, evidence says no mix (W1a) |
| 10 | coil only, DHW, no outlet | DHW evidence suppresses discretionary DHW; F = 0 |
| 11 | no DHW | buffer evidence only; coil inactive |
| 12 | kind other, entity or enabled | detector on; no wood keys, fuel, what-if or wood tank drawn; calibration flag booked; F = 0 |
| 13 | kind other with the hybrid mode | refused (pinned by whichever lands second) |
| 14 | booster or disinfection on, no power meter | DHW rise not evidence; buffer rise still is |
| 15 | override numeric in kW; numeric 0/1 with no unit | refused (None); boolean |
| 16 | no furnace, no generic keys, no kind | detector disabled; every output as at the base |

## 8. Evidence, by part

Part A (`external_heat.py`, `coordinator.py`; no option):
- Failing tests in `tests/features.py`: row 9 (main gives displacement 1.0 at outlet 80, wood top 75, hp 45; the fix gives 0), and row 14 (main activates on a DHW rise of 3 °C/h with the booster on).
- Nulls: rows 1 and 16 bit for bit; every golden byte-identical; both claim files untouched.
- Harness `dev/audit/harnesses/wood_plant.py`: synthetic observations through `ExternalHeatDetector.update` across rows 1–11 and 14. It prints F, E and displacement per row. Perturbation: the outlet stepped across wood top + margin, which must flip row 9 alone.
- Mutation targets: the W1a comparison and its margin, and the booster clause.

Part B (`external_heat.py` predicate, `wood_fuel.py`, `thermal_model.py` one line, `config_flow.py`, `topology.py`, strings):
- Failing tests:
  - row 3 at offset 8;
  - row 8: at main, layout `TOPOLOGY_TWO_TANK_4WAY`; fixed, `TOPOLOGY_SINGLE_TANK_VALVE`;
  - row 12: at main, `wood_furnace_on` is true with kind other;
  - row 15 in kW.
- `tests/config_flow_steps.py` pins the refusals for rows 8, 13 (when the hybrid mode exists) and 15.
- Null: the kind and offset keys absent give the base's outputs. `tests/golden/config_flow.json` moves (two new fields and the external-heat group; no existing field's value changes) and is claimed in `tests/golden/claimed_drift.txt` for the version current at build. `coord_*` fixtures and card states stay byte-identical. Any other moving fixture is a stop back to the designer.
- Mutation targets: the kind clause in `wood_furnace_inferred`, the predicate's enable, the offset argument at each caller, the same-entity check, and the unit gate.

Before handoff, each pinned mutant is shown to fail on its own line for the reason stated, and no pinned test passes with its fix reverted (round note).

## 9. Hot files, serial position, carries

- Part A, then Part B, serially.
- `coordinator.py`: after R11-D12-wood-hp-tank-probe merges; re-read its diff first.
- `wood_fuel.py` and the settlement: after R11-OWNER-WOOD-COST-SAVING (4067). Its settlement-keys function is where W3's flag lands. If it changes, revise within 1 h or report revalidation failed.
- `config_flow.py` and the strings: after R11-OUTSIDE-HYBRID-SOURCE part 3, if that lands first; otherwise this group pins row 13 for that part to land.
- Structure: `tests/features.py` sits at its freeze (predecessor note), so pay by a move. New files are classified in a closure or on INERT.
- Carries received: pass 2 (rows 12, 14, 15; volume dismissed in section 6) and 889297f5 (W5).

## Notes for the fixer

- Kind other and the hybrid mode are refused together; whichever group lands second pins it in `tests/config_flow_steps.py`. Carry: R11-OUTSIDE-HYBRID-SOURCE
- A one-zone 4-way house runs the folded model, because `topology_layout_valid` requires two zones for the 4-way model. A one-zone two-tank variant is physics no group owns. Carry: R11-D12-wood-plant (proposed part C, after; the owner or orchestrator cuts it)
- The coil preheat is unmodelled outside the 4-way model, and a coil-only house draws the wood tank charging the HP tank. Carry: R11-D12-wood-plant (proposed part C)
- A DHW-only fire freezes the space learners through `facts.external_heat`. That is conservative, but space samples are lost. Carry: R11-D12-wood-plant (proposed part C)

Seat tokens: the harness reports none for this seat.
