# svcA — D17 services slice (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674)

Enumerator: `python3 tools/audit/enumerate.py d17-features --kind service` (18 lines); my items: 9.
Exposure: read README.md, docs/configuration.md (Services), docs/automations.md, strings.json, services.yaml.

Oracles written from docs before reading handlers (recorded here first):
- apply_manual_plan: after the call, solved plan has space power 0 outside given space_slots and dhw 0 in an empty dhw_slots list within the window; plan sensors carry `manual_override` with expiry; override persists across restart until expiry (strings.json services.apply_manual_plan.description; README.md:923-929; docs/automations.md:107).
- apply_schedule: entry config (data|options) holds every passed field after the call, entry reloads, a coordinator built from the entry plans with them (strings services.apply_schedule; docs/configuration.md:1895).
- apply_topology: entry config holds layout key + positions; dhw=false => tank not planned; wood toggles wood; incompatible layout refused (strings services.apply_topology; docs/configuration.md:1931).
- assign_entity: entry config key set to entity_id, '' clears; manual_setpoint stored for mixing_valve_target_entity only; nonexistent entity / wrong domain refused (strings services.assign_entity; docs/configuration.md:1909).
- clear_manual_plan: override gone immediately (coordinator, store, manual_override attribute) (strings services.clear_manual_plan; docs/configuration.md:1948).
- debug_collect: start sets the option on + reload; stop ends now; status returns cycles+size (strings services.debug_collect; docs/configuration.md:1973).
- diagnose_interval: returns attribution and publishes it on Prediction Accuracy sensor (strings services.diagnose_interval; docs/configuration.md:1971).
- export_tuning_brief: returns {brief, prompt, entry_id}, nothing written (strings services.export_tuning_brief; docs/configuration.md:2004).
- factory_reset: scope reset to defaults, wiring kept, snapshot first, restore_learned_snapshot undoes, reload+plan, answers entry+scope; unload refused => fails, nothing changed (strings services.factory_reset; docs/configuration.md:1966).

## Per item
(filled in below as each item completes)

### apply_manual_plan
- Documented effect: "Pin exactly when space heating and hot water run for the next 20 hours ... fixes the actual run slots until the override expires; ... any slot that had to be released is reported in the manual_override attribute" (strings.json services.apply_manual_plan.description; README.md:923-929).
- Oracle: with space_slots [] the actuated action is off in the window unless a release is reported; manual_override present until expiry; survives reload.
- Ran: scratch end-to-end rig (real coordinator via ha_setup_entry, services through FakeServices schema, real asyncio tasks so store loads run), modes auto/economy/comfort/boost/off + away; reload in between.
- Verdict: FINDING D17-k3-svcA-1 (comfort/boost ignore pins while manual_override reports active, no releases). Harness out/harnesses/svcA_manual_fixed_mode.py: baseline comfort=1 boost=1 auto=0; --perturb 0/0/0.
- DHW channel (../out/svcA_scratch/t16.py, auto): dhw_slots [10h-11h] -> 4/4 pinned steps charge, 18 outside steps charge with 45 safety releases listed; dhw_slots [] -> 17 steps charge with 66 releases listed; with away on: 4/4 inside, 1 outside, 0 releases. Holds as documented (releases reported).
- Non-findings: persistence across reload holds (manual_plan present after unload+setup with real task scheduling: True in all 6 runs); auto: 8/8 pinned-on steps run, pinned-off steps run only with safety releases listed (56-81 released); economy: 1 step outside slots; away: honoured. Harness gap noted: FakeHass.async_create_task closes coroutines, so a restart test on bare FakeHass reports the override lost (false lead) — must schedule real tasks.

### clear_manual_plan
- Documented effect: "Remove any manual plan override immediately, so planning reverts to fully automatic" (strings.json services.clear_manual_plan.description; docs/configuration.md:1948).
- Oracle: after the call manual_override null, schedule reverts, store empty (no override after reload).
- Ran: ../out/svcA_scratch/t4.py (scratch rig): apply space_slots [4h-6h] then clear. Within the request-refresh debouncer cooldown (10 s, same as upstream) the published payload still shows the override; after the cooldown the refresh lands: schedule (outside, inside) (28,8) -> (32,4) = the pre-apply automatic (28/32 ±rolling), manual_plan False; after reload override None.
- Verdict: NON-FINDING (effect lands within the 10 s debouncer cooldown; persistent).

