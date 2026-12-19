# D17-k1 group A: options assistant fields and options-flow steps

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. All harnesses under
`dev/audit/rounds/r12pre/D17-k1/A/`, run from the tree root with
`PYTHONPATH=tests/hastub python3 <path>`.

## Method

The 53 `option assistant.*` items are the fields of the options AI setup
assistant's review form: a pasted (or AI Task) `hpo-suggest/1` proposal opens a
review where each proposed setting is one field, and saving runs the owning
page's own save. Per field, the documented effect is the owning page's help
(strings.json `options.step.assistant.data_description.<key>`, identical text on
the page) plus docs/configuration.md's assistant section ("every page's own
validation and save sequence runs atomically before any option changes").
The oracle per field: a reviewed proposal F=v (1) lands in entry.options, (2)
equals the owning page's hand save, (3) reaches the coordinator built from the
options, (4) triggers the reload listener, and (5) changes what the field's
help says it changes, in the state that help names, and not without it.

Harnesses (each prints RESULT lines and a null control):
- `assistant_fields.py` -- written / hand-equality / coordinator reach, all 50 value fields.
- `reload.py` -- async_update_options reloads after each assistant save.
- `assistant_cycle.py` -- one real `_async_update_data` cycle before/after, all 50.
- `flag_states.py`, `learners.py`, `misc_effects.py`, `price_prior_lambda.py`,
  `pv_efficiency.py`, `dhw_direction.py` -- the fields whose first-cycle payload
  did not move, each driven in its documented state, with a no-state arm.
- `flow_curve_one_zone.py` -- finding A1.
- `nav.py` -- every options-step item, after_save, find_setting.setting,
  assistant_answer, ai_task_entity; finding A2.

Generic results: `assistant_fields.py`: RESULT fields=50 null_reach=0
written_bad=0 hand_mismatch=0 reach_zero=0. `reload.py`: fields=50
null_reloads=0 reload_missing=0. `assistant_cycle.py`: null_keys=0,
payload_zero=19 (each of the 19 then driven in its state below).

## Findings

- **D17-k1-A1** (medium) -- flow_curve_cop_enabled on a one-zone direct plant prices a curve that ignores house_heat_loss_coefficient (two-zone floor defaults read instead). `flow_curve_one_zone.py`: curve_delta 0.00 K baseline, 13.88 K perturbed; null valve_branch_delta 34.14 K.
- **D17-k1-A2** (low) -- options assistant: an empty reply submit re-renders with assistant_no_source instead of returning to System overview & setup (docs/configuration.md:1666). `nav.py`: assistant_empty_to_menu 0 baseline, 1 perturbed.

## Every item

Value fields: "W/H/R/L" = written, hand-equal, coordinator reach, reload, all
held for every field (generic results above); the column is the behavioural check.

