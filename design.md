# R11-D12-wood-plant: wood layouts, the mix law, the top-only bulk, and external heat that is not wood (architect note, round 2)

Designer seat. Base 7eec6bb935f0f5dc56f15f63b86de564611cc82d, as the dispatch names it; the code was read at origin/main 96ddd13eff, which contains it. `git log 3d17024009..96ddd13eff -- custom_components` is empty, so round 1's reads at 3d17024009 hold. Predecessors, all unmerged at 96ddd13eff: R11-D12-wood-hp-tank-probe at handoff 5af3fc5e52, which makes the detector's `hp_tank_temp` the buffer probe on `.ok`, else the two-tank model's plan value, else none; R11-OUTSIDE-HYBRID-SOURCE, approved design 4f7c96badd, part 1 open as pull request 4106; R11-OWNER-WOOD-COST-SAVING, pull request 4067 at head 58280d6ead. Evidence: survey 645103d828, gaps G3 (READ) and G1 (MEASURED, harness `dev/audit/harnesses/wood_hp_tank_level.py` at 5af3fc5e52), lead L1, roster carries (pass 2 at 3a1d949694, item 889297f5). G3 and L1 are READ, so there is no finder harness; section 8 names the synthetic harness. Revise of c238976c38 against verdict 5d7329659d: point 1 → W3c and row 17; point 2 → W6c, W6d and rows 18–19; point 3 → W3d and row 12; point 4 → W3e and row 12; notes dr1-f → W6a, dr1-iv → invariant (iv), dr1-w1b → W1b.

## 1. Facts at the base

- The 4-way layout is the only one with its own wood tank (`two_tank_modelled`). `topology_layout_valid` admits it only with a throttling valve, two zones and a wood top probe (`wood_tank_configured`). Every other layout folds the detector's free heat into the heat-pump tank. A one-zone 4-way house resolves to `TOPOLOGY_SINGLE_TANK_VALVE`. No 3-way key exists.
- The mix law `(outlet − hp) / (wood_top − hp)` in `ExternalHeatDetector._update_displacement` is clamped to [0, 1] (external_heat.py:370-371), reads no layout, and is 0 under `WOOD_TANK_MIN_MARGIN`.
- `wood_mean_temperature` returns top − 5.0 with a top probe only (external_heat.py:56). It feeds the energy figure and the two-tank seed in `coordinator.py`.
- `wood_furnace_inferred` reads `CONF_EXTERNAL_HEAT_ENABLED` and `CONF_EXTERNAL_HEAT_ENTITY` as wood (wood_fuel.py:84-87). `wood_furnace_on` returns a stored `CONF_WOOD_FURNACE_ENABLED` first (wood_fuel.py:91-94). The generic rows show only `when=wood_furnace_on` (config_flow.py:1830-1833).
- The detector's enable is `wood_furnace_on` and `external_heat_detection_enabled` (coordinator.py:5016); the flag defaults to `DEFAULT_EXTERNAL_HEAT_ENABLED` False.
- `_collect_evidence` reads a DHW or buffer rise over `min_rise_c_per_h` as evidence while `_pump_idle`, which falls back to commanded power without a meter (external_heat.py:224-234). Nothing in the detector reads the pump's mode. `PumpElectricHeat` already reads `CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY` and the DHW booster each cycle (pump_signals.py); an observed cooling mode returns `FREEZE_COOLING`, which freezes every learner.
- A settings reset keeps `FACTORY_KEPT`: every `_entity` key and `_WIRING` (entry_config.py:475-487). It pins `CONF_WOOD_FURNACE_ENABLED` to `wood_furnace_on` (`FACTORY_PINNED`, coordinator.py:1521) and drops `CONF_EXTERNAL_HEAT_ENABLED`.
- `describe_setup` keeps a slot only while its place is present (topology.py:605-631). `CONF_EXTERNAL_HEAT_ENTITY` is placed at `wood_tank` (topology.py:151), and `present["wood_tank"]` is `wood_furnace_on`.
- At 58280d6ead: `wood_settlement` returns `wood_heated` None without wood, False on a fire-free detected interval, and otherwise True plus a `fuel` supplier entry whose figures are None when unpriced (wood_fuel.py:140-155). The ledger books `wood_heated is False` into `SAVINGS_WOOD_FREE_LINES`, stamps `FUEL_BASIS_META` on a month's first booking whenever `wood_heated` is not None, and `savings_months` passes one `wood_configured` both to `applied_calibration` and to `_fuel_columns`, which states no saving without `FUEL_BASIS_META` and adds `saving_wood_cost`.

