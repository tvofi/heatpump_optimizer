# D17-k1 group E: thermal model, learning, building/preset, quick setup, hot water, factory reset

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Harnesses: `dev/audit/rounds/r12pre/D17-k1/E/` in the
worktree (shared builders in `common.py`). Each runs from the tree root as
`PYTHONPATH=tests/hastub python3 dev/audit/rounds/r12pre/D17-k1/E/<name>.py [--perturb]`. Every
harness drives the real options flow (`HeatPumpOptimizerConfigFlow.async_get_options_flow`) and
rebuilds a `HeatPumpOptimizerCoordinator` from the saved entry; that rebuild is the restart / the reload a save triggers.
Each oracle was written from strings.json (and docs/configuration.md) before I read the implementation.
Every harness has a `--perturb` arm, and in each one the number moved (the readings are below).

## Findings (4)

- **D17-k1-E1** (medium): on Configure > Quick setup, some changed answers are never written.
  Buffer tank on->off keeps 500 L and the page goes on suggesting "on". A Wood buffer tank "yes" is not
  recorded. Clearing a wood tank probe leaves it stored. `quick_setup_e2e.py`: ignored=4, and 1 under --perturb.
- **D17-k1-E2** (medium): Factory reset, scope Settings. It keeps the room-source entities but drops
  their kind, so the model stops reading them. It also drops `dhw_combi_tank_enabled`.
  `factory_reset_e2e.py`: wiring_lost=3, and 0 under --perturb.
- **D17-k1-E3** (medium): Factory reset, scope Learned values. The room-source learned surface
  coefficient (0.9, against 0.08 configured) is still in force afterwards, because its store is not voided.
  `factory_reset_e2e.py`: learned_survivors=1, and 0 under --perturb.
- **D17-k1-E4** (medium): Two-zone model left at Automatic. Saving Upper or Lower floor heat loss
  does not turn two-zone on (they are missing from `TWO_ZONE_FIELDS`). `zone_auto.py`: not_turned_on=2 of 5,
  and 0 under --perturb.

## Per item (56)

Documented effect is cited as file:key (strings.json = custom_components/heatpump_optimizer/strings.json, options.step.<step>).

