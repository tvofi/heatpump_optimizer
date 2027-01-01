# verify-D17-2: audit round 13, dimension D17

13 findings: 6 verify, 7 weaken, 0 refute, 0 unresolved.

Every finder harness was re-run from the baseline root with CPython 3.14.7, four at a time on 4 cores (`v1_reruns.sh`, outputs in `v1/`); load1 was 3.6 to 4.8 and thread_factor 1.000 to 1.002. No number here is a timing.
My own harnesses are the `v2_*.py` files (outputs in `v2/`, `v2_all.sh` runs a list). They set the entry up through the finder's `rig.py`, and the blueprints through its `bp.py`, so they share that scaffolding; houses, clocks, arms and metrics are mine. Jinja came from bp.py's private install.
Helpers located code and quoted it; the runs, readings and votes are mine.

## D17-s3-01: verify, medium

- Metric: V1: kWh of space heat planned in the first 4 h of an all-off request, mean of 6 houses. V2: hours between the first planned heat of a 20 h all-off request and the longest all-off request (4 h steps) that is planned with 0 kWh and never under the 19 C floor.
- Method: h_findings.py F1 (+ --perturb); own v2_01_pin.py: 22 C house, -5 C out, three price shapes, expiries 4/8/12/16/20 h and the default.
- Reproduced (V1): 8.264 kWh; perturbed 0.417; null 0.0
- Independent (V2): early release 7.0 / 5.5 / 2.0 h (mean 4.8)
- Attacks: Perturbation moves 8.264 -> 0.417 (down, as stated). Null control 0.0 kWh in all 6 cells at 4 h off. Leave-one-out 1.557..14.279, best dropped 7.061. Mine: 8 h off is feasible in all three price shapes (coldest 19.87 C), yet the 20 h request heats from hour 1.0 (cheap now), 2.5 (flat), 6.0 (dear now): 7.0/5.5/2.0 h early, mean 4.8, largest dropped 3.75. At 12 h nothing is released, at 16 h every slot back to now (65 of 65). Deliberate? The docstring of _safety_release_steps argues for freeing 'the run-up, not just the final step'; it frees far more than a run-up. Reach: the card sends no expires_at, so every card plan uses the 20 h default, which reproduced it (first heat hour 1.0, 81 slots released). What stops it: nothing automatic; released slots are listed in manual_override and a short expires_at avoids it. The house stays warm and only the user's cheap/quiet timing is lost: medium.
- Reachable: yes: apply_manual_plan through its schema and the card's own payload; no diverging stub symbol on the path
- Class: new (no near class in bugclasses.json)
- Seam rule enumerates: yes for the release rule: 6 lines, both channels' calls at optimizer.py:5144-5145; it does not show the wholesale abandon after the repair rounds (optimizer.py:4597), which drops pins as well

## D17-s3-02: weaken, low

- Metric: V1: mean K between max(15, floor-1.5) and the room at which the block is held off, floors 18-20. V2: the same gap at floors 17/19/21 read from the commanded power; and the room after the longest block there is (8 h).
- Method: h_findings.py F2 (+ --perturb); own v2_02_floor.py block/reach/economy.
- Reproduced (V1): 2.25 K; perturbed 0.3
- Independent (V2): 2.25 K mean (0.25/2.25/4.25); 0.4 and 1.4 K under the economy floor after 8 h in 2 of 4 cells
- Attacks: Perturbation 2.25 -> 0.3 (down). Leave-one-out 1.25..3.25, best dropped 2.0. Mine: release at 15.25 C at every floor, gap 0.25/2.25/4.25 K, mean 2.25: the release does not follow the setting. It is partly a grid artefact: the gap is floor-1.5-15.25, so the mean is the choice of floors. Consequence: free cooling for the full 8 h ends at 18.9 C (from 21 at -5 C) and 17.9 C (from 21 at -15 C), above the 17.5 C economy floor; only a house already at its 19 C floor gets under it (17.1 and 16.1 C). A switch block lasts 2 h. So the promised floor is missed in 2 of 4 cold cells, by 0.4 and 1.4 K, after an 8 h block the user asked for; the dashboard document says only 'a room at floor'. The cold-weather hold-off was not what released it in my runs. Low: README wording or one constant.
- Reachable: yes through switch.block_space; a room under the economy floor needs a block longer than the switch's 2 h or a house already at its floor
- Class: P2
- Seam rule enumerates: yes: 9 lines, the one divergent reader (boost.py:1160) beside the two that follow the setting (optimizer.py:2844, zone_solver.py:108)

## D17-s3-03: weaken, medium

