Design review: revise 7a3e5ec2e0475d773bbfa45d20ba68af8b429dbb product-tradeoff-regression, class-open

Group R13-SEAM-LEARN-EVIDENCE, second round. Base 4989674191, prototype = base + spike/prototype.patch. Figures are base / prototype, my own runs (rv/, rv/figures.txt; "wt" there is the prototype). The six points of the first review are settled. Two points are open, both small; the direction stands.

## To revise
1. product-tradeoff-regression, design.md section 4, "Kinds that read one instant (metered heat, ...) refuse a defrost anywhere in the interval". A heat counter beside an electricity counter reads no instant: its span holds what the defrost cost. Below 0 C the base folds such spans and plans with the COP the counters show. The prototype folds only spans without a defrost, so its COP comes out too high, or is never learned. Two counters, 200 half hours, a 6-minute defrost that ends before the read (`cop_frost.py`):
   | outdoor, a defrost every | COP folds | planned COP over counted COP (1 is right) |
   |---|---|---|
   | -1 C, 60 / 90 / 180 min | 99, 99, 99 / 0, 33, 66 | 1.000, 0.998, 0.993 / 1.021, 1.047, 1.026 |
   | -6 C, 60 / 90 / 180 min | 99, 99, 99 / 0, 33, 66 | 1.003, 1.000, 0.997 / 1.074, 1.061, 1.031 |
   | null: no defrost, -1 and -6 C | 99 / 99 | 1.000 / 1.000 |
   | perturbation: prototype, metered kind folds again | 99 | 0.993 to 1.003 |
   A heat meter in kW goes the same way (-6 C, every 90 min: 1.031 / 1.104); there the rig gives the interval's mean, a momentary reading was not tried. From 0 to 5 C both trees refuse alike: that is the frost band's own rule.
   At longer intervals the refusal is total. Interval 120 min, a defrost every 90: COP folds 99 / 0, draw ceiling asks let through 98 / 0 of 99, store asks 396 / 2 of 396. At 60 min: COP folds 99 / 33. So this house learns no COP in frost weather. The note measured the cost of refusing for the house loss only, and its house table has no defrosts.
   Wanted: a counted span folds a defrost that has ended, as on the base, or the note shows what else carries that loss below 0 C; a rule for how far back an instant kind looks that does not grow with the interval, or its cost stated; and this house, with defrosts, in the table at 30 and 120 min with its COP.
   Carry: R13-SEAM-LEARN-EVIDENCE
2. class-open, section 2b and "Neighbours" (a). The count rule names one exception, `capacity_envelope`. There is a second: an emitter record seeded from the older store has count 0 by design (`seeded_from_evidence`). The prototype still loads it (strength 1.309 at position 0.4, in use on both trees), but `taught` of its count is False, and (a) hands the emitter record to that rule without an exception. Followed as written, a home that updates from v12.0.0 loses that strength.
   Wanted: this note owns the rule, so it names the exception: a seeded record is asked for its seed, not its count. One line, and a row in counts.py.
   Carry: R13-SEAM-LEARN-EVIDENCE

## The first review's points, by own run
1. Silent mode beside a heat counter: settled. 99 / 99 folds at every 10th, 3rd and 2nd read, metered basis earned.
2. One owner of "no samples gives way": settled but for point 2 above. Count 0 that loads: 3 of 6 / 0.
3. Defrost lost at the window's close: settled. Store, ceiling and metered asks after a defrost at minutes 10-20: admitted / refused. Point 1 above is what that refusal costs.
4. `accuracy`: settled, two rows and the reason the history stays. Pairs that outlive a sensor: 17 / 0 of 21.
5. Tank warmed by something else: settled. 239 / 239 folds, scale 1.0007 on both.
6. Twins: settled. h71 9 / 0, h72 1 / 0, return-sensor swap 0 / 6, twin7 6 / 0, 1 / 0, 3 / 0 with equal nulls.

## Attacks that held
- Update: stores written by the base after 70 cycles (one zone; two zones with heat meter; valve with a seeded strength) load with no learned value changed. No release wrote a loss value without its count; 3,757 re-anchored stores give no value other than 1 with count 0.
- A mode entity that flaps in seven patterns, at 30 and 120 min: 24 to 119 of 120 folds, never none (base 119).
- The three questions ruled by the lead are as the note recommends.

## Notes for the fixer
- `last_on` has no guard against a clock set back. One defrost while the clock runs 400 days ahead, then right again: two days later metered asks let through 96 / 1 of 96, until a restart or the next defrost. Use `drift.not_ahead`; the marks of part 4 need it too.
  Carry: R13-SEAM-LEARN-EVIDENCE
- A heat-loss refit accepted under v12.0.0 in a house with count 0 is lost at the update (1.4 / 1.0). I did not show that a house can get there. Say so under "On updating".
  Carry: R13-SEAM-LEARN-EVIDENCE
Not run: suites, goldens, plan matrix, architecture score. No token count is reported by this harness.
