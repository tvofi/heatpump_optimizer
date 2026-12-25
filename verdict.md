Design review: revise 5e493c484a6a956882abc748aa80b4bc7d08dabc: class-open: in the cold-room rule one cold floor vouches for the other floor's closed thermostats, so houses whose floors are set to different temperatures get worse

Reviewed: `design.md` and `proto/` at 5e493c484a6a956882abc748aa80b4bc7d08dabc, the re-cut. Base of every measurement: dc1c212439389e7d4ab7e29e49026b847fb2b64c (v11.0.8), the base the note names. Paths are under `custom_components/heatpump_optimizer/` unless they start with `proto/`.

One revise point, in one rule of Part 1 (3.1). A cure for it is measured below. The rest of Part 1 can stand as written. Two decisions go to the owner.

**The note's figures stand where they were re-run.** `rows.py` unchanged, first start, today and after, for `measured`, `large`, `measured_trv21_hot_curve` and `one_rad_mid_trv20`: equal to `proto/rows.jsonl` on every committed key; all three starts of `measured_trv21_hot_curve` are equal too. The other rows were not run again. `coverage.py` gives its committed output byte for byte, but with its import of `rows` replaced by a reading of the row names.

## The earlier findings (verdict 7bc76a85 on ecb5027f)

| Finding | State |
|---|---|
| 1. Thermostats that close and tell nobody | **Resolved where every thermostat in the house has the same setting**; open where the floors differ: the revise point |
| 2. Two floors, emitter question unanswered | **Resolved**: `emitters_unanswered`, matrix row, T1 cases, the rows let in |
| Decision on wood | **Quoted** in section 11, decided by the orchestrator in the owner's place |
| Note: why the probe's measured house stays cold while the real closed loop reached 0 hours | **No explanation found in the note**; carried again below |
| Note: two designs missing from section 11 | Done |
| Note: a sensor that reads wrong | The room thermometer was run and is worse: decision 2 |

**The measured house.** The start value (0.081 kW/K) lies inside 0.07 to 0.10, and the time is stated: about 18 hours of readings for Part 1, 1 day for the learner's total, 20 days for each floor. That demand is met on paper; the real windows are the local seat's to run.

## Revise

1. **class-open: `design.md` 3.1, "The cold-room rule". One cold room is enough for a window to count, and the window is then scored on the draw of both floors.** The reason given is that "a cold room's thermostat is open". That says nothing about the other floor. If that floor is warm, its thermostats may be closed, the total draw is low, and the evidence reads weak emitters. The matrix sets all thermostats of a house to one temperature, so it has no such row. An upper floor at 21 °C above a floor kept at 19 °C is an ordinary house.

   `rows.py`'s plant and the note's own rule, with only the thermostats or the lower floor changed. `large` emitters, minimum 20 °C, tank starts 0, 0.2 and 0.4 K:

   | Row | Today | After | Mean change (noise) | Under the minimum, Kh | Position |
   |---|---|---|---|---|---|
   | Thermostats 21 °C above, 19 °C below | 5750.2, 5749.4, 5749.2 | **5772.6, 5772.9, 5773.2** | **+23.3** (1.0) | 47.3, same | 1.0 |
   | Thermostats 22 °C above, 19 °C below | 6688.2, 6689.6, 6689.9 | **6715.7, 6717.1, 6713.1** | **+26.1** (1.6) | 51.7, same | 0.6 |
   | 21 °C above; floor loop giving 40 %; heat read 15 % low | 2041.0, 2027.3, 2033.6 | **2055.9, 2042.1, 2048.4** | **+14.8** (13.7) | 20.7 to 20.8, same | 1.0 |
   | The same, heat read 15 % high | as above | 2051.9, 2037.5, 2043.2 | +10.2 (13.7), within noise | same | 0.6 to 0.7 |

   Nobody gets warmer; the number only rises. In the first two rows the true emitters are the strong ones, and the house still ends at or beyond the middle of the way to the first value.

   Fix wanted: in a window where one floor is over the limit, that floor's circuit counts as open by an unknown part, 0 to 1. Each position then predicts a range, from the cold floors' circuits alone to all circuits, and is scored by the distance of the draw from that range; the guard's half and double use the nearer end. Measured, first start:

   | Row | Today | The note's rule | With the range |
   |---|---|---|---|
   | 21 °C above, 19 °C below | 5750.2 | 5772.6 | today's number |
   | 22 °C above, 19 °C below | 6688.2 | 6715.7 | today's number |
   | Floor loop giving 40 %, heat read low | 2041.0 | 2055.9 | today's number |
   | `measured` | 18034.8 | 7782.8, position 1.0 | 11075.1, position 0.6; still moves at hour 18 |
   | `middling` | 2571.6 | 406.6 | 1514.3 |
   | Lower floor losing 1.6 times the configured, heat read low | 3789.1 | 3018.8 | today's number: a gain given up |

   **What it costs**: the measured house still moves at hour 18 but ends 72 h at 70.9 Kh under its minimum instead of 56.7 (today 93.0). Whether it reaches position 1 later was not run. The designer may choose another rule, but it must bring the first three rows, keep the measured house moving, and say when it arrives. A further 1 K of margin on the split house is no use: `middling` then keeps today's bits and `measured` moves at hour 30. All of `rows.py` must be run with the rule chosen, and the rows above join the matrix and T1.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