| item | verdict | command and number |
|---|---|---|
| option assistant.after_save | non-finding | nav.py: after_save_close_creates_entry=1 (create_entry, value saved, after_save absent), after_save_menu_returns_overview=1, cleared_close_unchanged=1 |
| option assistant.ai_task_entity | non-finding | nav.py: ai_task_field_absent_without_entity=1, ai_task_field_shown_with_entity=1, ai_task_opens_review=1 (calls=1, nothing written), ai_task_review_save_writes=1 |
| option assistant.assistant_answer | finding D17-k1-A2 (empty submit); paste->review->save holds | nav.py assistant_empty_to_menu=0; assistant_fields.py written_bad=0 |
| option assistant.capacity_curve_enabled | non-finding | flag_states.py capacity_state_keys=15, capacity_nostate_keys=0 |
| option assistant.combi_dhw_effectiveness | non-finding | assistant_cycle.py 14 keys (combi store active: valve manual, buffer 500 L); see lead L4 |
| option assistant.comfort_learning_enabled | non-finding | learners.py comfort_weight_off=5.0, comfort_weight_on=11.5496 after 8 overrides |
| option assistant.comfort_weight | non-finding | assistant_cycle.py 15 keys incl. comfort_weight, predicted plan |
| option assistant.confidence_margins_enabled | non-finding | flag_states.py confidence_state_keys=14, nostate 0 (no history: documented inert) |
| option assistant.curve_learning_enabled | non-finding | learners.py curve_displace_written_off=[3], on=[2] (bias -1.6 K), on_nobias=[3]; see lead L3 |
| option assistant.dhw_cooling_rate | non-finding | assistant_cycle.py 21 keys |
| option assistant.dhw_daily_consumption | non-finding | assistant_cycle.py 18 keys |
| option assistant.dhw_inlet_seasonal_amplitude | non-finding | dhw_direction.py inlet_feb=7.0 inlet_aug=13.0 (amp 3, avg 10; amp0 both 10.0) |
| option assistant.dhw_inlet_temp | non-finding | assistant_cycle.py 17 keys incl. dhw_inlet_temperature |
| option assistant.external_heat_decay_minutes | non-finding | misc_effects.py exth_fading_min_90=120, exth_fading_min_150=180 |
| option assistant.external_heat_min_rise | non-finding | misc_effects.py exth_active_1.5=3, exth_active_4.02=0; detection off null active=0 |
| option assistant.flow_curve_cop_enabled | finding D17-k1-A1 | flow_curve_one_zone.py curve_delta=0.00 K, plan_keys_hl060=0 |
| option assistant.greywater_recovery_effectiveness | non-finding | assistant_cycle.py 15 keys |
| option assistant.house_heat_loss_coefficient | non-finding for the plan (17 keys); its flow-curve read is D17-k1-A1 | assistant_cycle.py 17 keys |
| option assistant.house_thermal_mass | non-finding | assistant_cycle.py 17 keys |
| option assistant.immersion_feedback_enabled | non-finding | flag_states.py immersion_80l_state_keys=15, nostate 0; at default consumption immersion_state_keys=0 because the ready target is already clipped at the setpoint (dhw_planner.py:966-973) |
| option assistant.inter_zone_heat_transfer | non-finding | assistant_cycle.py 15 keys (two zones) |
| option assistant.internal_gains_learning_enabled | non-finding | learners.py gains_state_keys=14, nostate 1 (learner_progress only) |
| option assistant.lower_floor_heat_loss | non-finding | assistant_cycle.py 18 keys |
| option assistant.lower_floor_thermal_mass | non-finding | assistant_cycle.py 14 keys |
| option assistant.open_window_relax_enabled | non-finding | flag_states.py window_state_keys=13, nostate 0 |
| option assistant.optimization_interval | non-finding | assistant_fields.py reach diff co.update_interval (50 min) |
| option assistant.outage_recovery_enabled | non-finding | flag_states.py outage_state_keys=18 (6 h gap, peak tariff), nostate 0 |
| option assistant.precip_type_enabled | non-finding | flag_states.py precip_state_keys=13 (snowfall on rain hours, rain x1.3), nostate 0 |
| option assistant.price_prior_enabled | non-finding | price_prior_lambda.py prior_off_keys=15; predicted_cost 19.845 -> 19.255; no learned days: 0 |
| option assistant.price_risk_lambda | non-finding | price_prior_lambda.py lambda_keys=14, cost 19.845 -> 20.485; --no-prior-days lambda_keys=0 |
| option assistant.price_tiles_enabled | non-finding | assistant_cycle.py 1 key (insight) after the scheduled cycle |
| option assistant.price_weight | non-finding | assistant_cycle.py 13 keys |
| option assistant.pv_system_efficiency | non-finding | pv_efficiency.py peak8 surplus 29.12 -> 16.064, 14 keys; peak0 null 0 keys; see lead L4 |
| option assistant.radiator_power_fraction | non-finding | assistant_cycle.py 12 keys |
| option assistant.rain_heat_loss_multiplier | non-finding | assistant_cycle.py 17 keys |
| option assistant.shower_flow_lpm | non-finding | dhw_direction.py shower_minutes_6=50.0, shower_minutes_16=18.8 |
| option assistant.slab_heat_transfer | non-finding | assistant_cycle.py 15 keys |
| option assistant.slab_thermal_mass | non-finding | assistant_cycle.py 15 keys |
| option assistant.snow_roof_factor_enabled | non-finding | flag_states.py snow_roof_state_keys=14, nostate 0 |
| option assistant.solar_aperture_learning_enabled | non-finding | learners.py aperture_state_keys=15, nostate 1 (learner_progress) |
| option assistant.solar_heat_gain_coefficient | non-finding | assistant_cycle.py 18 keys |
| option assistant.solar_orientation_factor | non-finding | assistant_cycle.py 16 keys |
| option assistant.system_identification_enabled | non-finding | learners.py sysid_refusal_off=disabled, sysid_refusal_on=None (armed) |
| option assistant.tank_room_temperature | non-finding | assistant_cycle.py 16 keys |
| option assistant.upper_floor_area_ratio | non-finding | assistant_cycle.py 14 keys |
| option assistant.upper_floor_heat_loss | non-finding | assistant_cycle.py 19 keys |
| option assistant.upper_floor_thermal_mass | non-finding | assistant_cycle.py 16 keys |
| option assistant.vvc_lead_minutes | non-finding | misc_effects.py vvc_on_20=0, vvc_on_45=1 at 05:30 before the 06:00 frame |
| option assistant.wear_autotune_enabled | non-finding | flag_states.py wear_state_keys=13 (60000/20000 starts), nostate 0 |
| option assistant.wind_sensitivity_factor | non-finding | assistant_cycle.py 17 keys |
| option assistant.window_area | non-finding | assistant_cycle.py 18 keys |
| option assistant.wood_furnace_efficiency | non-finding | assistant_cycle.py 1 key (wood_fuel) |
| option assistant.wood_lighting_lead_minutes | non-finding | misc_effects.py wood_lead_min_60=60.0, wood_lead_min_90=90.0 |
| option find_setting.setting | non-finding | nav.py find_empty_to_init=1, find_picked_to_page=1, find_nonsense_error=1, find_lists_every_assistant_key=1 |
| options-step all_settings | non-finding | nav.py all_settings_renders=1 (14226 chars), all_settings_submit_to_menu=1 |
| options-step assistant | finding D17-k1-A2; review/save/staging otherwise hold | nav.py cleared_writes_nothing=1, edited_value_written=1, staged_opens_review=1, staged_save_returns_init=1; assistant_fields.py hand_mismatch=0; reload.py reload_missing=0 |
| options-step find_setting | non-finding | nav.py find_* cells =1 |
| options-step init | non-finding | nav.py menu_init_matches_strings=1, children_defined=1 |
| options-step menu_comfort_hot_water | non-finding | nav.py matches_strings=1, children_defined=1 |
| options-step menu_grid | non-finding | nav.py matches_strings=1, children_defined=1 |
| options-step menu_heating_building | non-finding | nav.py matches_strings=1, children_defined=1 |
| options-step menu_hot_water_hardware | non-finding | nav.py matches_strings=1, children_defined=1 |
| options-step menu_learning_system | non-finding | nav.py matches_strings=1, children_defined=1 |
| options-step menu_overview_setup | non-finding | nav.py matches_strings=1, children_defined=1 |
| options-step menu_savings_energy | non-finding | nav.py matches_strings=1, children_defined=1 |
| options-step menu_sensors | non-finding | nav.py matches_strings=1, children_defined=1 |
| options-step menu_thermal_model | non-finding | nav.py matches_strings=1, children_defined=1, back_from_menu_thermal_model_to_menu_heating_building=1 |
| options-step setup_overview | non-finding | nav.py setup_overview_renders=1, setup_overview_submit_to_menu=1 |