| item | documented effect (source) | verdict | command / number |
|---|---|---|---|
| option building.after_save | selector.after_save: menu "Return to the section menu" / close "Close the dialog" | non-finding | after_save.py: misrouted=0 of 20 cases (perturb 10) |
| option building_preset.after_save | same | non-finding | after_save.py misrouted=0 |
| option hot_water.after_save | same | non-finding | after_save.py misrouted=0 |
| option hot_water_pumps.after_save | same | non-finding | after_save.py misrouted=0 |
| option hot_water_tank.after_save | same | non-finding | after_save.py misrouted=0 |
| option learning.after_save | same | non-finding | after_save.py misrouted=0 |
| option learning_features.after_save | same | non-finding | after_save.py misrouted=0 |
| option quick_setup.after_save | same (untouched and changed submits) | non-finding | after_save.py misrouted=0 |
| option thermal_model.after_save | same | non-finding | after_save.py misrouted=0 |
| option thermal_model_zones.after_save | same | non-finding | after_save.py misrouted=0 |
| option factory_reset.confirm | factory_reset.data_description.confirm "submitted unticked, the menu comes back" | non-finding | factory_reset_e2e.py: unticked_changed=0 (menu, nothing unloaded) |
| option factory_reset.scope | factory_reset.description, Settings / Learned values / Both | **D17-k1-E2, D17-k1-E3** | factory_reset_e2e.py wiring_lost=3, learned_survivors=1. "Both" is the union of the two arms and was not driven separately |
| option hot_water_pumps.vvc_lead_minutes | hot_water_pumps.data_description.vvc_lead_minutes | non-finding | vvc_e2e.py: mismatched_slots=0 (lead 30 arm 2 under perturb) |
| option hot_water_pumps.vvc_pump_entity | "only runs during your hot water time frames, plus the lead ... With hot water off or no time frames, it is left on" | non-finding | vvc_e2e.py: 0 mismatches in the lead 30, lead 0 and cleared-windows arms (96 slots each) |
| option learning.comfort_learning_enabled | learning.data_description.comfort_learning_enabled | non-finding | learning_e2e.py: on 5.0->19.48 and survives the restart; off 5.0->5.0 (violations=0, perturb 6) |
| option learning.debug_collect_enabled | "... Turning this off deletes what was collected" | non-finding | learning_e2e.py: stored on=True, after off stored=False |
| option learning.price_prior_enabled | "Switched off, the rest of the horizon repeats the last price" | non-finding | learning_e2e.py: off tail spread 0.000, on 0.416 with 56 steps marked estimated |
| option learning.staleness_max_age_scale | "Raise this if ... flagged unnecessarily" | non-finding | learning_e2e.py: a 10 h old indoor reading is flagged at scale 1 and not at scale 50 |
| option learning.staleness_watchdog_enabled | "With this on, an old value is treated as missing" | non-finding | learning_e2e.py: flagged with it on (True), not with it off (False) |
| option learning.system_identification_enabled | runs "only after you press one of their buttons" with it on | non-finding | learning_e2e.py: the press is armed with it on (None) and refused with it off ('disabled') |
| option quick_setup.buffer_tank | quick_setup.data_description.buffer_tank; description "Change an answer ... re-derived" | **D17-k1-E1** | quick_setup_e2e.py: True->False read 500.0 -> 500.0 |
| option quick_setup.building_era | "Construction era is a good proxy for insulation" | non-finding | quick_setup_e2e.py: (0.15,10.0,5.0,0.8) -> (0.217,2.8,14.0,1.4) |
| option quick_setup.building_foundation | "A crawl space adds heat loss" | non-finding | quick_setup_e2e.py: the model moves (OK) |
| option quick_setup.building_structure | "Heavy materials ... store heat" | non-finding | quick_setup_e2e.py: the model moves (OK) |
| option quick_setup.dhw_tank | "Leave on if your heat pump makes hot water" | non-finding | quick_setup_e2e.py: dhw_enabled follows in both directions |
| option quick_setup.heated_area_m2 | "Everything is scaled by this" | non-finding | quick_setup_e2e.py: 120->200 scales every term by 5/3 |
| option quick_setup.lower_floor_emitter | quick_setup.data_description.lower_floor_emitter | non-finding | quick_setup_e2e.py: slab 5.0->0.28 for radiators |
| option quick_setup.two_zone | "On for a house with two separately heated floors" | non-finding | quick_setup_e2e.py: both directions OK |
| option quick_setup.upper_floor_emitter | "Only used for a two-zone house" | non-finding | quick_setup_e2e.py: (1.4,0.5) -> (4.55,0.0) |
| option quick_setup.wood_buffer_tank | quick_setup.data_description.wood_buffer_tank | **D17-k1-E1** | quick_setup_e2e.py: a "yes" is not recorded, so the next render suggests False |
| option quick_setup.wood_furnace | "On records the furnace and its wood settings" | non-finding | quick_setup_e2e.py: both directions OK |
| option quick_setup.wood_tank_bottom_entity | "See the top sensor" | **D17-k1-E1** (same seam) | setting it takes effect. Clearing goes through the same baseline comprehension (config_flow.py:3631) as the top probe; only the top probe's clear was measured |
| option quick_setup.wood_tank_top_entity | quick_setup.data_description.wood_tank_top_entity | **D17-k1-E1** | quick_setup_e2e.py: "top after clear='sensor.wtop'" |
| option thermal_model.compressor_modulation | thermal_model.data_description.compressor_modulation | non-finding | thermal_model_e2e.py: declared_modulation on_off=False, modulating=True, auto=None (reach_bad=0, perturb 3) |
| option thermal_model.cop_learning_enabled | "Off, nothing is learned and the plan uses ... the configured COP scale" | non-finding | cop_learning_e2e.py: off arm scale 1.000 against 0.80 learned; null arm keeps 0.800 (violations=0, perturb 1) |
| option thermal_model.heat_pump_cop_map | "Changing the map restarts the learned COP correction" | non-finding | cop_learning_e2e.py: map changed -> 1.000; thermal_model_e2e.py moves p.cop_map |
| option thermal_model.heat_pump_cop_map_includes_defrost | "the learned defrost loss is not applied on top" | non-finding (reach) | thermal_model_e2e.py: the law in force differs True vs False over a map. The defrost-derate exclusion inside the solve was not driven |
| option thermal_model.heat_pump_cop_nominal | thermal_model.data_description | non-finding | thermal_model_e2e.py: p.cop_nominal moved; resubmit drift 0 |
| option thermal_model.heat_pump_cop_partload_derate | same | non-finding | thermal_model_e2e.py: p.cop_partload_derate moved |
| option thermal_model.heat_pump_max_power | "Caps how much cheap electricity can be stored per hour" | non-finding | thermal_model_e2e.py: p.max_electrical_power moved |
| option thermal_model.heat_pump_min_power | same | non-finding | thermal_model_e2e.py: p.min_electrical_power moved |
| option thermal_model.house_heat_loss_coefficient | same; preset warning "your value stays" | non-finding | thermal_model_e2e.py moved; preset_zones_e2e.py: hand-edited 0.333 survives the next preset save (perturb overwrites it to 0.12) |
| option thermal_model.house_thermal_mass | same | non-finding | thermal_model_e2e.py: p.room_thermal_mass moved |
| option thermal_model.slab_heat_transfer | same | non-finding | thermal_model_e2e.py moved |
| option thermal_model.slab_thermal_mass | same | non-finding | thermal_model_e2e.py moved |
| options-step building | building.description | non-finding | page_roundtrip.py: every non-entity field reaches the effective config (lost=0 of 76 fields across the steps, perturb 69). The 6 documented dependency refusals behaved as documented |
| options-step building_preset | building_preset.description "the thermal model's numbers are worked out for you" | non-finding | preset_zones_e2e.py: preset on + area 220 moves heat loss 0.15 -> 0.176; page_roundtrip lost=0 |
| options-step factory_reset | factory_reset.description | **D17-k1-E2, D17-k1-E3** | see scope |
| options-step hot_water | hot_water.description | non-finding (reach) | page_roundtrip.py: '05:00-06:00' -> demand windows [(5.0, 6.0)]. The plan-level timing of tank heating was not driven (D0/D16 own the plan) |
| options-step hot_water_pumps | hot_water_pumps.description "Schedule the VVC circulation pump" | non-finding | vvc_e2e.py mismatched_slots=0 |
| options-step hot_water_tank | hot_water_tank.description | non-finding | page_roundtrip.py lost=0 |
| options-step learning | learning.description | non-finding | learning_e2e.py violations=0 of 6 toggles |
| options-step learning_features | learning_features.description | non-finding (reach) | page_roundtrip.py: all 10 toggles reach the effective config. Each learner's plan effect is outside this item list |
| options-step quick_setup | quick_setup.description | **D17-k1-E1** | quick_setup_e2e.py ignored=4. An untouched submit writes nothing (updates=[]) |
| options-step thermal_model | thermal_model.description "A field left empty keeps its current value" | non-finding | thermal_model_e2e.py lost_on_resubmit=0, no_effect=0 (perturb 12) |
| options-step thermal_model_zones | thermal_model_zones two_zone_mode help; thermal_model.description | **D17-k1-E4** | zone_auto.py not_turned_on=2. Off and On force correctly (preset_zones_e2e.py) |

