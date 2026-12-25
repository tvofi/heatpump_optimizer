Design review: revise f92d238c5cd84b27184c3f7f39cc93ee13f57b83: class-open, architecture-unsound and harness: Part 1 makes two of the four emitter combinations worse, a circulation stop nobody reports makes a third worse, and most houses cannot store the outlet reading Part 1 needs

Reviewed: `design.md` and `proto/` at f92d238c5cd84b27184c3f7f39cc93ee13f57b83. Base of every measurement: dc1c212439389e7d4ab7e29e49026b847fb2b64c (v11.0.8). Paths are under `custom_components/heatpump_optimizer/` unless they start with `proto/`, `tests/`, `dev/` or `d12_no_worse/`.

**The note's figures stand on that base.** `start.py`, `slabs.py` and `combos.py` print their committed `.out` files line for line. All 48 runs of `rows.py`, scored by `score.py`, print `proto/rows.out` line for line. `learn.py` and `zones.py` were not run again; the note says sections 6 and 7 did not change.

**What is sound.** `valve_store.py` as the one owner; evidence before the first value; position 0 as today's own expression; the direct slab kept at today's value by name. The gain in the measured house is large and real. Thermostats that close without saying so did no harm in the seven setups probed: five stayed at position 0, and the two that moved are the combinations of point 1.

## The earlier findings (verdict 2f0eaa7e on 7c813fbe)