not_reached: none. Not covered within cells: the persistence of learned stores
across a restart was not driven per learner (options themselves persist in the
entry; comfort_weight's learner re-anchors on a changed configured weight,
comfort_learning.py:254, read but not executed).

## Leads outside D17 (no harness)

- L1 -- D2, `thermal_model.py` `ThermalModel.flow_target_for_indoor` (3394-3399): the direct-plant curve uses emitter_ua = max_electrical_power x cop_nominal / 15 K, so the supply passes the 35 degC lift threshold only when the standing loss exceeds about 14/15 of nameplate heat output, which the pump cannot deliver at that outdoor temperature; even with A1 fixed the priced lift moved one payload key at -15 degC with HL 0.6. Whether the curve's emitter conductance should come from nameplate is a physics question.
- L2 -- D6, `docs/configuration.md:1658` "Leaving the review form unchanged ... writes nothing": the review form is pre-filled with the proposed values (config_flow.py `_prefill_fields`, suggested_value), and an unchanged submit writes them (nav.py after_save_menu_returns_overview writes 7.5).
- L3 -- D16, `coordinator.py` `async_publish_ecl110_command` (7490-7491) vs the published `ecl110_displace`: with curve learning on and bias -1.6 K the written displace is 2 while the payload's ecl110_displace stays 3.3 (seen in a scratch run, not committed), so the published value is not the written one.
- L4 -- D10/D12 (assistant catalog, `assistant.py` `build_row_gates` 257-263 and config_flow row `when=` gates): the assistant offers fields that are inert in the current state -- pv_system_efficiency at pv_peak_kw 0, external_heat_min_rise/decay with external_heat_detection_enabled off (row gate is wood_furnace_on only), and combi_dhw_effectiveness whenever the combi flag is stored even when the store is not active, where the review save is refused with base error combi_needs_store (observed in assistant_fields.py with a config lacking a store).
- L5 -- D3: the existing assistant tests pin one field per page (tests/assistant.py `_PAGE_CASES`); `assistant_fields.py` covers all 50 and could be folded into the suite.

## exposure

Read: README.md (assistant mentions), docs/configuration.md (Changing settings
later, AI setup assistant sections, finish menu, external heat, flow-curve,
immersion, booster rows), docs/setup.md (AI setup assistant section),
custom_components/heatpump_optimizer/strings.json (options steps and assistant
data_description). No GitHub, no earlier rounds.

universe=68 examined=68
