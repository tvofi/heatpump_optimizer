Design review: revise c2e1d280a7dac77b80d5d122bf81efb5b7820504
Class: class-open

Read against R13-HONEST-SAVING 891bd3afc2, prototype 08b290073e. My own run: `rev.py`, output `months.txt`. It drives the prototype's `saving_house.settled`, the real ledger and `build_savings_row` with my own weather, prices and house (air, slab, a slow wall, people, windows), beside the same house under the plain thermostat. SEK; "off" is shown less true. Nulls: a plain thermostat reads 0.0, and with the model itself as the house a shifted one is off 0.0.

| 30 days | bill | true | shown | off | today off |
|---|---|---|---|---|---|
| July, windows at 23, four runs | 72 to 83 | -9 to 0 | -6 to 0 | 0 to +3.3 | +95 to +106 |
| January, plain thermostat, night 19.5 / 21 | 1188 / 1098 | 0 / 0 | 0 / -0.1 | 0 / -0.1 | -125 / -8 |
| January, shifted by price 1 K, night 19.5 / 21 | 1021 / 1023 | 166 / 76 | 239 / 121 | **+73 / +45** | -112 / -1 |

## Blocking
1. **A second heat source: its heat is given to the thermostat's house free, and its fuel is still charged.** `coordinator.py:7089` (prototype) hands `settled` the bare pending snapshot. The source's kWh join it only later, in `_accumulate_energy` (`hybrid_source.settled_snapshot`), so `fuel_kw` is 0 and the gas counts as "what the model did not foresee", shared by both houses. Measured: the solver's own plan, 8 January days, one zone, 500 l, gas: true +17, shown -164, today's rule 5 off. By a fixed schedule, 30 days: off -976 (one zone) and -1045 (two). The same step told of the source: off -0.2, +0.4, -0.7. The order of the calls is by reading; I did not run the whole cycle. The note lists gas under "Not run" and gives no row for it.
   Wanted: the source's heat of the interval reaches the step before it settles (as a `fuel` entry it reads +2.9 and -1.8); say what happens when that reading is missing; a row in the table and a failing test, one and two zones. Carry: R13-SAVING-HOUSE
2. **The shown saving is larger than the real one where the two houses stand apart, and the note blames the COP alone.** In my January the pump's COP is exactly the model's, yet 239 is shown for 166. With the solver's own plan, 8 days, two weathers: +21 and +19 on a true 103 and 100, where today is +5 and +4. Cause: the house heated ahead loses more to its walls than the model knows, and the design charges that loss to the thermostat too. It moves with the model's room mass, which only a system identification run sets (`sysid.py`), no everyday learner: 3.5 kWh/K gives -13, 5 gives +25, 9 gives +87, 11.5 gives +102; and with the wall's conductance: +28 to +79.
   Windows do the same: April, heated 2 K ahead, opened at 23 degrees: true -40, shown +28 (second weather -32 and +46): a loss shown as a saving. 1 K ahead: +1.5 and +14. The solver's own April plan did not heat ahead and read 8 low.
   So "What is left is the COP" and ground (4) for shipping do not hold, and "the largest miss 3.6 %" leaves out the note's own `pump.txt`: +75.9 on a bill of 994.
   Wanted: share only the part of the surprise that does not depend on how warm the house was, or show that no simple rule does better and state the bound in the note and `docs/dashboard-card.md`. Add arms with a wrong mass, a slow wall, and windows in a house heated ahead. Carry: R13-SAVING-HOUSE

## Notes for the fixer
- The step is not told the commanded valve target (`diag.planned` has none). A written valve that holds the tank reads 23 low a month (bill 1071 and 1343), 0.4 and -0.6 off once told; over 8 days of the solver's plan, within 0.5. `month.py` never commands a target, so its "set valve" rows equal the manual ones. Carry: R13-SAVING-HOUSE
- A combi store appears in no run and is not under "Not run"; "nothing to carry" is a claim. By reading, its tap draw and hot-water charge can reach the space part, which is carried. Not measured here. Carry: R13-SAVING-HOUSE
- Seam, siblings and the shared step to basis 8 agree with R13-SEAM-OBJECTIVE's note. No other r13 design note names these keys. Carry: dismissed: no change needed
