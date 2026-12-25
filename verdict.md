Design review: revise ecb5027ffa607a6b4c64ef24055b1ff82863ef8e: class-open: Part 1 makes two setups of its own matrix worse: houses whose radiator thermostats close unreported (up to 34 % on the one number), and floor heating on both floors where the emitter question was never answered

Reviewed: `design.md` and `proto/` at ecb5027ffa607a6b4c64ef24055b1ff82863ef8e. Base of every measurement: dc1c212439389e7d4ab7e29e49026b847fb2b64c (v11.0.8). Paths are under `custom_components/heatpump_optimizer/` unless they start with `proto/` or `d12_no_worse/`.

**This is the third `revise`, so it means a re-cut** (`design-review.md`, last paragraph). The re-cut is small: two changes to Part 1, both named and one of them measured below. Everything else in Part 1 can stand as written.

**The note's figures stand on that base.** `start.py`, `slabs.py`, `combos.py`, `line.py`, `coverage.py` and `form.py` print their committed `.out` files byte for byte. Eight runs of `rows.py`, one start each (`measured`, `large`, `one_rad_large_4way`, `measured_night`, `small_pump`, `floor_rad_strong_heat_low`, `one_rad_fire` let in, `floor_floor_strong` forced), equal their lines in `proto/rows.jsonl`. The other rows were not run again.

## The earlier findings (verdict a12d1947 on f92d238c)

| Finding | State |
|---|---|
| 1. Floor / floor and radiators / radiators worse | **Resolved for answered houses** (3.5, `one_kind_two_floors`). Open where the question was never answered: point 2 |
| 2. A circulation stop nobody reports | **Resolved.** Guard and rows are there; none of the `*_stop` rows moves, and `*_night` is better or unmoved |
| 3. The form drops the outlet reading | **Resolved** (3.6). `form.py` saves the field, reads it back and clears it; wood houses keep their options |
| 4. A 4-way valve's return water learned as a curve | **Resolved** (section 7). `line.py`: one sample, one owner; an unread room moves nothing |
| 5. The before-and-after plan names no rows | **Resolved in form**: one list, 236 of 236 levels placed, three starts, the heat read low, and the null harness used only as the null. One placed row has no run, and that is point 1 |
| Its four notes | Done: the rail withdrawn, the fallback kept on today's value, the reader census, verdicts at 15 minutes |

**The measured house.** The start value (0.081 kW/K) lies inside 0.07 to 0.10, and the note says when the house is reached: 12 hours of readings in the probe, a day for the total in Part 3, 20 days per floor. That demand is met.

## Revise

1. **class-open: a thermostat that closes and tells nobody makes Part 1 worse.** The matrix has the row ("Looks like weak emitters: never past the first value; under half the draw with the pump off is `states_disagree`") but gives it only a T1 test, no closed-loop run, and "Not run" does not name it. The guard cannot see this case: a thermostat holds the draw down with the heat pump on and off alike, so the two states agree. `rows.py` unchanged, except that each radiator's output is scaled by a thermostat, open 0.5 K under its setting and shut 0.5 K over it. One number, tank starts 0, 0.2 and 0.4 K:

   | Row, thermostats at | Today | After | Mean change (noise) | Position |
   |---|---|---|---|---|
   | `large`, 21 °C | 103.2, 103.2, 103.2 | **133.0, 120.7, 128.4** | **+24.2** (0.1) | 0.5 to 0.8 |
   | `large`, 21 °C, heat read 15 % low | 103.2, 103.2, 103.2 | **138.5, 137.9, 139.6** | **+35.5** (0.1) | 0.9 |
   | `one_rad_mid`, 21 °C | 121.4, 121.6, 121.7 | **124.7, 125.8, 125.0** | **+3.6** (0.3) | 0.4 to 0.7 |
   | `one_rad_large`, 21 °C | 116.4 to 116.8 | same | 0 | 0 |
   | `large`, 21 °C, 5 K colder | 292.7, 297.0, 301.1 | 214.1, 297.0, 301.1: better | -26.2 (8.4) | 0.6, 0, 0 |
   | `large`, 21 °C, flow written | 1507.9 to 1523.1 | 113.5 to 113.8: better | -1400 (15) | 0.3 |
   | `measured`, 21 °C | 13813 to 14224 | 4887 to 5045: better | -9024 (411) | 1.0 |
   | `large` and `one_rad_mid`, 22 °C | | better by 0.4; same | | 0.1; 0 |

   Nobody was under 20 °C before or after in the three worse rows: only the bill rises. Thermostats set at the target temperature are an ordinary radiator house, and nothing in the forms tells the product that they are there.
   Fix wanted: evidence counts only while a closing thermostat cannot explain it. One rule, measured: a window is void unless at least one room behind the valve reads 20.0 °C or less, the configured minimum. Same plant, same three starts:

   | Row | Without the rule | With it |
   |---|---|---|
   | The three worse rows above | +24.2, +35.5, +3.6 | today's bits |
   | `large`, 21 °C, 5 K colder | better in one start | today's bits |
   | `measured` | 5909 to 6140, moves at hour 12 | 7308 to 7783, moves at hour 18; today 17495 to 18035 |
   | `measured`, 21 °C | 4887 to 5045 | 5751 to 5964; today 13813 to 14224 |
   | `small_pump` | mean change -1877 | mean change -2050 |
   | Two floors, true emitters 0.20 and 0.30 kW/K | 207 to 217 | 325 to 357; today 1796 to 1913 |

   It fits the purpose: the harm is a cold house, and a house that is not cold keeps today's value. The small gains in warm houses (`large`, `one_floor`, `one_rad`) wait for Part 3. The stricter form, every room at 20.5 °C or less, is no use: the measured house then never moves, because its lower floor stays warm. The designer may choose another rule, but it must bring these rows, and the rest of `rows.py` must be run with it. Add a diagnostics reason for the wait, and correct the 12 hours.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

