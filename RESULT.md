Design review: revise 1496c1257d6053d3be55393023a81e4d15cbf3ea architecture-unsound, class-open, harness

Group R13-SEAM-LEARN-EVIDENCE, note `design.md`, base d162a52a6a. I rebuilt the prototype on the base and ran both trees. The direction holds; six points need a second note, none a re-cut. The fixer may not start yet.

## To revise
1. architecture-unsound, `design.md` section 3, third limit ("leaves `missed` to the span, which already refuses it"). The base span refuses nothing here: a silent mode reading is `None`, and the span folds. The prototype marks it `UNSEEN`, so a house with a heat counter loses learning. House-loss folds in 200 half-hours, base / prototype (`rev.py meter_*`): mode always read 99 / 99; every 10th read failed 99 / 80; every 3rd 99 / 33; every 2nd 99 / 199. In the last case no span ever gives a space figure, the metered basis is never earned, and the learner folds modelled heat each cycle instead of the meter's. The 3 h limit does not reach the span. Wanted: say what a silent reading does to a span, keep the metered basis, and add heat counter with failing mode to the house table.
   Carry: R13-SEAM-LEARN-EVIDENCE
2. architecture-unsound, section 2 and "Neighbours". "No samples gives way" gets two owners: one function over `anchor` and `count` here, the restore rule in `thermal_learning.py` in design/r13-emitter-known (7b3d3124, shape 4, its first commit). That design expects to read this one's count; this note does not name it. The two differ: there `capacity_envelope` is exempt, as count 0 marks a measured floor; here it shares the `cop` row, which has one `count`. The `house` row likewise holds three keys with one count. Wanted: one owner, the order of the two groups, the exemption, and a count per key where keys differ.
   Carry: R13-SEAM-LEARN-EVIDENCE
3. class-open, section 4. `_record_accuracy` closes the `DefrostWindow` before `fold_flow_lift` asks, so reading the open window there finds it empty. With a supply sensor and a defrost at minutes 10-20, that later store ask answers "no reason" on the prototype; a defrost standing at the cycle is refused (`rev.py store`). #5347 itself says the window must be read before that close. The finder's matrix shows 0 and does not see this. Wanted: the closed interval's observation reaches the asks that follow the close.
   Carry: #5347
4. class-open, section 2. #5120 names `accuracy` among the records that outlive a sensor. It has no row and no refusal; after a replaced room sensor the prototype keeps it (`static` check; `spike/swap.py` does not count it, so "17 of 21 to 0" leaves it out). Wanted: a row, or the reason it stays.
   Carry: #5120
5. product-tradeoff-regression, section 3, `tank` on idle plans. A tank warmed by something else (wood coil, solar) while the pump idles is called a hot-water charge, although the power meter reads 0. House folds 239 / 199: all 40 idle intervals are lost, scale 1.0007 / 0.9886 (true 1); null, tank not warmed: 239 / 239. Wanted: no charge where a power reading shows the pump drew nothing, and this house in the table.
   Carry: R13-SEAM-LEARN-EVIDENCE
6. harness, "Three twin harnesses the issues name are on no ref found". They are on refs/heads/probe/r13-find-D12-s3-neon, -D7-s2-neon and -D2-s4-neon. On base / prototype: h71 failing checks 9 / 0; h72 admitted 1 / 0; m5 solar sensor swap voids 0 / 1. The D7 twin reads the same on both (stale outdoor 2 / 2, silent lower floor 1 / 1, away 1 / 1); for outdoor and away it writes the freeze question by hand, so it cannot move. Wanted: name these as the failing tests, and for the D7 twin say what replaces it and why.
   Carry: R13-SEAM-LEARN-EVIDENCE

## Decision: owner
- Question 2 asks only about a *replaced* meter. The rule also fires when a sensor is *added*. Adding a power meter, heat meter, flow meter or return sensor voids the learned COP and the emitter strength; the base voids nothing for these four. A solar sensor voids the solar aperture; a valve-outlet, house-flow or house-supply sensor the emitter strength. The note's update section does not say so. Ask both halves.
   Carry: R13-SEAM-LEARN-EVIDENCE

## Confirmed by my runs (base / prototype)
- Opening x1.75 for 8 h: +0.171 / +0.032, closed +0.002 / +0.002 (2 seeds). Idle charge, one house and day: 1.80 / 0 kWh as space heat; null 0 / 0.
- Finder's defrost matrix, folds only mid-interval: 14 / 0. Late counter, charge unseen, 10 and 15 min late: 8 / 0 spans with a figure.
- Rule 5 on a room sensor in 0.5 K steps (not in the note), 15 days: true 1.0 gives 1.009, 0.994 / 1.009, 0.994; true 1.3 gives 1.294, 1.310 / 1.294, 1.312. No bias added.
- Gains learning on and weather that varies: the joint fit takes every fold and rule 5 does not act, but the opening moves only +0.021 on both.
- Stored data: no id recorded, or the same ids, voids nothing.

## Notes for the fixer
- The COP fold and the emitter learner keep their own defrost rule (`thermal_learning.py:1068`, `:661`); the emitter refuses an interval that section 4 says replaying kinds fold. Make it one rule or state the exception.
   Carry: R13-SEAM-LEARN-EVIDENCE
- Not in the prototype, so unproven: `needs`, `anchor` and `count`, the zone-ratio bound, the humidity limit, the marks. Each needs its failing test and null.
   Carry: R13-SEAM-LEARN-EVIDENCE
- `without_swapped` logs "its temperature sensor changed" for a power or flow meter too.
   Carry: R13-SEAM-LEARN-EVIDENCE
- The valve's false shift is sent to R13-EMITTER-KNOWN, whose design does not list it as received.
   Carry: R13-EMITTER-KNOWN
Not run: suites, golden fixtures, plan matrix, architecture score.