### apply_schedule
- Documented effect: writes the ten schedule fields into the configuration and reloads, so the next plan uses them; windows canonicalised; on an entry with no hot water the three DHW keys are validated but not stored; silent fraction below 0.6 raised to 0.6 (strings.json services.apply_schedule.*; docs/configuration.md:1895-1907).
- Oracle: entry options hold the values; after update-listener reload the coordinator config/payload carry them; an off window zeroes planned power inside it, following its day selector.
- Ran: ../out/svcA_scratch/t5.py (all ten fields, DHW and no-DHW entry, async_update_options -> reload requested ['e1'], unload+setup) and t6.py (quiet_off_windows with weekend/weekdays selectors on a Saturday, prices cheap 18-23 local).
- Verdict: NON-FINDING. Numbers: after reload day 8/20, comfort_day 22.5, target 21.5 (opt target_temp 21.5), dhw 55/45, dhw_windows '06:00-08:00' in payload, silent '00:00-06:00, 22:00-24:00', fraction stored 0.4 (raised to 0.6 at use: quiet_windows.silent_cap_kw max(fraction, CAPACITY_FLOOR_FRACTION)); no-DHW entry: dhw keys not stored, dhw_enabled False. Off windows, Saturday 18-23 local planned-on steps of 20: 'weekend ...'=0, '18:00-23:00'=0, 'weekdays ...'=17, ''=17 (null).

### debug_collect
- Documented effect: start turns the collection option on (reload) or clears a finished collection and begins again; stop ends it now; status returns cycles held and size (strings.json services.debug_collect; docs/configuration.md:1973).
- Oracle: status rows grow after start+reload+cycles; stop freezes them (final) and survives a reload; start after a finished collection restarts from 0.
- Ran: ../out/svcA_scratch/t8.py (service through schema, async_update_options -> reload requested ['e1'], unload+setup, cycles).
- Verdict: NON-FINDING. status0 rows 0 active False; after start+reload+3 cycles rows 5 bytes 87233 active; stop -> final True rows 5; +2 cycles rows 5; after reload +2 cycles rows 5 final True; start again -> rows 0 then 3 after 2 cycles.

### assign_entity
- Documented effect: assigns or clears one optional sensor slot, writing what the options pages write (reload); entity must exist and have an accepted domain; manual_setpoint stored only for mixing_valve_target_entity, 0 = top of comfort band; a changed indoor / lower-floor sensor resets the learner fitted on it (strings.json services.assign_entity; docs/configuration.md:1909-1929, 1960-1964).
- Oracle: options key == entity (None on clear); reading reaches the payload after reload and leaves it on clear; refusals for missing / wrong domain; heat-loss scale voided on an indoor swap and kept on an outdoor swap.
- Ran: ../out/svcA_scratch/t9.py (service through schema, async_update_options, unload+setup, cycles).
- Verdict: NON-FINDING. buffer_tank_temperature payload 40.0 (model default) -> assign sensor.buf (47) -> 47.0 -> clear -> 40.0, options None; sensor.nope refused (assign_entity_missing); switch.x refused (wrong domain); manual_setpoint 19.5 stored on the valve slot, not written for buffer slot; learner: scale 1.3/50 samples -> indoor swap 1.0/0, outdoor swap 1.3/50.

### apply_topology
- Documented effect: stores the snapped layout and cosmetic positions; only layouts this configuration can honour are accepted; dhw/wood switch the tanks on/off alongside the layout (strings.json services.apply_topology.*; docs/configuration.md:1931-1938, layout table 1755-1761).
- Oracle: a call is accepted iff the configuration resulting from it honours the layout; the reloaded model resolves the stored layout; a wood off->on round trip restores the starting state.
- Ran: ../out/svcA_scratch/t7.py, then out/harnesses/svcA_topology_toggle_order.py.
- Verdict: FINDING D17-k3-svcA-2. baseline mismatches=3, round trip two_tank_4way -> single_tank_valve; --perturb mismatches=0, round trip stays two_tank_4way.
- Non-findings: layout key + positions stored in options (response {'layout': key}); invalid layout without toggles refused with the requirement text.
- dhw toggle (../out/svcA_scratch/t10.py): tank entry dhw:false -> dhw_enabled True->False (params False); no-tank entry dhw:true -> False->True, volume seeded 200.0. Holds.

### diagnose_interval
- Documented effect: re-runs the settled interval swapping realised inputs one at a time, reports each swap's share and the unexplained rest; result published on Prediction Accuracy and returned (strings.json services.diagnose_interval; docs/configuration.md:1971).
- Oracle: response carries predicted/actual/residual/contributions/unexplained; the Prediction Accuracy sensor's last_diagnosis attribute equals it; a changed realised outdoor temperature produces an outdoor_temp contribution.
- Ran: ../out/svcA_scratch/t11.py, t12.py (pending prediction aged 30 min to stand for an elapsed interval, outdoor -3 -> +4, power sensor 0.3 kW).
- Verdict: NON-FINDING. Before any settled interval: {'e1': None}, sensor unavailable. After: response {'predicted': 20.87, 'actual': 21.0, 'residual': 0.125, 'contributions': {'outdoor_temp': 0.053}, 'unexplained': 0.072}; PredictionAccuracySensor available, attribute last_diagnosis identical. Power swap below the 0.005 °C publication threshold (diagnosis.py attribute).