## 2. Owning seam

`external_heat.py` owns the change: the mix-law guard, the top-only bulk, the observation's two refusal flags and the new source predicate. Callers only: `wood_fuel.py`, `coordinator.py` (`core` in `tests/seam_map.json`), `thermal_model.py`, `topology.py`, `entry_config.py` (one `_WIRING` row), `ledger.py` (one parameter split, after 4067), `config_flow.py`, the string files. No second owner.

## 3. Decisions

**W1, layouts and the law (L1).** The law holds wherever the outlet measures a wood/HP mix: 4-way, or a 3-way in a single-tank layout, both admitted today. 4-way with the model on: the measured share into the modelled wood tank. Folded (3-way or one-zone 4-way): the measured share into the HP tank, budgeted by wood energy. Single store (wood into the HP buffer): no outlet on a mix, displacement 0, energy None; the fire reaches the plan as the measured buffer and suppression. Coil into DHW only: displacement 0; DHW rise suppresses discretionary DHW. Two guards:
- (a) An outlet above wood top + `WOOD_TANK_MIN_MARGIN` is no mix: displacement 0, with an evidence line. Main clamps it to 1.
- (b) A wood probe that is the buffer probe's entity, or `CONF_DHW_TEMP_ENTITY`'s (dr1-w1b, the coil-only mis-mapping), is a single store. The options flow refuses both, and `wood_tank_configured` reads false for both, so a two-zone valve house with either mapping no longer resolves to the 4-way model.

**W2, top-only bulk (G3).** The offset depends on the thermocline and fire phase, not the volume, so it becomes an option: the top-to-bulk offset in kelvin, default 5.0, shown when the top probe is mapped, passed to `wood_mean_temperature` at both callers and used when the bottom probe is stale. The setup text says how to measure it.

**W3, external heat that is not wood.** One new option, the source kind: wood (also when absent) or other, for an unpriced free source such as solar thermal or waste heat.
- (a) A priced or controllable source is the hybrid mode; the flow refuses kind other with it, because the detector cannot tell the boiler from the other source (hybrid D8 turns the detector off).
- (b) `wood_furnace_inferred` reads the generic keys only under kind wood. The new predicate in `external_heat.py` is `wood_furnace_on`, or kind other with `CONF_EXTERNAL_HEAT_ENABLED` or `CONF_EXTERNAL_HEAT_ENTITY`. The detector's enable is that predicate and the detection flag. The generic rows move to their own group, shown on the predicate or while the kind row shows; the kind row shows while the furnace switch is off. Under kind other every wood-only site drops out. Free heat stays 0: no wood probes are offered.
- (c) Factory reset (revise 1). The source kind is classified as wiring in `_WIRING` beside `CONF_HEAT_CURVE_TARGET_KIND`, reason: what the external-heat entity is. A settings or both-scope reset then keeps kind, entity and `CONF_WOOD_FURNACE_ENABLED` False together, so the predicate stays true. It drops the detection flag exactly as on a wood house; switching that flag back on enables the detector with the kept entity. `FACTORY_PINNED` is not used: the kind is a stored answer, not topology a dropped key implied. `tests/features.py`'s `FACTORY_KEPT` listing test (around features.py:15252) gains the key.
- (d) Ledger, against 58280d6ead (revise 3). Kind other feeds `SAVINGS_WOOD_FREE_LINES` only. `wood_settlement` keeps `wood_heated` None under kind other and no `fuel` entry, so no unpriced hours and no `FUEL_BASIS_META` stamp. A second pending-snapshot flag, the external-heat interval flag, is False on a detected fire-free interval under kind other; the ledger's wood-free test reads either flag being False. `savings_months` splits its parameter: the calibration basis (`applied_calibration`) reads the new predicate, and the fuel columns (`_fuel_columns`) keep `wood_configured` from `wood_furnace_on`. A kind-other month therefore calibrates on `wood_free` or `wood_floor`, states its saving, and carries neither `saving_wood_cost` nor `fuel_sek`. A house later switched to wood finds those months without `FUEL_BASIS_META` and states no saving for them, which is 4067's rule for a month with no wood line.
- (e) Setup picture (revise 4). The external-heat slot's home is `wood_tank` while `wood_furnace_on`, else `buffer_tank` while the new predicate holds, else absent as today. `buffer_tank` is present on every topology and is the store the detector's rise evidence reads. `_place_home` gains this re-homing for that one key; the wood top and bottom slots keep `wood_tank`. The derived set of every place is unchanged, because `buffer_tank` is already one. Hybrid D9's own slot is a different key and does not collide.