not_reached: none. Partly examined, with the reach measured but the deeper effect not driven:
heat_pump_cop_map_includes_defrost (the defrost-derate exclusion inside the solve), hot_water
(the plan's tank timing), and factory_reset.scope "both" (not driven on its own).

## Leads outside D17 / outside these items

- D2/D16 (value), coordinator.py:record_setpoint_override / comfort_learning: 12 identical +2 K overrides
  move the comfort weight from 5.0 to 19.48. Check this against learning.data_description's "slowly adjusts the comfort setting".
- D17 next round, entry_config.py:_WIRING: a Settings reset keeps `hybrid_source_*_entity` but drops
  `hybrid_source_enabled`, and keeps the disinfection control entity but drops `dhw_disinfection_mode`.
  Whether those count as "modes and features" (documented as reset) or as wiring is a documentation question for D5.
- D5, thermal_model.py:TWO_ZONE_FIELDS comment (R11-LATE-P2-ZONE-GATE): docs/configuration.md:1473 lists the
  heat-loss rows under the Two-zone model page without saying that they do not trigger Automatic.

## exposure

Read: custom_components/heatpump_optimizer/strings.json (options steps above and the selectors),
docs/configuration.md (Two-zone model table, Reset to factory defaults section, room thermometer row),
README.md:899 (factory_reset service row).

universe=56 examined=56
