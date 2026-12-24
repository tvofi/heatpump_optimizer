Design review: revise ec8d7e98cc9ee82b690ce8cece00167c3b328334: architecture-unsound, harness and class-open: 17 of 36 rows are worse than today by the owner's one number, the frost look-ahead makes rows worse, and "tank between" is read from a key that does not prove a tank

Reviewed: `design.md` and `proto/` at ec8d7e98cc9ee82b690ce8cece00167c3b328334. Base: dc1c212439389e7d4ab7e29e49026b847fb2b64c (v11.0.8). Paths are under `custom_components/heatpump_optimizer/` unless they start with `proto/`, `tests/`, `tools/` or `d12_no_worse/`.

**The note's figures stand on that base.** `bash proto/run.sh` prints `plant.out`, `rail.out` and `count.out` line for line, and `pump.out` except its wall-clock column. The defect is real: the plan draws 24 to 40 kWh in hours when the rail stops the water.

**What is sound.** `pump_schedule.py` as the one owner, a flow number per step that is absent by default, never a learner sample from the command, the refusal of the emitter note's rail, and the curve rule behind a proven tank. Against a pump that a driven curve keeps on, the design is better in 36 of 36 rows (point 1). That is the owner's case.

## Revise

1. **harness: the list of setups that stay as today must be recounted, and as written it admits none.** The owner ruled on 25 December, after this note: a row is judged by one number, the bill plus the comfort terms with the product's own weights, end heat priced by what it costs to make again. Section 7's admission rule and section 9's second question use five separate measures. I recounted with `proto/plant.py` unchanged in its physics, room temperatures read every 15 min, the terms of `_comfort_terms_batch` (`optimizer.py:3770`) with the config `proto/pump.py` builds (weight 5, floor 20/19.5, target 21/19.5), end heat at the cheap quarter and the plant's COP. Tolerance: 0.02 or 0.1 % of the number. Null control, today against itself: 0 by construction, since pairs share their draws.

   | Against | Rows worse (mean of 4 draws) | Worse in every draw | Better |
   |---|---|---|---|
   | Today's rule | **17 of 36** | 13 | 19 |
   | Pump always on (curve driven) | **0 of 36** | 0 | 36 |

   | Kind of setup | Worse rows against today, change in the number |
   |---|---|
   | 3-way, one zone, radiators | cool +7.82 and +7.72, hot +0.41 and +0.71 |
   | 3-way, one zone, floor | hot +0.06 and +0.55 |
   | 3-way, two zones | cool +1.39, hot +0.18 and +3.08 |
   | 4-way, one zone, radiators | cool +23.80 and +12.03, hot +0.61 and +1.02 |
   | 4-way, one zone, floor | hot +0.03 and +0.43 |
   | 4-way, two zones | hot +0.03 and +2.97 |

   Every one of the six kinds has a worse row, and every row that starts with a hot tank is worse than today. A list keyed by setup therefore keeps all of them as today. The large gains are real too (floor, mild: from -200 to -577), and come from cold hours that end. With end heat at the mean price the same 17 rows are worse. Limit: one day without re-planning, as in the note; the closed loop may change the count, not the rule.
   Fix wanted: put this number in section 7 as the admission measure, with missed hot water and broken hard limits as separate refusals; recount the table; say what the list is keyed by, since the same setup wins or loses by whether the curve is driven and by how hot the tank starts; and order the parts so that the curve-driven case, which is clean here, does not wait for the rest. Say what is left of Part 1 if the closed loop confirms these rows, and find why the hot rows lose. Section 9's second question is then answered and goes.
   Carry: R12-OWNER-CIRCULATION-PLANNING

2. **architecture-unsound: the frost look-ahead makes setups worse than today.** Section 4, first line, forces the pump on when the forecast goes below 0 °C within the stop and 12 h after. Today only the present outdoor reading does that (`pump_schedule.py:116`). No finding names the change, and the owner's ruling covers "below 0 °C the pump always runs", not a forecast. "Unless a line above says run" also switches off the live stop at the top of the band. Same plant, outdoor shifted to -2..6 °C, the same power plan on both sides, only this line added to today's rule (14 h window: 12 h and a 2 h stop):

   | Row | One number, today -> look-ahead | Peak over 23 °C, K |
   |---|---|---|
   | 4-way, one zone, radiators, hot | 492 -> 2625 | 0.56 -> 2.24 |
   | 4-way, one zone, radiators, mild (plan believes 3-way) | 1002 -> 2580 | 1.56 -> 2.20 |
   | 4-way, two zones, hot (plan believes 4-way / 3-way) | 239 -> 393 / 255 -> 414 | 0.00 -> 0.63 |
   | 3-way, one zone, radiators, hot | 161 -> 213 | 0 -> 0 |

   15 of 36 rows are worse, 12 of them in every draw; 12 are better, all of them one-zone floor rows or one-zone mild rows, nearly all by fewer cold hours. The null rows, where the added line changes nothing, move by 0.00. This is the owner's reported harm, a hot tank overheating the rooms, on every day with a frosty night.
   Fix wanted: keep today's line. If the power-cut risk needs more, bring it as a measured variant that passes point 1, for example a short exercise run before the frost. The next line, "any zone unread: run", also changes today's behaviour: `pump_schedule.py:120` skips an unread zone. Give it a before and after row or keep today's.
   Carry: R12-OWNER-CIRCULATION-PLANNING

