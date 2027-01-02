# D17-s1, round 13: options and options steps

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. README.md, docs/ and strings.json as D17 requires. The round 11 rig.py left in the export was copied as an instrument; no earlier report was read. Helper agents (frugal:scout, frugal:extractor) located code and text; every measurement and judgement is the seat's.

## Method

Each option was saved through its own options page, a new coordinator was built from the entry, and cycles were run. An option that moved nothing was run again in the house or event its help names.

## Findings

### D17-s1-01 (high): "It makes the hot water" leaves the whole hot-water plan on the heat pump

With the hybrid source active, available and hybrid_source_owns_dhw on, the published 24 h plan still gives the heat pump 5.58 kWh for hot water, the same as with the option off, and pump duty control still writes the Hot water mode.

Mechanism: hybrid_source.freeze_fields turns the option into hybrid_owns_dhw, whose only consumers are learning_freeze and the topology text; no planner, solve config or arbiter reads it. In the measured state the freeze itself is not reached either (freeze_reason unreplayed).

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/k_hybrid_dhw.py` gives 5.58 kWh; perturbed (arm on_perturbed: ThermalParameters.dhw_enabled set False while hybrid_source.offered holds, the source is available and the option is on): 0.0.

Control: off 5.58 kWh; source unavailable 5.52 kWh; flat price, option on 5.60 kWh. The defect is that on equals off; it is no price effect.

Property: A heat source option that says another source makes the hot water removes hot-water work from the pump plan, its cost and its commanded mode while that source is available, and hands it back when it is not.

### D17-s1-02 (medium): The space circulation pump is never paused in a house with no heat-curve output

In a warm mild house without a heat-curve output, 24 of 24 half-hour cycles have no space heat planned now or next and the configured circulation pump is paused in 0 of them.

Mechanism: pump_schedule.space_pump_follows reads curve_driven from the action displace_value, which the solve sets for every plan whether or not heat_curve.commanded; an idle plan carries -3.3, so the rail "the heat curve is being driven" always holds. The doc (docs/how-it-works.md, space circulation pump) promises the pause when no heat is planned and the curve is not being driven.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/n_circ.py` gives 0 count; perturbed (arm warm_no_curve_perturbed: space_pump_follows is handed displace_value 0 when heat_curve.commanded(config) is false): 22.

Control: cold house 0 of 7; warm with a curve output 0 of 24 (documented); warm behind valve and buffer tank 24 of 24. The tank-stop path works and hides the defect in houses that have it.

Property: A rail that protects a commanded output counts only while that output is configured and commanded; an uncommanded planned offset is not a driven heat curve.

### D17-s1-03 (medium): With zones, room lift raises the minimum for a room that is exactly at its own target

With zones saved, house sensor, room thermostat and both targets all at 21.0 C, room lift publishes a raise of 0.70 C; the same room without zones gets 0.

Mechanism: The lift subtracts the zone model temperature, not a reading. inputs.read_groups reads a zone only from sensor_entity, which no form writes, so every zone after the first is carried open loop (21.7 C here) although the page was given its room thermometer; the room at target then looks 0.7 C short.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/h_lift.py` gives 0.7 C; perturbed (arm zoned_measured: zone B's stored sensor_entity set to its own room thermostat): 0.

Control: unzoned 0; option off 0; unzoned room 1.5 C short 1.0. The lift works as documented without zones.

Property: A room lift is non-zero only when the room reads further below its own target than the house reads below its target, in every zone layout.

### D17-s1-04 (medium): Recorded hot-water rescues are lost on a restart in summer, and the earlier heating with them

At 18 C outside with 30-min cycles, 3 of 3 booster switch-ons recorded over three days are gone after a restart and the immersion-feedback margin falls from 2.0 to 0.0 C.

Mechanism: pump_signals.record_immersion appends to memory and saves nothing. The event list rides the thermal_learning store, written only when some other learner happens to save; above the heat-loss learner range none does.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/c3b_rescue.py --summer` gives 3 count; perturbed (arm summer_fb_saved: the learned store is saved after each cycle): 0.

Control: 0 of 3 lost in winter; 0 of 3 lost at 12 C (mild12_fb, --summer). 15 incidental saves in three days hide it. The default 6 h arms overstate the loss and are not the finding.

Property: An event the help says is recorded is on disk before the cycle that recorded it ends, whatever the other learners do.

### D17-s1-05 (medium): The assistant page says comfort temperatures are never proposed, but a zone proposal changes them

