Design review: approve a0d1ee4bdde55596c71a4c2f37c3db5d5b76b07c

Base 4989674191b5; prototype = base + spike/prototype.patch. All figures are my own runs (rv/, rv/figures.txt). No fixer starts before the two decisions below are ruled.

## First review's points
1. One house only, floors fall: settled. 62-cell grid: falls 6 / 0 / 0 / 0. Four floor plans equal by hash on both trees.
2. Design temperature: settled. Its three cases reproduce (60.6 against 52.9; 16.60 for 16.80; equal at the pump's limit).
3. Learned loss: settled. All four rows reproduce (15.72 for 16.67 if the learned 1.5 is believed).

## Attacks on the weaker start
- The 6 cells: harmless, but the cost is misstated. The 45 C cap costs up to 2.4 K (5 kW, 0.30 x1.5, -10 C: 18.6 C), not 0.2 K. In all 6 the pump gives out first: full power holds 13.0 C there, 19.9 C in the mildest cell.
- Kinds not run: combi, second source, fans, two kinds in a zone, unanswered floors, zone groups; 16 houses, 89 cells each. Flow falls only in combi with one floor zone, 8 cells, all at the cap. A slab fed around the valve was not run.
- Plans, 5 kW, 0.15, coldest room if the first figure is true, today -> new: combi 14.87 -> 16.83, radiators and floor in one zone 16.10 -> 16.61, groups radiators over floor 15.28 -> 16.78. Groups floor over floor: 40.3 kWh both.
- First hours after updating: no shock. First 3 h 15.0 kWh before and after; coldest room in 6 h equal within 0.03 K on the same real house (tank at 26 or 32 C, three houses).
- First to last sample: the strength nears the truth from the start without passing it (radiators, truth 2: 1.04, 1.15, 1.63, 1.90 after 1, 2, 6, 24). Floors that fit their pump: as on the base.
- Stored samples: no flow falls by more than 1.3 K. Radiators proven strong get hotter water again: truth 4, 6 samples, 31.9 -> 40.1 C at -15; 24 samples, 34.5 C. A day costs 15 % more (49.8 against 43.4), room 0.6 K warmer.

## Decisions, routed
- decision: owner. Hotter water at once, or over some days? "At once" leaves the design as it is: today's plan leaves radiators over floor at 14.9 C for a promised 16.9 if the first figure is true, and the first hours draw no more. "Over some days" changes it: a stored start date and a moving start, which no part of the note owns. Its gain: if the nameplate is true, "at once" costs 83.7 against 43.0 on a cold day; halfway costs 59.0, but leaves 15.9 C if the first figure is true. I recommend at once.
  Put with it what the note omits: one house was measured. In #5067 the nameplate gave 22.4 C, the first figure 20.5, the house 22.2 to 22.4. Without samples that house now starts at the first figure. "Neither figure is measured" is not true of it.
  Carry: R13-EMITTER-KNOWN
- decision: orchestrator. The roster edge `after: R13-SEAM-LEARN-EVIDENCE` is still missing.
  Carry: R13-SEAM-LEARN-EVIDENCE

## Where the two designs differ (learn-evidence at a1e905b18208)
- A value with no count: here it gives way (part 4, test 4); there it is kept, as the #5070 pin in tests/guard_pins.py demands. That design owns the rule: drop "or with no count key" from test 4.
  Carry: R13-EMITTER-KNOWN
- Count 0 in the emitter record: a seed from the older store has count 0. `taught` and test 4 would drop it; the null table keeps it. Exempt `seeded_from_evidence`, or drop seeds on purpose: one at position 0.1 stays at 30.4 C at -15 where an unsampled house gets 53.5.
  Carry: R13-EMITTER-KNOWN
- Agreed: `adopt_house` counts at least 1; the valve's shift needs a loop seen to run and no defrost in the interval.
  Carry: dismissed: both notes already agree

## Notes for the fixer
- tests/features_model.py on the prototype: 10 checks fail, then it stops at the removed `emitter_evidence`; later checks are unseen. Most rest on the old straight line. One does not: "the settlement credits no fixed tank charge more than it cost" (0.080 on 4.114 paid, 7 C). The base fails it too at evidence 1, so the start spreads an old fault to unsampled houses. Explain or repair it; do not re-pin.
  Carry: R13-EMITTER-KNOWN
- "The ceiling never lowers what the nameplate figure asks" (tests/features_model.py:12384) is reversed by part 3 and not in the note's list of checks that change. Claim it, with the pump-limit figures above.
  Carry: R13-EMITTER-KNOWN
- `valve_ua` in the prototype returns the nameplate for a house without a valve whose fans stand still (1.167, base 0.700 kW/K). Ten simulated hours are equal; keep the base's sum.
  Carry: R13-EMITTER-KNOWN
- Budgets reproduce: 13937 of 13936, 16627 of 16625.
  Carry: R13-EMITTER-KNOWN

Not run: other suites, the moved goldens, seat token count.