### export_tuning_brief
- Documented effect: returns the redacted brief and prompt (brief, prompt, entry_id) without modifying any option, entity or store (strings.json services.export_tuning_brief; docs/configuration.md:2004).
- Oracle: response keys {brief, prompt, entry_id}; store disk, entry data/options, update/reload logs, entity states and the live optimization config byte-identical before/after.
- Ran: ../out/svcA_scratch/t13.py (one DHW entry after a full cycle, background tasks drained).
- Verdict: NON-FINDING. keys ['brief','entry_id','prompt'], prompt 6423 chars; disk/options/data/updated/reloaded/states/opt_config all unchanged; none of the configured entity ids appear in the response. Not measured: the multi-entry refusal (read only: services._assistant_target_entry).

### factory_reset
- Documented effect: returns one entry's settings, learned values or both to a fresh install, keeping sensors/assigned entities, topology, price source and main fuse; snapshot first, restore_learned_snapshot undoes it; reloads and plans straight away; answers entry+scope (strings.json services.factory_reset; docs/configuration.md:1966-1970).
- Oracle: per scope, the dropped keys read default and kept keys survive, learned heat-loss scale 1.0/0 for learners/both, a new coordinator plans, restore brings both back.
- Ran: ../out/svcA_scratch/t14.py with hass.config_entries.async_unload/async_setup wired to the real unload/setup.
- Verdict: NON-FINDING. settings: target/comfort/dhw/day_start/loss coefficient -> defaults, indoor/price source/price entity/main_fuse_amperes kept, dhw_enabled pinned True, learned scale re-anchored 1.3 -> 1.74 (same learned total loss against the default coefficient); learners: settings kept, scale 1.0/0; both: both; response {'reset': 'e1', 'scope': ...}; new coordinator, optimization_status optimal; after 2 more cycles restore_learned_snapshot -> settings back and scale 1.3/50 in all three scopes. The unload-refused path is pinned by tests/features.py R10-FACTORY-RESET (not re-run). Note for D6: dhw_tank_volume (180 -> default) is dropped as a setting while the docs list the "tank ... layout" as kept; presence is kept, size is not.

- apply_schedule weekly windows (../out/svcA_scratch/t17.py, Saturday 16:08): 'weekdays 06-07, weekend 12-13' -> next window 19.86 h (Sunday 12:00); swapped spec -> 13.86 h. Day selectors honoured.

## Summary
Examined 9/9 (apply_manual_plan, apply_schedule, apply_topology, assign_entity, clear_manual_plan, debug_collect, diagnose_interval, export_tuning_brief, factory_reset). Findings 2 (D17-k3-svcA-1 apply_manual_plan, D17-k3-svcA-2 apply_topology). Non-findings 7. Not reached 0.
Coverage row: enumerator `python3 tools/audit/enumerate.py d17-features --kind service`, universe 18, this seat's slice 9, examined 9, not_reached [] (the other 9 services belong to sibling seats).

Harnesses: out/harnesses/svcA_manual_fixed_mode.py, out/harnesses/svcA_topology_toggle_order.py. Scratch drivers (non-finding evidence): out/svcA_scratch/rig.py, t3-t17.py, run as `PYTHONPATH=tests/hastub python3 ../out/svcA_scratch/tN.py ../out/svcA_scratch` from the worktree root.

## Harness gaps met (not findings)
- tests/harness.py FakeHass.async_create_task closes the coroutine, so the coordinator's `_spawn`ed store loads never run: a restart test on bare FakeHass shows the manual plan "lost". Drive real tasks.
- FakeBus has no async_fire; the notifier raises on a manual-plan release event under FakeHass.
- FakeConfigEntries.async_update_entry does not fire the update listener and async_reload/async_unload/async_setup only record; config-writing services need the reload emulated (done here with ha_unload_entry + ha_setup_entry).

## Leads (not findings)
- D4/D6, sensor payload `dhw_windows` (coordinator `_build_data_dict`): a weekly spec ('weekdays 06:00-07:00, weekend 12:00-13:00') is published flattened as '06:00-07:00, 12:00-13:00' while planning honours the selectors; a reader of the attribute sees both windows every day.
- D6, docs/configuration.md:1966 / strings.json services.factory_reset: "tank ... layout ... kept" while entry_config.FACTORY_KEPT drops dhw_tank_volume (180 -> default 200 after a settings reset).
- D1/D17, sensor.PredictionAccuracySensor: diagnosis can exist (coordinator `_settle_interval_diag` runs even when `_accuracy_freeze_allows_sample` skips the sample) while temperature_mae is None, making the sensor unavailable and the published last_diagnosis invisible (HA hides attributes of unavailable entities); first-interval corner only, not measured.
- D16/D0, manual plan DHW forced off (t16): a 20 h `dhw_slots: []` on a 180 L tank at 50 °C releases 66 of 79 steps and plans 17 charging steps, about as many as automatic; whether the release is over-eager is a value question for D16.
- D17 sibling (apply_manual_plan seam): the same fixed-mode bypass presumably affects the DHW channel; only space was measured.