**W4, G1's general rule.** Answered by the predecessor; dismissed with the enumeration in section 6. Every observation field read as measured is a probe on `.ok` or the model's state; `space_demand_kw` is a modelled demand.

**W5, setup text (carry 889297f5).** Outlet and buffer descriptions say the buffer probe is the mix's cold side outside the 4-way model; the wood probe text says to leave them empty when the fire heats the heat-pump tank itself.

**W6, evidence and override.**
- (a) Override numeric read (dr1-f). `reader.read` converts °F to °C through `_value_in_model_units` (#961), so the over-30 rule is in °C on every unit system: 86 °F reads 30.0 °C, not a fire; 104 °F reads 40.0 °C, a fire. With no unit, exactly 0 or 1 reads as a boolean. Any non-temperature unit (kW, W, %) is refused as None, warned once per outage, and refused by the flow.
- (b) Hot-water rise refused while `PumpElectricHeat.dhw_booster` is True or `CONF_DHW_DISINFECTION_SWITCH_ENTITY` reads ok and on.
- (c) Buffer rise refused while `PumpElectricHeat.backup_heater` is True (revise 2): an inline element warms the buffer with the compressor commanded off, and above `buffer_max_rise_c_per_h` while it runs, because that ceiling is the compressor's. The flag is already read each cycle; no new read. The override still acts.
- (d) Cooling (revise 2). Buffer rise refused while the pump mode is observed cooling: an idle cooled buffer warms toward room temperature, which is no fire. DHW rise still counts, so solar thermal into hot water suppresses discretionary DHW in summer. The freeze is unchanged: `FREEZE_COOLING` already freezes every learner, and space-heating suppression is moot while the pump cannot heat. Without a mode entity no cooling is observed and nothing changes.
The observation gains two flags, hot-water rise refused and buffer rise refused, both default False.

## 4. Shape

- `wood_mean_temperature(top, bottom, offset)`, offset keyword default 5.0; `ExternalHeatConfig` gains the offset; `ExternalHeatObservation` gains the two refusal flags.
- The source predicate lives in `external_heat.py`, reads a mapping, imports nothing from Home Assistant.
- Two options, absent by default: offset and source kind. One `_WIRING` row. One pending-snapshot flag and one `savings_months` keyword, both after 4067. No payload key; the W1a line is in the existing `evidence` list.

Flow: coordinator reads probes, `PumpElectricHeat`, disinfection switch, pump mode → observation → detector (activation with the refusals, displacement under W1a, energy under W2) → forecast → solve; snapshot → ledger (W3d).

Invariants: (i) no kind, no offset, no booster, disinfection, backup-heater or mode entity: every output bit for bit today's. (ii) displacement in [0, 1], 0 when outlet, hp or wood top is missing or outlet > wood top + margin. (iii) one bulk law. (iv) dr1-iv: a stored `CONF_WOOD_FURNACE_ENABLED` True wins over a stored kind other; the kind is read only while `wood_furnace_on` is false. A restored pair (other, True) is a wood house.

## 5. Alternatives that lost

- A layout key per wood plumbing: the law does not read it; the outlet's presence already says whether a mix is measured.
- Top-only bulk None: turns off the documented top-only 4-way model.
- A learned offset: never runs on the top-only install G3 is about.
- Re-reading the generic keys as not wood: breaks the null; those installs are wood houses today.
- Kind other as a zero-price fuel supplier: puts a fuel line and a wood-cost label on a house with no fuel.
- Kind other through `wood_heated` True/False: stamps `FUEL_BASIS_META`, so a later switch to wood would state a saving with no wood line.
- Kind in `FACTORY_PINNED`: that registry pins topology a dropped key implied, zipped positionally with `factory_settings`' three arguments; the kind is implied by nothing.
- Backup heater as a freeze: `PumpElectricHeat`'s contract keeps it out of freeze reasons because its heat is real; the fault is the rise evidence only.

## 6. Sibling sites (commands at 96ddd13eff)

- Observation fields: `git grep -n -A20 "ExternalHeatObservation(" -- custom_components`, one constructor, `_update_external_heat_detection`; every probe is on `.ok`.
- Bulk law: `git grep -n "wood_mean_temperature(" -- custom_components`, the detector and the seed.
- Wood predicate readers: `git grep -n -e "wood_furnace_on(" -e "wood_furnace_inferred(" -- custom_components`. Moved to the new predicate: the detector's enable (coordinator.py:5016), `describe_setup`'s external slot, the calibration basis at coordinator.py:7885's `savings_months` call. Kept as wood: coordinator.py:1521 (the pinned furnace flag is correct as wood; the kind survives by W3c), 7885's fuel columns, 9881's settlement, `ThermalParameters.from_config`.
- Electric-heat readers of the tanks: `grep -n "backup_heater\|dhw_booster" custom_components/heatpump_optimizer/pump_signals.py`: both flags feed W6.
- Wiring keys: `_WIRING` in entry_config.py; the kind is the one new stored non-entity key.
- `wood_tank_volume_l` is read only by the energy figure, inert under kind other (pass-2 carry row 3, dismissed by row 12's test).

## 7. Combination matrix (each row a test; F free heat, E wood energy)

| # | setup | behaviour |
|---|---|---|
| 1 | 4-way, model on, buffer probe, outlet, top+bottom, DHW | null: F and E as today, bit for bit |
| 2 | as 1, no buffer probe | hp from the model (predecessor) |
| 3 | as 1, top only | bulk = top − offset; 5 = today; 8 moves E by 3 K × V × c_w |
| 4 | folded, buffer probe, outlet, top+bottom | same law; F into the HP tank; budgeted by E |
| 5 | folded, no buffer probe | F = 0, E None |
| 6 | any layout, no outlet | F = 0 |
| 7 | no wood probes | F = 0, E None, model off |
| 8 | wood top = buffer entity, or = DHW entity | flow refuses both; stored: model off, F = 0 |
| 9 | outlet above wood top + margin | F = 0, evidence says no mix |
| 10 | coil only, DHW, no outlet | DHW rise suppresses discretionary DHW; F = 0 |
| 11 | no DHW | buffer evidence only |
| 12 | kind other, entity and flag, fire-free and active intervals | detector on; no wood rows, fuel, what-if or wood tank; slot listed at `buffer_tank` with its entity; month calibrates `wood_free`, saving stated, `saving_wood_cost` and `fuel_sek` absent, no `FUEL_BASIS_META`; F = 0 |
| 12n | wood house, same intervals | slot list and `savings_months` rows byte-identical to the base |
| 13 | kind other with hybrid mode | refused (pinned by whichever lands second) |
| 14 | booster or disinfection on, no meter | DHW rise not evidence; buffer rise still is |
| 15 | override in kW; 0/1 unitless; 86 °F and 104 °F | None; boolean; not a fire; a fire |
| 16 | no furnace, no generic keys, no kind | detector off; every output as at the base |
| 17 | settings reset on kind other, entity mapped | kind, entity kept; furnace False; predicate true; flag back on → detector on. Null: a wood house's reset output byte-identical |
| 18 | backup heater on, no meter, commanded off, buffer +3 °C/h | not evidence (main activates; on kind wood books a `wood_heated` interval); DHW rise still is |
| 19 | kind other, mode observed cooling, buffer +3 °C/h, DHW +3 °C/h | buffer rise refused; DHW rise suppresses discretionary DHW; freeze reason stays `FREEZE_COOLING`. Null: no mode entity, as today |
| 20 | stored kind other with furnace True | wood house (invariant iv) |

## 8. Evidence, by part

Part A (`external_heat.py`, `coordinator.py`; no option):
- Failing tests in `tests/features.py`: row 9 (main: displacement 1.0 at outlet 80, wood top 75, hp 45; fixed 0), row 14 (main activates on DHW +3 °C/h with the booster on), row 18, row 19's buffer half.
- Nulls: rows 1 and 16 bit for bit; every golden byte-identical; both claim files untouched.
- Harness `dev/audit/harnesses/wood_plant.py`: synthetic observations through `ExternalHeatDetector.update` for rows 1–11, 14, 18, 19, printing F, E, displacement and evidence per row. Perturbation: the outlet stepped across wood top + margin flips row 9 alone; the backup flag toggled flips row 18 alone.
- Mutation targets: the W1a comparison and margin, the booster clause, the backup-heater clause, the cooling clause.

Part B (predicate, `wood_fuel.py`, `thermal_model.py`, `entry_config.py`, `topology.py`, `ledger.py`, `config_flow.py`, strings), after 4067 merges:
- Failing tests: row 3 at offset 8; row 8 (main `TOPOLOGY_TWO_TANK_4WAY`, fixed `TOPOLOGY_SINGLE_TANK_VALVE`, both mappings); row 12 (main: `wood_furnace_on` true with kind other; the slot under kind other; the saving withheld once `wood_configured` reads the predicate); row 15 in kW and °F; row 17 (without the `_WIRING` row the predicate reads false after reset); row 20.
- `tests/config_flow_steps.py` pins the refusals of rows 8, 13 and 15.
- Null: rows 12n and 17's null; kind and offset absent give the base's outputs. `tests/golden/config_flow.json` moves (two fields and the group; no existing value changes), claimed in `tests/golden/claimed_drift.txt` for the version current at build. `coord_*` and card states stay byte-identical. Any other moving fixture is a stop back to the designer.
- Mutation targets: the kind clause in `wood_furnace_inferred`, the predicate's enable, the furnace-first precedence, the offset at each caller, both same-entity checks, the unit gate, the `_WIRING` row, the slot re-homing, the calibration/fuel parameter split.

Before handoff each pinned mutant fails on its own line for its stated reason, and no pinned test passes with its fix reverted.

## 9. Hot files, serial position, carries

- Part A, then Part B. `coordinator.py` after R11-D12-wood-hp-tank-probe merges; `wood_fuel.py` and `ledger.py` after 4067 merges (W3d is written against 58280d6ead; a moved head is a revalidation within 1 h). `config_flow.py` and strings after hybrid part 3 if it lands first.
- `tests/features.py` is at its freeze: pay by a move. New files classified in a closure or INERT.
- Received: pass 2 (rows 12, 14, 15; volume dismissed), 889297f5 (W5).

## Notes for the fixer

- Kind other and hybrid mode are refused together; whichever lands second pins it. Carry: R11-OUTSIDE-HYBRID-SOURCE
- A one-zone 4-way house runs the folded model; a one-zone two-tank variant is unowned physics. Carry: R11-D12-wood-plant (proposed part C)
- Coil preheat is unmodelled outside the 4-way model. Carry: R11-D12-wood-plant (proposed part C)
- A DHW-only fire freezes the space learners through `facts.external_heat`; under kind other in a non-cooling summer that freezes them on every sunny solar day. Carry: R11-D12-wood-plant (proposed part C)
- A settings reset drops `CONF_EXTERNAL_HEAT_ENABLED` on every house, wood included, leaving a mapped stove entity with the detector off until re-enabled. Carry: R11-D12-wood-plant (proposed part C)

Seat tokens: the harness reports none for this seat.
