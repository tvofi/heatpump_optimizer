Design review: approve 9cab63b45e1c77fd9f7405cefff07af7ca4c9ee3

Group R13-SEAM-LEARN-EVIDENCE, third round, delta only. Base 4989674191, prototype = base + spike/prototype.patch. Own runs: rv/, rv/figures.txt ("wt" there is the prototype). Both points of the second review are settled.

## The two points
1. Ended defrost: settled. `cop_frost.py counters -6`, 30, 60 and 120 min, a defrost every 60 / 90 / 180 min and none: COP folds, planned over counted COP and house scale equal the base in all 12 cells (99, 99, 49 folds; ratio 0.997 to 1.013; second round up to 1.074). The look-back no longer grows: at 120 min, a defrost every 90, store asks let through 68 of 100 (base 100).
2. Seeded record: settled. Count 0, strength 1.309 loads; by count alone False, by count or seed True; never seeded: nothing loads, False.

## Were 30 minutes a good choice? Yes
Own water model (`water.py`, -6 C, 120 h, 6-minute defrosts at any phase; the pump is back at full heat after 10 or 25 min). Error of the learned charging offset in K, samples kept in brackets; 5 samples are needed before it is used. Interval 120 min:
| buffer, defrost every, back after | base | 10 min | 30 min | 60 min | 90 min |
|---|---|---|---|---|---|
| 50 l, 45, 10 | -0.56 (50) | -0.15 (35) | -0.02 (10) | none (0) | none (0) |
| 50 l, 45, 25 | -2.49 (50) | -1.03 (35) | -0.16 (10) | none (0) | none (0) |
| 500 l, 45, 25 | -1.46 (45) | -0.51 (35) | -0.12 (10) | none (0) | none (0) |
| 50 l, 90, 25 | -0.11 (53) | -0.07 (46) | -0.01 (35) | 0.00 (16) | none (0) |
- All 24 cells (50 and 500 l, 45 and 90 min, both ramps, intervals 30, 60 and 120): 30 minutes stays within 0.18 K, 10 misses by up to 1.03 K, 60 learns nothing at a defrost every 45 once the interval is 60 or longer.
- No defrost sensor: the look-back does nothing, both trees equal at 30 and 120 min (offset -0.75 and -0.88 K, all asks let through).
- The finder's matrix, defrost rows: 14 of 16 on the base, 1 of 16 here, the metered COP baseline (frozen while a defrost stands, folds once it ended). That is the base's own rule and right by point 1: do not drive it to 0.

## Notes for the fixer (handoff-wip/r13-learn-evidence-wip at e1dec34b16)
- `learning_freeze.py` there still has METERED_SPACE_HEAT in `_INSTANT_KINDS`, and `Stood.since` answers a defrost over the whole interval. Built so, it brings back point 1 of the second review. Change: metered heat refuses only a standing defrost; store, ceiling and comfort also one that ended at most 30 minutes ago. Keep the whole interval for offline, fault, cooling and external heat. `_freeze_facts` needs two facts, standing and ended, not one.
  Carry: R13-SEAM-LEARN-EVIDENCE (item look-back)
- The heat curve's supply figure (`fold_flow_lift`, the SPACE_HEAT ask before `flow_bias.observe`) reads the water at one instant but is asked as a kind that folds a standing defrost. The base refuses that. Direct plant, a defrost every 45 min, 30 min interval: figure off by -2.68 K on the base, -4.00 K here, -0.24 K when asked as an instant kind; planned COP 2.128 / 2.142 / 2.015 against 2.049 metered. Every 90 min: base and prototype equal (-2.95 K), repaired -0.12 K. It prices only with "Price the supply temperature lift" on (off by default), and by 0.7 %, so no revise. Ask it as an instant kind, keep the room-air and room-source refusals it has today, and add the failing test with its null (no defrost: 0 K).
  Carry: R13-SEAM-LEARN-EVIDENCE (item curve-supply)
- Pin the bound from both sides: at 120 min a defrost that ended 29 minutes ago is refused and one that ended 31 minutes ago is let through. Test the matrix at 1 of 16 by name, not by count.
  Carry: R13-SEAM-LEARN-EVIDENCE (item bound-test)

Not run: suites, goldens, plan matrix, architecture score, the designer's heat-meter cells. No question for the owner. No token count is reported by this harness.
