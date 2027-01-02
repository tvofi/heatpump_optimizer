INCOMPLETE
Second read of R13-ONE-ENGINE-END, from the side of the home. Read and run: handoff-wip/r13-one-engine-end-wip at 3e0d30ef30, its base 696222f63b, v12.0.0. The branch moved to 3f95b09278 while I worked; that step was not read. The lines behind items 1 and 2 are the same there. Files in the step: _at_one_water.CLAMP_DROP.345406fe.json _at_one_water.CLAMP_DROP.5ac69f80.json _at_one_water.CLAMP_DROP.bbab9997.json _at_one_water.CMP_BOUND.95f517eb.json features_surface.py guard_pins.py _held_list.RETURN_DEL.ec97c5c5.json house_plant.py nzone_valve_delivery.RETURN_DEL.a6bf7854.json r12_circulation_tank_stop.py _step_unvalved_1z.GUARD_OFF.10005ca0.json valve_store.py zone_physics.py 
No blocking fault of this change is proven. Item 1 is the heaviest for a person at home and is older than the change.
"Probe" is the real coordinator with its own stores, half-hour cycles, at the head and at v12.0.0. The base and main were not run. "Reading" is from the code alone.

## Findings, by weight
1. Zones made in the setup form: the thermometers placed in them are not read as the temperature of the zone. Probe at the head and v12.0.0; main has the same lines.
   - Who: every home whose zones come from the form.
   - What happens: read_groups (inputs.py:1550) reads a zone after the first only from sensor_entity, and the first zone from the indoor thermometer. The form saves the rooms and leaves sensor_entity empty (seen in the saved zones); nothing in the package sets it, in any of the three trees.
   - Probe: the thermometer of zone two reads 20.0; after each start the current state holds 20.4 for that zone, the indoor reading, and then follows the model. With that thermometer unavailable it starts from the indoor reading in the same way.
   - What should happen: the form calls them "Room thermometers in this zone", so the zone should start from them, or the form should say they are not used for this.
   - Not measured: how much colder a cool second zone gets. Not followed: what else uses the rooms of a zone. No roster group names this under "sensor_entity", "own thermometer" or "thermometer of its own".
2. The same zones stand "off" on the card with no reason. Probe; this is a promise of the change.
   - BODY promises "Off, with the same reason on the card". The row zone_up is "off" with waiting_for empty after six cycles, after a restart, and on a store from v12.0.0. v12.0.0 itself says "settling", also without a reason.
   - Cause: _async_learn_splits (thermal_learning.py, about 1555) returns when split_zones is empty, before the reason is noted; held_groups() is empty after the six cycles. So the loss split of such a zone cannot learn either (zone_learning.py:81).
   - The tests I found hand the reason to the row themselves (features_model.py:16983, guard_pins.py:19924), so they stay green. Cure to weigh: name the missing thermometer before that return.
3. Suspicion, by reading: a floor loop inside a zone answered as radiators. _written_flow_cap (valve_store.py:999) gives 45 degrees when a zone behind the valve is a floor, else 55. In v12.0.0 every home with zones had 45. A zone has one emitter kind, and the form asks only "What heats it", with no word on a zone with both. Such a home may get warmer water in its floor after the update.
4. Places the change did not touch that still ask about the house under the zones. Reading.
   - flow_meter.py, house_probe_suggestions: behind a throttling valve, a one-floor home with zones gets its floor-return sensor pre-filled as the return of the whole house, since only two_zone_enabled is asked; two floors get none. Saved with a house flow sensor, the metered heat rests on one circuit. The person can change the field.
   - setup_history.py:252: single_zone is true for a one-floor home with zones, so setup_check.py:518 does not skip it as it skips two floors. What the check then says was not read.
   - topology.py, sensor advisor: labels are made without the zones, and the lower-floor thermometer is tied to lower_floor_loss_ratio, which is off with zones. Not read: whether the candidates leave it out there.
   - thermal_learning.py, track_comfort: reads the temperatures of the house, not of each zone. Effect not followed.
5. Dropped: I expected a learned lower-floor split to be lost when the person adds zones, clears them and restarts. Probe, split 1.35 at 40 samples: kept, at the head and at v12.0.0. 100 samples was not run.

## Followed and found right
- The update: a store written by v12.0.0 with learned figures (house 1.1 at 200 samples, zone two 1.25 at 80), opened at the head and at v12.0.0, two cycles and two more with the thermometer of zone two lost. Learned figures are kept, and every printed figure is the same in both, planned energy and zone temperatures included; only the row in item 2 differs.
- Restart of a two-floor home: house level 1.1 at 60 samples and split 1.35 at 40 are kept, both trees.
- Zones added, then cleared: same figures in both trees. The learned house loss goes 0.2882, 0.2679, 0.2643 kW/K; each change of setup pulls it towards the configured figure by its confidence, as the formula says (recomputed by hand), so this is not new.
- Reading of the whole production diff, base to 3e0d30ef30, 20 files, with 0d60ae01a8, which the first review had not read: zones saved by the v12.0.0 form are still accepted; slabs, tracks and readings of the house against the old code; flow cap and _day_refusal for homes without zones; one freeze reason for all rows; the battery reads the slabs of the zones.
- Reading of siblings that handle zones: slab_seed.py, room_source.py (_zone_weights, _residual_weight), and the fit in sysid.py, which refuses several zones with the cause zone_groups.

## Carries of the group
I ran no test against the base; "red on the base" is from the first review.
- Built: a zone set to zero keeps its measured loss (reanchor_zone_losses; its check is red on the base). Night offset and own night target (zone_solver._own_targets), but the form always saves no minimum, so only hand-stored zones have one. Unknown key, weather copies and the "off" row (see item 2). The separability gate stays. The replay closes the circuit (_apply_replay_open); the first review measured only the standing loss of the tank. The check on what the frame hands the zone walk came with the step kernel (83329a034d).
- Forwarded: zone shown by its internal id to R13-NZONE-PUBLISH; two-emitter floor at its nameplate and item 11 to R13-EMITTER-KNOWN; two local optima and the shared continuation to R13-SEAM-OBJECTIVE; solve times to R13-SEAM-SPEED.
- Kept on purpose: ZoneActuationSlot (design r13-per-room-r5, C1). Looks moot by reading: special-case item 3.
- Open, not built: emitter kinds and learners per zone (part 2) and the emitter learner per zone. BODY names neither.
- Not settled: whether a check is red while the floor_kinds condition stands; whether 2e5dbb55d4 closes the direct_limits gap (it looks so, features_surface.py 15863-15873); whether the test of zones saved by the form (features_actuation.py, about 7276-7318) was already on main.

## Not read, not run
- Two of eight homes were walked: two floors, and the same house with two zones from the form. No other tank, valve or emitter mix, no day with 23 or 25 hours, no quarter without a price.
- Not read: slab_keep.py:75, published_plan.py:107, optimizer.py:4842 and 5107, diagnosis.py:71, other callers of buffer_modelled, what slabs() gives sysid.py for a home with zones, where circulation.py keeps homes with zones out.
Left: the step to 3f95b09278, the six other homes, the cost of item 1 in a cool second zone, the unread places above and the three unsettled carries.
