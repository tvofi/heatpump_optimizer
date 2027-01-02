INCOMPLETE
Second read of R13-ONE-ENGINE-END, from the side of the home. Read: handoff-wip/r13-one-engine-end-wip at 3e0d30ef30 (as fetched about 01:01Z, not fetched again), its base 696222f63b, and v12.0.0.
No blocking fault is proven. Item 2 is the one that could be, if confirmed.
"Probe" is the real coordinator with its own stores, two half-hour cycles per setup, at the head and at v12.0.0. The base and main were not run. "Reading" is from the code alone.

## Findings, by weight
1. A zone made in the setup form stands "off" on the card with no reason. Probe; cause by reading.
   - Who: a home whose zones come from the form. The form gives a zone no thermometer of its own: build_groups (zone_answers.py) leaves it as stored, and the top-level Python files of the package only read sensor_entity, none sets it.
   - What happens: two floors, zones saved through build_groups. The row zone_up is "off" with waiting_for empty, in the first cycle and after the second, though the house learner took in one interval between them (60 to 61 samples). v12.0.0 says "settling" there, also without a reason.
   - What should happen: BODY promises "Off, with the same reason on the card", here no_sensor and the zone.
   - Cause: _async_learn_splits (thermal_learning.py, about 1552) returns when split_zones is empty, before watch.hold notes why, so _split_rows (learner_progress.py) has nothing to show. Either could name the missing thermometer.
   - Behind it: the loss split of such a zone cannot learn, since zone_learning.py:81 asks for sensor_entity while the form stores only the rooms. No roster group names this under "sensor_entity", "own thermometer" or "thermometer of its own". Not compared with v12.0.0 or main.
2. Suspicion, not settled: a floor loop inside a zone that answers radiators. Reading.
   - In v12.0.0 the flow temperature the plan writes was capped at 45 degrees in every home with zones. At the head (0d60ae01a8) the cap is 55 when all zones say radiators.
   - A zone has one emitter kind, so a radiator zone with a small floor loop cannot say so, and after the update its floor may get warmer water than before. Not read: what the form tells the person to answer for such a zone.
3. Places the change did not touch that still ask about the house under the zones. Reading; effects followed only where stated.
   - flow_meter.py, house_probe_suggestions: behind a throttling valve, a one-floor home with zones gets its floor-return sensor pre-filled as the return of the whole house, because only two_zone_enabled is asked; two floors get none. Saved as it stands with a house flow sensor, the metered heat rests on one circuit. The person sees the field and can change it.
   - setup_history.py, LiveFigures: single_zone is true for a one-floor home with zones. Its readers were not followed.
   - topology.py, sensor advisor: labels are made without the zones, and the lower-floor thermometer is tied to lower_floor_loss_ratio, which is off with zones. Not read: whether the candidates leave it out there.
   - thermal_learning.py, track_comfort: reads the room, upper and lower temperatures of the house, not each zone. Effect not followed.
4. Dropped: I expected a learned lower-floor split to be lost when the person adds zones, clears them and restarts, as the store then has no loss for that floor. Probe, split 1.35 at 40 samples: it stays 1.35 at 40, at the head and at v12.0.0. Where my reading went wrong was not followed; 100 samples was not run.

## Followed and found right
- Restart of a two-floor home (the control): house level 1.1 at 60 samples and split 1.35 at 40 are kept, head and v12.0.0.
- Zones added, then cleared: level, splits, loss per zone, planned energy and lowest planned temperature are the same at the head and v12.0.0 in every printed digit; only the row in item 1 differs. The learned house loss goes 0.2882, 0.2679, 0.2643 kW/K. Each change of setup pulls it towards the configured figure by its confidence, as the formula says (recomputed by hand), so this is not new.
- Reading of the whole production diff, base to head, 20 files, with 0d60ae01a8, which the first review had not read: zones saved by the v12.0.0 form are still accepted; slabs, tracks and readings of the house against the old code in all slab cases; flow cap and _day_refusal for homes without zones; one freeze reason for all rows in learner_progress_view; the battery reads the slabs of the zones.
- Reading of siblings that handle zones: slab_seed.py (above_room_limit, _slab_circuit), room_source.py (_zone_weights, _residual_weight), and the fit in sysid.py, which refuses several zones with the cause zone_groups.

## Carries of the group
I ran no test against the base; "red on the base" is from the first review.
- Built: a zone set to zero keeps its measured loss (reanchor_zone_losses; its check is red on the base). Night offset and own night target (zone_solver._own_targets), but the form always saves no minimum, so only hand-stored zones have one. Unknown key, weather copies and the "off" row (see item 1). The separability gate stays. The replay closes the circuit (_apply_replay_open, features_model.py 14424-14489); the first review measured only the standing loss of the tank. The check on what the frame hands the zone walk came with the step kernel (83329a034d).
- Forwarded: zone shown by its internal id to R13-NZONE-PUBLISH; two-emitter floor at its nameplate and item 11 to R13-EMITTER-KNOWN; two local optima and the shared continuation to R13-SEAM-OBJECTIVE; solve times to R13-SEAM-SPEED.
- Kept on purpose: ZoneActuationSlot (design r13-per-room-r5, C1). Looks moot by reading: special-case item 3.
- Open, not built: emitter kinds and learners per zone (part 2) and the emitter learner per zone. BODY names neither.
- Not settled: whether a check is red while the floor_kinds condition stands; whether 2e5dbb55d4 closes the direct_limits gap (it looks so, features_surface.py 15863-15873); whether the test of zones saved by the form (features_actuation.py, about 7276-7318) was already on main. BODY is silent on the last two.

## Not read, not run
- Of eight homes only one was walked (two floors, radiators above, floor heating below), in two courses: a plain restart, and zones added then cleared. No sensor lost midway, no other tank or valve, and no store written by v12.0.0 and opened at the head.
- Written but not run: six cycles with no thermometer in the second zone, and with one missing of three.
- Not read: slab_keep.py:75, published_plan.py:107, optimizer.py:4842 and 5107, diagnosis.py:71, other readers of the two flow limits, other callers of buffer_modelled, what slabs() gives sysid.py for a home with zones, and where circulation.py keeps homes with zones out.
Left: the seven other homes, the first day on a store from v12.0.0, item 2 against the text of the form, the unread places above and the three unsettled carries.