- Metric: V1: kWh added to Total energy over a 2 h boost in Off. V2: kWh and SEK added over a 60 min boost in Off with every pump entity's state unchanged, per kind of power meter.
- Method: h_findings.py F3 (+ --perturb); own v2_03_off.py, six arms.
- Reproduced (V1): 10.0 kWh, 10.0 SEK, 0 writes; perturbed 0.0
- Independent (V2): 5.0 kWh / 10.0 SEK per boosted hour without a meter; 0.075 kWh with one
- Attacks: Perturbation 10.0 -> 0.0. Null: Off without a boost books 0. Mine, 60 min at 2.0/kWh: no meter 5.0 kWh and 10.0 SEK, unavailable meter the same, hot water 4.0 kWh, across a restart 5.0 kWh, 0 pump writes and no pump state changed in all. A working meter (0.05 kW) books only the metered 0.075 kWh, though the power sensor still reads 5.0 kW and the action 'boost'. What the house does wrong: nothing is heated although the switch reads on; how often: only when someone boosts an optimizer they switched off; what stops it: a power meter stops the false energy and cost, and the boost ends by itself (at most 8 h). The false kWh stay in the totals. Published value wrong but bounded and user-provoked: medium, not high.
- Reachable: yes: the switch and set_boost both accept the press in Off (refused=None); no boost switch checks MODE_OFF
- Class: new
- Seam rule enumerates: partly: 15 lines show every overlay and adopt seam, but not the two that make the fault: _apply_action's early return in Off and _accumulate_energy's planned fallback

## D17-s3-04: verify, medium

- Metric: V1: modes of {comfort, boost} where the switch is on, Away Mode off and nothing fell. V2: kWh commanded in the 3 h after switch.away is turned on, in each of the five modes.
- Method: h_findings.py F4 (+ --perturb); own v2_04_away.py.
- Reproduced (V1): 2; perturbed 0
- Independent (V2): comfort 10.5 kWh and boost 15.0 kWh in 3 h away; auto and economy 0.0
- Attacks: Perturbation (Auto) 2 -> 0. Mine: comfort 10.5 kWh and boost 15.0 kWh commanded in 3 h away, set-points 21.0 and 23.0 C unmoved, sensor off while the switch is on; auto and economy 0.0 kWh, set-points 16.0 and 15.0 C. In off the switch and sensor also disagree, harmlessly. Documents: none limits Away to some modes. What the house does wrong: it heats an empty house at comfort temperature for the whole trip. What stops it: nothing but noticing that the Away Mode sensor stays off; switching to Auto cures it. Comfort is a deliberate fixed mode, so the workaround is one step: medium stands.
- Reachable: yes: switch.away in real Home Assistant, no stub symbol involved
- Class: N-dead-input
- Seam rule enumerates: partly: 5 lines show both functions; the switch, the set_away service and the presence and calendar inputs that feed the same state are outside it

## D17-s3-05: verify, medium

- Metric: V1: receipt events fired less messages sent, 3 month ends. V2: the same over four update intervals and two time zones, and the share of the day in which a receipt would be sent.
- Method: h_findings.py F5 (+ --perturb); own v2_05_06_75_blueprints.py receipt/sweep.
- Reproduced (V1): 3 of 3 lost; perturbed 0
- Independent (V2): 4 of 4 lost; sendable 60 of 96 quarter-hours
- Attacks: Perturbation 3 -> 0. Mine: intervals 5/15/30/60 min, UTC and Europe/Stockholm: fired 00:02, 00:07, 00:22, 00:52, sent 0 of 4; a receipt is sent in 60 of 96 quarter-hours, 07:00 to 21:45, and the event never falls there unless Home Assistant was down over midnight. Attack: the blueprint does say that an event in quiet hours is dropped, so the drop is documented; the certainty that the receipt always falls there is not, and notify_receipt is on by default. The event-to-message step ran in the finder's small blueprint engine, not in Home Assistant. What stops it: turning quiet hours off, or the receipt sensor itself. A feature on by default that cannot deliver, with a workaround: medium.
- Reachable: yes: local midnight month close on the coordinator's own cycle; template logic uses only now and time comparison
- Class: new
- Seam rule enumerates: yes: 4 lines, every event the quiet gate holds; the receipt is the one tied to midnight

## D17-s3-06: verify, low

- Metric: V1: notifications beyond the first for one override over 3 reloads. V2: the same over 3 apply_schedule edits, each of which reloads the entry.
- Method: h_findings.py F6 (+ --perturb); own v2_05_06_75_blueprints.py reload.
- Reproduced (V1): 3; perturbed 0
- Independent (V2): 3 repeats in 3 schedule edits; null 0
- Attacks: Perturbation 3 -> 0. Null: 3 solves without a reload 0. Mine: 3 schedule edits give 3 repeats. Each is one persistent notification with the same text, and a reload needs a settings change: low. The unavailable state in between is Home Assistant's own on unload; I modelled it with the restored attribute and no manual_override, the engine is not the real one. D17-s3-75 is the same condition failing the other way; D17-s3-74 is a different producer.
- Reachable: yes: any options save reloads the entry; the state in between is modelled, not taken from a running Home Assistant
- Class: new (nearest: none for a return from unavailable)
- Seam rule enumerates: yes: 5 lines in 2 blueprints, the guarded one and the unguarded one