3. **architecture-unsound: `topology_layout` does not prove that a tank stands between.** Section 4 says the layout is stored and needs no new question. It is derived (`thermal_model.py:382`): any throttling valve without a stored choice becomes `single_tank_valve`, whatever the tank. The only writer of the choice is the `apply_topology` service (`services.py:1180`), behind the card's editor; no setup form asks. Run on the base with `mixing_valve_mode: smart_read`:

   | Tank volume | Layout | `buffer_is_store` |
   |---|---|---|
   | not entered (35 L, the default) | `single_tank_valve` | False |
   | 500 L | `single_tank_valve` | True |

   So a house with a mixing valve and only a small separator, or no tank, gets the "tank between" column: the pump may stand while the heat pump runs, in defrost, and while the curve is driven. Section 4 itself names the harm of that: the unit trips. The matrix has no such row, although the form accepts 10 to 1500 L (`config_flow.py:1748`).
   Fix wanted: "tank between" is true only when `buffer_is_store` holds (throttling valve and at least 100 L, `const.py:1505`) and the volume was entered; everything else keeps the "no tank known" column. Add matrix rows for a valve with an unentered volume and with 10 to 95 L, each with a write test that the pump runs in every slot where the heat pump runs, defrosts or has its curve driven.
   Carry: R12-OWNER-CIRCULATION-PLANNING

4. **class-open: the 4-way valve is not told apart for most houses that have one, and its law meets the emitter group's unreconciled.** Section 5 says the stored layout tells it apart. `two_tank_4way` is valid only with two zones and a wood tank probe (`const.py:459-490`). Run on the base: stored `two_tank_4way` on a house without the probe, one zone or two, reads back as `single_tank_valve`. A one-zone house, one tank, or two tanks without a wood probe never gets the learned drop, and the matrix does not say so. Further:
   - The corrected model the designer was given has the outlet above the set point follow the return, and the return follow the *bottoms* of both stores. The note uses "the store less a learned drop" without saying which store or which height, for joined, separate and unread tanks.
   - The emitter design's Part 4 shifts the whole valve curve by outlet less curve, up to +25 K, at every step, when the outlet is 2 K or more under the tank. On a 4-way valve above its set point that is exactly return water, so the leak would be learned as a higher curve and counted again by the drop. The note's dividing line (room over the set point) stands only in this note: nothing in the emitter design has it, and no carry sends it there.
   - The emitter design has moved since: f92d238c5cd84b27184c3f7f39cc93ee13f57b83, one commit after the 7c813fbe the note read. It keeps the direct slab at today's value in its Part 1 and still proposes the rail in its item oec-4.

   Fix wanted: tell a 4-way valve apart by what the outlet learns with the pump on and the rooms over the set point, for every throttling layout, or by a stored setting; name the rows where neither exists and that they stay as today. State the law on the stores' bottoms. Send the dividing line to the emitter group as a carry with its test: one sample moves one of the two learners, never both. Re-read the emitter design at its new head.
   Carry: R12-OWNER-CIRCULATION-PLANNING

5. **harness: the evidence plan does not compare the D12 rows.** The owner's order asks for before and after per row of the D12 matrix. Section 7 plans one new closed loop over section 6's hand-written rows and does not name the harness made for the order, `d12_no_worse/` at 074f7451a9224e4fa01b7c2f98cfc05252ccf1c8. As it stands that harness cannot see this feature: 36 of its 73 matrix rows set the pump entity, none of its 1116 rows plays a pump mask, and its plants are the product's own model. A run of it would show no change and mean nothing.
   Fix wanted: say how the two meet. The closed loop reads its rows from that harness (or the same enumerator), plays the mask in the independent plant, and prints which rows have no mask to play. The product's rows without the pump entity are the byte-identical null. Planted control: a mask that keeps the pump on in a hot row must come out worse. Add rows for frosty nights, hand-pinned plans, away and holiday floors, and the small tanks of point 3; none is in section 6.
   Carry: R12-OWNER-CIRCULATION-PLANNING

## Owner decisions

- Below 0 °C outdoors the pump always runs: ruled by the owner on 25 December (yes; a setting at most later). Closed.
  Carry: dismissed: ruled by the owner
- Is more comfort at a higher cost worse: ruled the same day (one number, point 1). Closed once section 7 uses it.
  Carry: R12-OWNER-CIRCULATION-PLANNING

## Notes for the fixer (not revise points)

- The batch path carries no emitter factor at any of its three calls, not only in `_valve_two_zone_batch`: `two_zone_lift` (`thermal_model.py:4528`) and `single_valve_rates` (`thermal_model.py:4596`) are called without it too. The parity test needs one zone, a direct slab and a second source.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Section 5 says the only stop listener is the worker's. `fault_log.py:320` and `room_record.py:66` have one each. The hand-back on stop must not depend on their order.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- "At least 10 % better" on a score that can be zero or negative (export income) turns round. Use a margin in money, or of the absolute value.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Say what the mask does while heat is pinned by hand; the hold candidate it is modelled on steps aside for pins (`optimizer.py:4903-4912`).
  Carry: R12-OWNER-CIRCULATION-PLANNING
- The free choice of section 3 step 2 passed its margin in none of the 12 plans. Keep it last and unbuilt until a row wins by it.
  Carry: R12-OWNER-CIRCULATION-PLANNING

Hot files: `circulation.py` is also claimed by R12-SEAM-actuation-lifecycle and `optimizer.py` by R12-SEAM-solver-objective; the note names both and goes serial. No second owner found.

Not checked: any product test suite, the closed loop, hot water, wood, combi, direct slab and second source in any plant, the learners, solve time on a small computer, and the churn of the four parts. The recount and the frost probe use the note's own plant, one day, four draws a row; their scripts are described here and not attached. No seat token count is reported by this harness.
