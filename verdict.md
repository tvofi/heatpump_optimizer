Design review: revise 13fb915239bf63f4913320f6aa1c8c2918580f9f product-tradeoff-regression

Judged by the coordinator's rules of 25 December. The note says itself that "no row worse by the one number" does not hold, and my own rows agree. By the owner's order a worse row blocks, so this shape is not dispatched. Rule (3) also fails, and the setup guard does not do what the matrix says. The three points of the last verdict are answered as asked.

## What was measured

The note's own prototype and `m4_bar.py`, on rows of my own: 64 rows, `draw(7101, 32)` and `draw(7102, 32, long)`. The unseen seeds 5 and 6 were neither run nor read. This plant is the note's, not an independent one. Controls red in every line.

| rule | minutes mixed | all at minute 10 |
|---|---|---|
| (1a), (1b), (2), (4) | hold | hold |
| (3) starts | **2 rows** (a run with 7 starts against 3; a row with one more) | holds |
| rows worse, price moving / one price | **13 / 13**, at most 7.6 | **12 / 12**, at most 3.4 |
| starts, main's | 263, 379 | 267, 386 |

- Every third seen row at minute 10 gives the note's picture too: 16 / 16 rows worse, at most 16.5 (row 3-38), and (1a) over by 0.01 kWh in one row.
- Runs over 8 hours: of those that open their row, none differs from main's (5 of mine, 11 of the seen third). The strike and the cut do what they say.

**Which worse rows are real.** One solve minute is one throw of the dice. I ran 14 of my rows, eight of them picked because they had come out worse or erratic, at six solve minutes (0 to 25), both arms, paired:

| row | mean against main | standard error | reading |
|---|---|---|---|
| 7102-23 | +2.11 | 0.52 | worse |
| 7102-26 | +1.26 | 0.10 | worse at all six |
| 7101-16 | +0.23 | 0.06 | worse |
| 7102-8 | +0.22 | 0.02 | worse at all six |
| 7102-19, the +7.6 above | -47.83 | 21.03 | chance, -121 to +14 |
| the other nine | -2.69 to +0.10 | | two better, seven undecided |

So the rule as read counts chance as harm, and yet a real, small harm remains. Neither half can be waved off.

## The points

1. **Rows are worse, and the note keeps the part that makes them so.** `design.md`, "Not met" and "Why rows are worse": the open-loop target puts the kWh in early, and the comfort terms price that. Class `product-tradeoff-regression`. Wanted: a shape in which no row is worse by the paired reading below, or the rule off where one is.
Carry: R12-SEAM-actuation-feedback
2. **Rule (3) fails by the decided words, "a second such row does".** The note reports one seen row and 3 to 5 check rows; mine add two with minutes mixed, 7101-17 (run 3: 7 starts against 3) and 7102-23. This is no longer one row for the fixer to look into. Class `product-tradeoff-regression`. Wanted: the cause found in the design, starting from 7101-17, the largest.
Carry: R12-SEAM-actuation-feedback
3. **The buffer guard does not cover the buffer row.** The matrix keeps "buffer on the heating water" as today's; "Shape" implements that as no `buffer_is_store`. `thermal_model.py:291` makes that true only with a throttling valve **and** 100 L or more. A tank with no such valve, up to the form's 1500 L (`config_flow.py:1779`), therefore gets the rule. The plant on which the note measured (2) failing in 7 rows has no valve in it at all, so it is exactly the install the guard lets through. On 22 of my rows with 200 and 500 L added, (1a) to (4) held, so the harm the note measured is not certain there; but the matrix and the guard contradict each other. Class `class-open`. Wanted: guard on the tank's volume on the heating water, or a matrix row for a tank without a valve with its own measurement.
Carry: R12-SEAM-actuation-feedback
4. **The emitter guard has no reader to follow.** "Read as the model reads them": no model code reads `upper_floor_emitter` or `lower_floor_emitter`. `presets.py` uses them for the preset, `topology.py:1015` for the drawing, and the two treat an unanswered key differently (upper radiators, lower floor; against None). Two installs go wrong. A one-zone floor house stores the default `radiators` for the upper floor (`quick_setup.py:221`), so "floor in every zone" read literally switches the rule off. A one-zone radiator house with no stored answer is read as floor by the preset's default, and gets a rule the note measured as unfit for radiators. Class `class-open`. Wanted: one zone reads the lower answer only, as `_zone_emitters` does, and unanswered means today's behaviour; a matrix row and a test for each.
Carry: R12-SEAM-actuation-feedback
5. **The matrix leaves supported combinations out.** Class `class-open`.
   - Hot water is "not measured" and handed to the fixer. The owner's order has it compared before and after, per row, in the design; a tank, a combi store and none are supported today.
   - The D12 layouts (`slab_shunt`, `single_tank_valve`, `two_tank_4way`, `valve_upper_direct_slab`, `no_valve`) and valve modes are not named; one row says "mixing valve shut down".
   - Zones shut, light and heavy house carry the rule although rows are worse there (at most 1.34, 38 and 1.08). The note is right that no setting tells a heavy house from a light one, and by the owner's words the rule then stays as today unless point 1 is cured.
   Wanted: each named, with a measurement or the reason it stays as today.
Carry: R12-SEAM-actuation-feedback

## The decision the note asks for

decision: orchestrator, and it touches the owner's wording ("beyond the null control's noise"), so tvofi's word is needed if the noise is redefined.

- **Not (b) as written.** Taking main's move at another solve minute as the allowance widens it to about 3.0 on my rows. That hides 7102-23 (+2.1) and 7102-26 (+1.3), which are worse on average. `EARLY=60` does not cure the harm either: 11 / 13 and 10 / 6 of my rows stay worse, 7102-19 goes from +7.6 to +10.5 with minutes mixed, (3) fails in 3 rows and 1, and the starts rise from 263 to 305 and 267 to 300.
- **Recommended: keep the rule, measure it fairly.** Per row, both arms at the same six or more solve minutes and meter draws, paired; a row is worse where the mean difference is above zero by more than its own error. It removes the chance rows and keeps the real ones, and needs no wider allowance. It must be fixed before the next run, and the unseen set stays closed until the seen rows hold.
- **If no shape passes that, (a): part 2 stops** and #4402, #4403 and #4747 stay open. This is the fourth note and the re-cut; a fifth on the same target would repeat this result.
Carry: R12-SEAM-actuation-feedback

## Notes for the fixer

- (1a) at most 0.08 kWh over is put down to the meter's standby and carried to part 1b. That fits the note's own run without standby; on my rows (1a) holds with it.
Carry: R12-SEAM-actuation-feedback
- `design/r12-owner-emitter-conductance` part 1 adds `lower_floor_emitter` to `ThermalParameters`, with unanswered meaning floor, the opposite of what point 4 needs here. One of the two must own the read, and the two notes must agree.
Carry: R12-SEAM-actuation-feedback
- `run_end` over 8 hours is read once, as the run opens. The note's test for 32 and 33 steps should also cover a run a re-solve lengthens past 8 hours, which keeps the rule.
Carry: R12-SEAM-actuation-feedback

## Limits

Not run by me: `m4_fold.py`, the light, heavy, shut-zone and on/off plants, the check rows, the real solver, hot water. The amounts for those are the note's. On 22 of my rows the 500 L tank had 5 / 4 rows worse at minute 10; over six minutes none of 14 was clearly worse, so I make no claim of harm there. With radiators 3 of 22 were worse, by up to 742, which supports leaving radiators as today.