## D17-s3-07: verify, medium

- Metric: V1: K the planned 10-21 h room moves for target 19.5 -> 22.5. V2: K of planned mean room over the horizon per K of target_temperature, at the default comfort weight.
- Method: h_findings.py F7 (+ --perturb); own v2_07_target.py.
- Reproduced (V1): 0.003 K; control 1.58 K; perturbed 1.58
- Independent (V2): -0.001 K/K (auto), 0.004 K/K (economy); control 0.28 K/K
- Attacks: Perturbation 0.003 -> 1.58 (up). Mine: apply_schedule -0.001 K/K in auto, 0.004 in economy; the thermostat -0.001 in auto; comfort_temp_day alone 0.28 K/K over the whole horizon (control); in comfort mode the set-point follows by 2.0 K for 2.0 K. So the field holds only in Comfort. The options text already says the plan aims elsewhere; the service text says 'Indoor temperature the plan holds'. What the household meets: a schedule or thermostat change that does nothing in the default mode, silently; the cure is comfort_temp_day. Medium as a dead control; the cheapest fix is the text.
- Reachable: yes: the service through its schema and the climate entity's own method
- Class: I5 for the service text; N-dead-input if the thermostat is counted
- Seam rule enumerates: no: 8 lines, two of them another service's target_temp; climate.py, which has the same effect, is not in it

## D17-s3-71: weaken, low

- Metric: V1: unmeasured-tank scenarios (of 2) in which the block is held off on a bare coordinator. V2: share of 48 half-hour cycles at which Block DHW would be held off as 'tank at its minimum' on a running entry without a tank sensor, and the cycles held off in a 2 h block pressed right after a start in the evening window.
- Method: h6_finding_probes.py f71; own v2_71_tank.py (8 arms) and v2_71b_probe.py (10 arms, 3 perturbed).
- Reproduced (V1): 2 of 2; perturbed 0
- Independent (V2): 0 of 48 cycles on a running entry (3 modes); 2 of 4 right after a start
- Attacks: Perturbation 2 -> 0. Mine on a full entry: no sensor 0 of 48 cycles held off in auto, in economy and in comfort; block pressed after 3 h running without a sensor or with it unavailable 0 of 4 held off; set_boost(all, block) supply on in 0 of 14 cycles. The claimed constant default is not what a running entry compares: without a reading the tank is seeded from the last plan or a kept estimate (43.8 to 55.0 C over the day), and the assumed minimum 45.0 C stands only until the first plan. Right after a start inside 17-22 h: held off 2 of 4 cycles, hot water commanded 2 of 4 against the block, then it holds. Perturbed (my comfort arm) 2 -> 0. Controls: measured 54 C 0, measured 45 C 4 of 4 as documented. So real, but for about an hour after a restart or an entry reload in a hot-water window, and the switch gives the reason. The finder's harness never ran a cycle. Not high: low. D17-s3-02 is the same hold-off on the space side, another fault.
- Reachable: only in the first cycles after a start or reload, inside a demand window; not in steady running
- Class: P2
- Seam rule enumerates: yes, broadly: 17 lines, of which boost.py:1143 is the only hold-off reader

## D17-s3-72: weaken, low

- Metric: V1: mixed house+zone calls accepted on an auto one-zone entry. V2: K and kWh the plan moves for house_thermal_mass 15 vs 60 in the mixed call, and whether two legal calls in sequence leave the same stored configuration.
- Method: h6_finding_probes.py f72; own v2_72_zones.py.
- Reproduced (V1): 1; perturbed 0
- Independent (V2): 0.0 K and 0.0 kWh for 15 vs 60; sequence leaves the same configuration
- Attacks: Perturbation 1 -> 0. Mine: the mixed call is accepted and flips the entry to two zones; its house_thermal_mass then moves the plan by 0.0 K and 0.0 kWh, against 0.938 K on one zone, so that half is acknowledged and dead, which is what the guard exists to refuse. Attack: house first and upper floor second are both accepted and leave the identical configuration; the upper-floor field alone flips the zones too, by the documented design. So the gap adds one silently useless field to one unusual admin call and nothing the legal path does not. Low.
- Reachable: yes: a service call by an administrator that names both models' fields
- Class: P2
- Seam rule enumerates: yes: 3 lines, the two guards and the import

## D17-s3-73: weaken, low