## Decisions routed, no revise point

1. decision: owner. **The floor over 23 °C, on which the note asks for a ruling.** `measured_trv21_hot_curve`, three starts: the hottest floor goes from 21.4 to 21.5 °C to 23.08, 23.10 and 23.17 °C, for 6.0 to 8.5 hours at a stretch, 0.3 to 1.0 Kh. In the same runs the time under the minimum falls from 86 to 89 Kh to 31 to 36, and the one number from about 16 300 to 4 150. By the letter of section 8, point 5, a maximum broken where today keeps it blocks. No money buys it here: warmth for a cold house does, and the solver itself prices the maximum as a soft limit (`optimizer.py` `_comfort_terms`). My recommendation: accept the row, with a bound of 0.25 K written into point 5, since the excess is under half a step of a 0.5 K room sensor. Without that ruling the row blocks the merge.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE
2. decision: owner. **A room thermometer that reads 0.5 K low, with thermostats set at the minimum.** The note discloses this limit from one start of one such row. With three starts it is outside the noise, and a second row has it too: `one_rad_mid_trv20` +4.5 (0.9), `large_trv20_all` +27.5 (0.6), about 4 %. `large_trv20` gets better by 67.7 and `one_rad_large_trv20` keeps today's bits. The range above does not cure it (+28.3 in the first start). Nothing in the readings shows the error, and the D12 population has no level for it. Is a wrong thermometer a row that must not get worse? If yes, Part 1 needs another safeguard; if no, the sentence stays in the release note. I recommend no: it is a fault of a reading, and the harm is bounded by the first value.
   Carry: R12-OWNER-EMITTER-CONDUCTANCE

## What was tried and did no harm

- A thermostat that opens 1.0 K under its setting and shuts 1.0 K over, instead of 0.5: eight rows (`one_rad_mid`, `one_rad_large`, `large`, `_all`, `_heat_low`, at 20 and 21 °C). Seven keep today's bits, `large_trv20` is better by 485.7. The 0.5 K of the limit does not hang on the narrow thermostat.
- A lower floor that truly loses 1.6 times the configured heat, thermostats at 21 °C above: today's bits; better by 789 with the heat read low.
- One zone, strong radiators, a loss 1.5 times the configured for the first day, thermostats at 21 °C after it: today's bits, with either valve curve.

## Sibling designs and the seam

- **Owning seam**: `valve_store.py`. No derivation of the emitter figure from the nameplate was found outside the readers in section 5.
- **R12-OWNER-CIRCULATION-PLANNING moved**: the note read 853350e6; its tip is 07e77e49. That tip is Part 1 only. The drop learner, the dividing line and the body of `water_moves` are gone from it and are carries; its ocp-4 now says that whichever group lands first brings `valve_sample_owner` with its test. Section 7's line, with mixed and unread rooms given to nobody, contradicts nothing there any more, and Part 1 does not depend on it. Section 7 and oec-4 must say that this group brings the function if it lands first, and that no drop learner exists yet.
  Carry: R12-OWNER-CIRCULATION-PLANNING

## Notes for the fixer (not revise points)

- **Section 3.4 describes a sum that was not found in the code.** `_flow_target` in `pump_arbiter.py` writes `curve_flow_temp`; a search of the package found the learned bias only in its learner, its store, its reset, a log line and diagnostics, never added to a written value. The treatment (both keep `today`) is right either way. Correct the sentence, and test the curve alone.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **An "answered" house may never have answered.** Quick setup shows the emitter question already filled in, radiators above and floor below, and `quick_setup.derive` stores those two values even when the answers lack the keys. Nothing later tells such a default from an answer, so `emitters_unanswered` does not catch it. The note's four wrong-kind rows kept today's bits when let in, so no harm is shown. The release note should ask owners of two-floor houses to check the answer, not only to give one.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **`coverage.py` places some levels for the wrong reason**: a heat meter that is present falls to `no_pump_heat`; a room source's power entity falls to `measured_heat_low`, while 3.5 makes it a `second_source` stay; the COP and house supply entities count as "through the plan", while 3.1 reads both. "236 of 236 placed" holds, but these placements need correcting before the table guards anything.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **The probe's measured house is still 54 to 57 Kh under 20 °C after the change**, while the closed loop in the evidence reached 0 hours. The note gives no cause. Find it before the claim about the real house is tested.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE
- **Main has moved the seam.** `ff7324ce56` took the two-zone and valve code out of `thermal_model.py` into `valve_store.py`. The reader census of section 5 must be made again on the branch's base, not only its line numbers. Section 11 cites f988e0f2 for R12-NZONE-LEARNER, whose design tip is now 899771ef.
  Carry: R12-OWNER-EMITTER-CONDUCTANCE

Not checked: any product test suite; the rest of `rows.py`; the range rule on more than one start, on rows other than those shown, or beyond 72 h; the stays of 3.5 beyond the reading; wood, combi, second source, cooling and zone groups in the closed loop; `d12_no_worse/` (there is no code to run it on); `form.py`, `learn.py`, `zones.py` and the other small probes, not re-run this time; Parts 2 to 4, read in the note only. The code facts under "Sibling designs" and "Notes" come from one search of the tree at the base, not from running the product, except `quick_setup.derive`, which was run. The changed copies of `rows.py` are described here and not attached.