2. **class-open: two floors with the emitter question unanswered are treated as radiators above and floor heating below.** Section 3.5 reads the stay from "the two stored emitter answers" and says that unanswered means radiators / floor. The product can tell the two apart: `topology.py:1020-1030` returns None for no answer, and `config_flow.py` lists both keys in `_ABSENT_IS_NOT_DEFAULT`. So a floor / floor house set up without the questionnaire gets the evidence that 3.5 keeps from its answered twin. No matrix row or test says so; the row "or unanswered" is for one zone. `rows.py`'s plant with the true kinds, the model with the defaults:

   | True emitters, unanswered | Today | After | Mean change (noise) | Position |
   |---|---|---|---|---|
   | Floor / floor, weak | 92.6, 93.1, 94.0 | **103.1, 98.8, 97.9** | **+6.7** (1.4) | 0.7 to 0.8 |
   | Radiators / radiators, strong | 107.2, 107.2, 107.2 | 107.4, 107.1, 107.3 | within noise | 0.1 |
   | Floor / floor strong; radiators / radiators weak | | same | 0 | 0 |
   | One zone, radiators read as floor (three sizes) | | same | 0 | 0 |

   The rule of point 1 does not cure it (+6.2 with it).
   Fix wanted: in two zones, a missing answer on either floor is a stay by name, `emitters_unanswered`, until the user answers; a matrix row, a T1 case and the row above. Say in the release note and in diagnostics that such a house, which may be the reported one, must answer the question before Part 1 helps it.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

## Decisions routed, no revise point

- decision: owner. **Wood** (section 11): a wood house keeps today's value until the row with the fire forecast passes. The note's own rows support the stay: three of seven let in are worse. No fixer is dispatched before the ruling is quoted here.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE

## Sibling designs

- R12-OWNER-CIRCULATION-PLANNING (853350e6): the shared line agrees where the rooms are read and on one side. Its line 82 still says "Else: the curve shift" for everything not over the set point; this note gives mixed, exact and unread rooms to nobody. This note's rule is the safer one and matches the order; the circulation note should take its wording.
  Carry: R12-OWNER-CIRCULATION-PLANNING
- Owning seam: `valve_store.py`, one owner, no second writer found.

## Notes for the fixer (not revise points)

- The note does not say why its measured house is still 48 to 49 Kh under 20 °C, while the closed loop in the evidence reached 0 hours. Delay is only part of it: held at the first value from hour 0, `rows.py` still gives 30.0 Kh. Check whether that is the probe's plant, for example its valve curve with 1 K to spare or its cold tank at the start, before the claim about the real house is tested.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- Two designs in flight are missing from section 11's edges. `design/R12-SEAM-plant-laws` names `valve_store.py`, `sysid._held_equilibrium` and `valve_ua`; `design/r12-move-m4-options-schema` moves the `_F` rows of `config_flow.py`. Whether they are already merged was not checked. Look before the branch is cut.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- An outlet sensor that reads 2 K wrong did no harm to `large` (2 K low: today's bits; 2 K high: better by 0.9), nor did a tank read in 1 K steps, nor weather 8 K milder. These can become rows at no risk.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE

Not checked: any product test suite; the rest of `rows.py` with the rule of point 1; thermostats with the unreported stop, a 4-way valve or a fire; wood, combi, second source, cooling and zone groups beyond the note's own rows; runs beyond 72 h; `d12_no_worse/` (there is no code to run it on); `learn.py` and `zones.py`; the exponent and the slab of Part 2, which were read in the note only. The changed copies of `rows.py` are described here and not attached. No seat token count is reported by this harness.