- Metric: V1: min/max mismatches between selector and schema for two fields. V2: number selectors whose own min or max the schema refuses; and buffer_cooling_rate requests stored as another value, over 4 tank volumes and 3 requests.
- Method: h6_finding_probes.py f73 and h1_services_schema_and_auth.py; own v2_73_bounds.py.
- Reproduced (V1): 4; perturbed 3
- Independent (V2): 0 of 49 form values refused; 8 of 12 buffer rates silently changed
- Attacks: Perturbation 4 -> 3, as stated, but it edits the number the harness compares and no production symbol; the judge may void that half. Mine: 0 of 49 number selectors can send a value the schema refuses; 8 are narrower than some schema that takes the field (my match is by field name over all schemas), set_boost's duration among them. A form narrower than the service is a usual choice, not a fault, so the bounds half fails by consequence. The other half stands and is the real defect: buffer_cooling_rate 6.0, the form's own example, is stored as 3.167, 2.232, 1.548 and 1.140 at 35, 100, 300 and 750 L with no error; 8 of 12 requests were silently changed. It concerns one tuning field that the learner overwrites: low.
- Reachable: yes: the clip through the real service; the bound mismatch only for a caller outside the form
- Class: I4 for the bounds; the silent clip is new
- Seam rule enumerates: partly: h1 lists 4 bound mismatches and does not see the clip, which lives in thermal_learning._apply_buffer_rate

## D17-s3-74: weaken, low

- Metric: V1: repeat events after a payload without the key, fed to Notifier by hand. V2: repeat manual_plan_released events on the bus for one override through the real coordinator and listener, per trigger.
- Method: h6_finding_probes.py f74 and h5_deep_edge_cases.py; own v2_74_rearm.py (+ --perturb).
- Reproduced (V1): 1; perturbed 0
- Independent (V2): 1 repeat per off/auto round trip; 0 on reload, missing prices and null
- Attacks: Perturbation 1 -> 0. Mine: mode off and back to auto 1 repeat, perturbed 0; null 0; two cycles without prices 0; entry reload 0. The key is missing only when no override is active, and off is documented to report none, so the repeat follows a mode round trip under a still running override: one extra event (and one push) per round trip. A restart also repeats once, but it does so under the perturbation too, so it is not this mechanism; whether that is the rig's abrupt stop or the store I could not separate. Workaround none needed, harm one message: low. D17-s3-06 has the same symptom from another producer.
- Reachable: yes, by one route: off and back while the override runs
- Class: P2
- Seam rule enumerates: yes: 10 lines, all five detectors beside each other

## D17-s3-75: verify, low

- Metric: V1: 1 if the slots change at one expires_at and no notification is sent. V2: notifications sent when an override is replaced, with the same explicit expiry, with the default expiry 10 min later, and with the default expiry at the same instant.
- Method: h6_finding_probes.py f75 (its template fallback ran, no Jinja in this box's environment); own v2_05_06_75_blueprints.py replace, rendered by Jinja through the finder's bp.py.
- Reproduced (V1): 1; perturbed 0
- Independent (V2): 0 of 1 notified at the same explicit expiry; 1 of 1 at the default expiry
- Attacks: Perturbation 1 -> 0. Mine: same explicit expiry 0 notifications, default expiry 10 min later 1, default expiry at the same instant 0. Reach is narrow: the card sends no expires_at and the default restarts at each apply, so only a service caller who repeats an explicit end time meets it. Low stands. D17-s3-06 is the same condition failing the other way.
- Reachable: yes, only for a service call that names the same expires_at again; not from the card
- Class: new
- Seam rule enumerates: yes: 3 lines, the one comparison

## D17-s3-76: weaken, low

- Metric: V1: async_simulate calls made before the refusal (async_simulate replaced by a stub). V2: real solves entry 1 runs before entry 2 refuses, and whether entry 1's next call 1 s and 5 s later is answered from the rate limiter.
- Method: h6_finding_probes.py f76; own v2_76_simulate.py: two loaded entries in one instance, real async_simulate, both orders.
- Reproduced (V1): 1; perturbed 0
- Independent (V2): 1 solve, 1 rate-limited call within 3 s, 0 after 5 s
- Attacks: Perturbation 1 -> 0, though its perturbed arm is a handler the harness wrote, not the production one. Mine: 1 real solve before the refusal; entry 1's next call 1 s later is rate limited (1), 5 s later not (0); with the refusing entry first 0 solves and 0 limited. So it needs two heat pumps in one installation, a what-if that overlaps only the later one, and it costs one solve and the 3 s limiter. Nothing is written, no plan changes, the caller gets the refusal. Low.
- Reachable: only on an install with two or more loaded entries
- Class: P2
- Seam rule enumerates: yes: 6 lines, including the sibling that validates every target first (services.py:1255)