A pasted reply that proposes 25/24 C for a zone stored at 21/19 C passes the assistant's check and, approved at the review page's defaults, changes 2 stored comfort targets, though the page, README and setup guide say comfort temperatures are never proposed.

Mechanism: zone_answers._SUGGESTED_KEYS and SUGGESTED_RANGES accept day_c and night_c, and assistant.with_zones puts them with their 5-28 C range in the brief whose own rules say 'never propose comfort temperatures'. Nothing compares a proposed target with the stored one. A reply that follows the rule and leaves the targets out drops all 4 stored targets instead, because _one_suggested starts a stored zone from ZoneAnswer's defaults. The house's own comfort temperature is refused as not suggestible.

Evidence: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D17/s1/t_zones.py` gives 2 count; perturbed (day_c and night_c taken out of the accepted zone keys): 0.

Control: the same reply with the zones' own targets 0; the house's own comfort temperature is refused. The review page does show the old and new temperatures, so the change can be seen before it is saved. The 24 h space heating plan goes from 29.4 to 55.3 kWh.

Property: No assistant proposal, zones included, changes or removes a stored comfort target: approving one leaves every zone's day and night target as it was.

`D17-s1-04` above is this round's number; the register's known-open entry with the same id is a different finding (compressor modulation).

## Non-findings

- Page saved at its defaults twice gives the same observables: null_changed=0 (`b_sweep.py --only comfort`)
- 196 of 429 options move a published value, write, issue or store in the first cycle, and again after a restart, in the first full pass; the rest were re-run in the state each names: moved=196, silent=126, refused=15, not rendered=87; second pass (contexts in ctx2.py) moved 38 of 75 (`b_sweep.py --fan --all`)
- The documented direction holds for 70 option rows, weekday/weekend/holiday/away included: weekend and holiday comfort move only on their day, and away wins over the holiday profile: oracle_holds: 48 of 70 in the first run; the 22 others hold after their houses were corrected (25-row and 8-row reruns) (`d_oracle.py --v`)
- System identification arms and steps in a cheap mild night with the option on, and not with it off or on a dear night (C1, C2): running cycles: on 20, off 0, dear night 0; a restart mid-run stands it down (4) (`c2_sysid.py`)
- Backup heater, capacity limited and DHW booster signals pause COP and kW-per-Hz learning while on (C3): cop_samples 11 off, 0 on, for each of the three; samples kept across a restart from the last save (10) (`c3_signals.py`)
- Writes follow duty mode, set-point unit, ceiling, lift, limits, fault hold, no-cooling, persistent curve limits, VVC lead, disinfection, valve kind: e.g. duty control 11 writes, observe 6 (switch only); persistent writes/day 1 gives 0 (`e_writes.py; m_last.py`)
- Frost hold keeps the power switch on in an idle step at -3 C; off, it is switched off: turn_off 0 with it on, 2 with it off (`m_last.py --only frost`)
- The peak tariff does nothing until the month has a recorded peak: documented (docs/how-it-works.md): with 3 stored peaks the hourly maximum falls 5.0 to 2.0 kW (`d_oracle.py --only peak_tariff`)
- Pricing the supply lift acts only above a 35 C supply: documented (docs/configuration.md): supply 42.6 C: COP 1.575 to 1.401; at 24 C no change (`m_last.py --only flow_curve`)
- Every after_save choice does what it says, and 50 assistant proposals reach the entry only from the review page: after_save_ok=23, bad=0; saved 49 plus solar_orientation_factor; null written 0 (`i_saves.py; m_last.py --only assistant`)
- Zone pages, quick setup, pre-fill by prefix and by device, find a setting and factory reset by scope deliver what they say: settings reset keeps the learned COP 0.7, learners reset returns it to 1.0 after a restart (`f_pages.py; p_final.py; q_device.py; m_last.py --only reset`)
- A room thermometer placed in a zone acts through the room lift: 51 keys differ between zone A and zone B (`f_pages.py --only lift`)
- Scenario scale, offset, entity, factor and source change the booked counterfactual only: own 1.327 SEK unchanged; scenario 1.327 to 3.980 at scale 3 (`m_last.py --only scen`)
- Seeded learners and events act: elastic legionella, price prior and risk, snow, capacity curve, peak guard, outage recovery, comfort learning, confidence margins: 14 of 17 rows act; the other 3 act in m_last.py or p_final.py (`l_seeded.py`)
- All 43 options steps render and every menu entry opens: rendered=43 of 43; 11 menus, 0 bad entries (`a_forms.py; p_final.py`)
- The device pre-fill suggests the pump's fault description as a one-entity list, only while the slot is empty; saved, its codes reach the fault log, again after a second restart. The first session's miss was a harness gap: q_device.py's stub sensor had unique id fd1, the integration's ends in _fault_description: faulttext_held=8, failed=0; table row removed: no suggestion; device without the sensor: none (`s_faulttext.py`)
- A zone proposal ticked on the review page saves the same zones, and gives the same plan after a restart, as the same zones entered by hand; unticked it keeps the house or the stored zones; it is not offered without room thermometers, an unusable list writes nothing, and the prompt carries no room id or zone name: zones_held=9, failed=0; plan 32.82 kWh both ways, 33.64 kWh without zones (`t_zones.py`)

## Coverage

- D17.M1: 472 of 472; not reached: none. strings.json help of every option and step tabulated; a_forms.py renders 43 of 43 steps. Two helper agents tabulated the text; the oracles were written from it.
- D17.M2: 472 of 472; not reached: none. The last two, modbus_prefill.heat_pump_fault_text_entities and assistant.zone_groups, are in s_faulttext.py and t_zones.py. 70 rows carry a directional oracle (d_oracle.py); the others test the presence of the named effect (b_sweep, e_writes, f_pages, i_saves, l_seeded, m_last, p_final, q_device), a weaker check than direction.
- D17.M3: 472 of 472; not reached: none. The last two, modbus_prefill.heat_pump_fault_text_entities and assistant.zone_groups, are in s_faulttext.py and t_zones.py. Every arm saves through the options flow and builds a new coordinator from the entry. C4: the section-nested fields are in the enumerator now and were run. C5: holiday and restart exercised for the options; the config-step and config-field rows it names are not cells of this seat. D17-s1-04 (register) and D17-s2-02 were met: r_known.py does not reproduce either in this rig (0 sub-minimum steps; outdoor sensor moves 96 of 96 plan steps), one scenario each, which closes neither.

## Unfinished

None. This report joins two sessions of the seat; the second measured the two options the first had left.

## Leads

- custom_components/heatpump_optimizer/inputs.py `read_groups`: A zone starts from its sensor_entity, which no form writes; every zone after the first runs open loop though the page was given its room thermometers. No doc promises otherwise, so not a finding here.
- custom_components/heatpump_optimizer/strings.json `options.step.zone_group.data_description.zone_rooms`: The help does not say what a zone's thermometers are used for (only the room lift, a pump gate and learning).

## Harnesses

- `dev/audit/rounds/round13/D17/s1/a_forms.py`
- `dev/audit/rounds/round13/D17/s1/b_sweep.py`
- `dev/audit/rounds/round13/D17/s1/c2_sysid.py`
- `dev/audit/rounds/round13/D17/s1/c3_signals.py`
- `dev/audit/rounds/round13/D17/s1/c3b_rescue.py`
- `dev/audit/rounds/round13/D17/s1/ctx.py`
- `dev/audit/rounds/round13/D17/s1/ctx2.py`
- `dev/audit/rounds/round13/D17/s1/d_oracle.py`
- `dev/audit/rounds/round13/D17/s1/e_writes.py`
- `dev/audit/rounds/round13/D17/s1/f_pages.py`
- `dev/audit/rounds/round13/D17/s1/g_zone_rooms.py`
- `dev/audit/rounds/round13/D17/s1/h_lift.py`
- `dev/audit/rounds/round13/D17/s1/i_saves.py`
- `dev/audit/rounds/round13/D17/s1/j_triggers.py`
- `dev/audit/rounds/round13/D17/s1/k_hybrid_dhw.py`
- `dev/audit/rounds/round13/D17/s1/l_seeded.py`
- `dev/audit/rounds/round13/D17/s1/m_last.py`
- `dev/audit/rounds/round13/D17/s1/n_circ.py`
- `dev/audit/rounds/round13/D17/s1/p_final.py`
- `dev/audit/rounds/round13/D17/s1/q_device.py`
- `dev/audit/rounds/round13/D17/s1/r_known.py`
- `dev/audit/rounds/round13/D17/s1/rig.py`
- `dev/audit/rounds/round13/D17/s1/s_faulttext.py`
- `dev/audit/rounds/round13/D17/s1/t_zones.py`