| Finding | State |
|---|---|
| 1. Writer and plan part ways on the direct slab | **Resolved** (3.2). Written equals planned at the first value. At today's value the cured function gives the same bits as today's branch at 3120 of 3120 points (two houses, -25 to +20 °C outdoors, target 18 to 25 °C) |
| 2. One-zone radiators lose their loop's drop | **Resolved** (section 2). In series 0.108 and 0.162 of 0.108 and 0.162 kW/K wanted; the loop that is too weak is named; the stored answer is in Part 1 |
| 3. The upper slab missing from the stored-heat readers | **Resolved** in the design (section 4's table, one `slabs()` list, the equal-heat test). One reader is described wrongly, see the notes |
| Its five notes | Done: goldens, the answer changed after setup, previews, oec-1's group, the size. The missing argument of `zones.py` was not checked |

## Revise

1. **class-open: Part 1 makes floor / floor and radiators / radiators worse than today.** Section 8 lets the evidence in for them ("One circuit, all heat; evidence for it") and "Not run" admits that no `rows.py` run exists. I ran them: `rows.py`'s plant, solver, evidence and score, with each floor given its own true emitters, and its own slab where it has floor heating. Control: radiators / floor in this plant prints the note's own 5422.2 and 965.5. One number, tank start shifted by -0.2, 0, +0.2 and +0.4 K:

   | Setup | Today | Evidence | Position | Same, 5 K colder week |
   |---|---|---|---|---|
   | Radiators / radiators, weak (0.09 kW/K each, 20 kW nameplate) | 127.1 to 128.7 | **141.4 to 142.6** | 0.9 | 215.5, 218.5 -> **238.7, 238.9** |
   | Floor / floor, strong (0.60 each, 10.5 kW) | 175.4 to 176.0 | **178.2 to 178.5** | 1.0 | 260.7, 260.8 -> **264.9, 264.7** |
   | Radiators / radiators, strong (0.35 each, 10.5 kW) | 148.6 to 149.5 | **150.0 to 151.4** | 0.2 | 239.1, 238.9 -> 238.7, 239.2: equal |
   | Floor / floor, weak (0.24 each, 20 kW) | 157.4, 157.4 | 153.5, 154.3: better | 1.0 | not run |

   In the worse rows nobody was under 20 °C before or after: only the bill rises. The likely reason, not traced: the model still puts all heat on one floor (section 4's own table), so a truer total steers a wrong split. With the valve written (flow target), radiators / radiators strong is also worse, 145.4 and 144.6 -> 150.6 and 150.3; floor / floor strong is not.
   Fix wanted: keep these two at today's value by name in Part 1, as the direct slab is, with a reason in diagnostics, and let evidence in when Part 2 has cured the split. Weak floor / floor then waits for its small gain. Put the four combinations in `rows.py`. Floor / radiators, "exchanged as today", was equal when strong and better when weak: it may stay, subject to point 2.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

2. **class-open: a circulation stop that no entity reports is missing from Part 1's matrix, and it makes a setup worse.** Section 6 shows this case as the worst one for its learner (-0.80) and guards it with `states_disagree`. Part 1 has neither the guard nor the row; it only voids a window when an entity reads off. Same plant, the emitters' water standing whenever the heat pump is off, no entity:

   | Setup | Today | Evidence | Under 20 °C, Kh |
   |---|---|---|---|
   | Floor / radiators, strong | 117.1 to 126.2 | **208.7 to 347.7** | 0.3 to 0.5 -> **5.5 to 11.1** |
   | The same, 5 K colder week | 200.8, 199.9 | **203.4, 204.6** | 0 -> 0 |
   | Radiators / radiators, strong | 141.9, 140.2 | **170.5, 171.3** | 0.2, 0.0 -> 0.1, 0.1 |
   | Floor / floor, strong | 173.2, 172.8 | **178.0, 178.3** | 0 -> 0 |
   | One zone, large radiators | 140.4 to 255.8 | 198.6 to 222.4: inside today's spread | 0.6 to 4.6 -> 2.6 to 3.2 |
   | Radiators / floor, strong | 703.4, 702.8 | 197.2, 202.9: better | 26.4, 26.6 -> 3.1, 3.1 |

   "Never past the first value" does not protect a house whose today's value is right: it went to 0.6 and 0.7 on evidence that was not about its emitters.
   Fix wanted: a matrix row for it, and a guard in Part 1, for example section 6's own: compare windows with the pump on and with the pump off, and do not move while they disagree or while only one kind has been seen. Measure the guard; I did not. Say what it costs the measured house in hours.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

3. **architecture-unsound: the form does not give Part 1 its outlet reading.** Section 3.1 says `house_supply_temp_entity` is shown on every install, "so Part 1 changes no form". It is shown, but it is not kept: without a house flow meter `house_meter_page` (`flow_meter.py:257`) drops a filled house supply probe when the page is saved, and its help text says so ("kept only when a house flow sensor is set"). `valve_outlet_temp_entity` is shown only with a wood furnace (`config_flow.py:1758`). So a house with a valve, no wood and no house flow meter fills in the field, loses it without a word, and stays at `no_outlet`. The one way left is to assign the sensor in the setup diagram (`services.py:1050`), which asks for neither. That is the ordinary valve house, and the harm of this report goes on there.
   Fix wanted: move section 7's form change (the outlet field with any throttling valve) from Part 3 into Part 1, with its proof that the present readers do not change without wood, the texts and `config_flow.json`'s golden; or say plainly which houses Part 1 reaches and how such a user sets the sensor. The no-form statement and the edge "None" to R12-NZONE-CONFIG-FLOW must then be looked at again. Add a test that saves the page and reads the key back.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

4. **architecture-unsound: Part 4 learns a 4-way valve's return water as a higher curve.** This is the dividing line the review of the circulation design (00b3c69a) sent here, also given in this seat's inbox: with the room over its set point one sample moves one learner, never both. Section 7 has no such line. Its rule takes every outlet at least 2 K under the tank as "the valve regulates" and shifts the curve at every step. A 4-way valve above its set point gives just that. Computed with the product's curve, the measured house at the first value, an outlet 4 K under the tank:

   | Outdoor, tank | Curve | Shift learned | Planned draw at 21 °C | Heat loss there |
   |---|---|---|---|---|
   | 10 °C, 45 °C | 27.0 | +14.0 | 1.47 -> 7.16 kW | 1.98 kW |
   | 5 °C, 55 °C | 30.0 | +21.0 | 2.70 -> 11.23 kW | 2.88 kW |

   The matrix's 4-way row speaks of Part 1's balance only, and says "Same rule" for the later parts.
   Fix wanted: state the line in section 7: with the room over its set point the sample belongs to the circulation group's drop and does not move the shift; under it, the shift alone. Say what happens with the room unread. Add the 4-way row for Part 4, including houses whose 4-way valve reads as `single_tank_valve` (no wood tank probe, or one zone), and a test that one sample moves exactly one learner.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

5. **harness: the before-and-after plan does not name its rows.** The owner's order asks for the D12 matrix row by row. Section 8 says `rows.py` is "extended to the rows it lacks" and names no list; "Not run" gives wood, combi, second source, three of four combinations, groups and each actuator. Points 1 and 2 are what that gap hid. The harness made for the order, `d12_no_worse/` at fe7dcf0c0a0e81d0ea947610e69da64f55e1c202, is not mentioned. As it stands it cannot see this feature: it solves single plans without a cycle, so evidence never moves, and its plants are the product's own model. I did not run it: there is no code to run it on, and a pass would mean nothing beyond the null.
   Fix wanted: say how the two meet. (a) That harness at the part's head is the null: every row equal. (b) The closed loop takes its rows from the same list or enumerator, in the independent plant, and prints which rows have no evidence to play and why. (c) At least three starts per row for the noise: "one zone, large radiators" with the unreported stop spread from 140 to 256 on tank starts 0.6 K apart, so the single noise run is not enough. (d) The pump's heat read 15 % too low beside 15 % too high: one zone with middling radiators (0.30 kW/K, 10.5 kW) then moves to 0.6 and is worse, 114.1 and 113.4 -> 115.9 and 115.5. Fix it, or show that it is within the noise of more starts.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

## Sibling designs

- R12-OWNER-CIRCULATION-PLANNING (ec8d7e98): `water_moves` as its input is agreed on both sides. The dividing line is point 4.
- Owning seam: `valve_store.py`, one owner, no second writer found. The edge of Part 1 to R12-NZONE-LEARNER stands.
- Owner decisions: none open. The one number is used as ruled, and the direct slab's broken maximum is rightly not bought with money.

## Notes for the fixer (not revise points)

- Item oec-4 still proposes the rail "keep the pump on while the model's own draw is over 0.05 kW". The circulation design refused it with measurements (its item ocp-1). Withdraw that sentence.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Section 3.4: "this written value does not jump" does not hold at the limits. `flow_bias` is clamped to 15 K; the measured house's curve moves 17.0 K at -20 °C, so 2 K remain. One shift is also right only at the outdoor temperature of the move: one-zone radiators move 9.3 K at -5 °C and 14.9 K at -20 °C, so the fallback set-point is later 5.6 K above today's, and behind a one-zone valve this bias is never learned again (`coordinator.py:1003`). Test both, or shift by the difference at the present outdoor temperature on every write.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Section 5 calls `topology.py:1544` an entity-name list and `away.py` and `diagnosis.py` comments only. The first is a list of model states: the sensor advisor replays the model and compares them, so it needs `upper_slab_temperature`. The other two call `simulate_step`; they copy the whole state and should need nothing, but belong in the census.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- The solver's comfort weighs about four times more at the product's 15 minutes than in these hourly solves, as the note says. The verdict of each row must be taken at 15 minutes.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE

Not checked: any product test suite, the evidence inside the coordinator, wood, combi, second source, hot water beyond the note's row, cooling, zone groups, solves at 15 minutes, `learn.py` and `zones.py`, and the guard proposed in point 2. The added plant is described here and not attached; its two-zone houses use the settings of `rows.py`'s measured and large-emitter rows, 72 h, one weather and price shape besides the colder week. The rows of point 2 without a range and the figures of point 5 (d) have two starts each. No seat token count is reported by this harness.
