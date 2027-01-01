Design review: revise 7b3d3124b0c5e19b4c32a1ec9b62f957395a4f08 harness

Base d162a52a6ae45f8774d5795d4018bd75d8fc53a0, plan e4dd4e526652. Measured with my own scripts in rv/ (figures.txt), on the base and on the base plus spike/prototype.patch.

## Revise
1. design.md "What is wrong, measured", "Why this way round is the safe one", null control row 2, "What a home sees": every figure comes from one house, the default 5 kW pump (17.5 kW heat) on a loss of 0.15 kW/K. There the nameplate is the stronger figure. For floor heating it is the weaker one as soon as the pump fits the house, and then the change runs the other way: the plan believes more and the written flow falls.
   | one zone, floor | nameplate / first | flow written at -15 C, today -> new | room at -15 C if the nameplate is true, today -> new |
   |---|---|---|---|
   | 3 kW, 0.15 | 0.94 | 34.7 -> 34.2 | 21.0 -> 20.7 |
   | 3 kW, 0.20 | 0.49 | 39.5 -> 34.4 | 21.0 -> 17.7 |
   | 3 kW, 0.25 | 0.27 | 44.3 -> 35.3 | 21.0 -> 15.6 |
   | 5 kW, 0.30 | 0.38 | 43.1 -> 37.5 | 21.0 -> 17.6 |
   Over pump 1.5/3/5 kW, loss 0.1/0.2/0.3, learned scale 0.6/1/1.5 and three weathers the written flow falls in 44 of 62 cells for one floor zone, 27 of 62 for floor over floor, 5 of 62 for radiators over floor, 0 of 62 for radiators. 37.5 C may well be the right curve; the note does not argue it, and its own test (too strong a belief leaves rooms cold) speaks against the change here. Part of it is emitters._series_first: near the default slab transfer of 0.8 kW/K the first figure jumps to SERIES_CAP, 4 times the need.
   Wanted: the two tables over pump size and loss; the rule for a house where the nameplate is the weaker figure, with its reason and figures on both plants; the direction stated per kind; test 1 and a golden or test at a pump that fits a floor house.
   Carry: R13-EMITTER-KNOWN
2. design.md "The shape" 1: the brief and ADR-R13-008 size the figure on the house's design temperature. The note keeps the fixed 36 K of emitters.DESIGN_LIFT_K (-15 C) and does not say so. No setting holds a design temperature. A radiator house in a colder place is then asked for 57.2 C at -20 and 64.1 C at -30, above the 55 C written cap. Wanted: say that it stays fixed and what that costs, or where the temperature comes from.
   Carry: R13-EMITTER-KNOWN
3. Null control table: no row for a house with a learned loss. The figure is sized on the configured loss, the curve on the learned one. Learned 1.5 times: 66.1 C at -15 (today 27.7). Solved and replayed on radiators that fit the true loss, -8 to 0 C: coldest room 15.9 today, 17.0 new, 16.5 with the strength known; 32.1, 40.9 and 38.1 kWh. Better than today on warmth, 12 % dearer than the known strength (31.98 against 28.65). Learned 0.6 times: 18.0, 18.2, 18.3. Wanted: the row, and why the learned loss is not used.
   Carry: R13-EMITTER-KNOWN

## Decisions, routed
- decision: orchestrator. "No samples gives way" is claimed twice: here in thermal_learning.py (commit 1), and in design/r13-learn-evidence at 1496c1257d part 2, as one function over anchor and count on a row per learner in fabric_learning.py. The roster has no `after` edge between the two groups. Proposed: R13-SEAM-LEARN-EVIDENCE first, owner of the rule; commit 1 here keeps only the table test and the values its rows leave out.
  Carry: R13-SEAM-LEARN-EVIDENCE
- decision: owner. The question in the design's record (hotter water at once, or over some days) is open, and tells only half: homes of point 1 would be asked for cooler water. Put it again after the revision.
  Carry: R13-EMITTER-KNOWN

## Notes for the fixer
- A stored value whose count key is missing: `_gives_way` keeps it today (only == 0 gives way), `_stored_learner` reads it as 0. Under the new rule it would be dropped. Say which, and test it.
  Carry: R13-EMITTER-KNOWN
- design/r13-learn-evidence hands this group the valve's false shift without a pump entity; the note, written earlier, does not list it.
  Carry: R13-EMITTER-KNOWN

## Holds
- Reproduced: curves 25.4 -> 53.5 (radiators), 31.7 -> 34.2 (floor), 27.1 -> 39.7 (radiators over floor); the plan row for radiators (16.57, 15.67, 16.54; note: 16.6, 15.7, 16.5).
- Count rule and re-anchoring: voided heat-loss evidence already returns to 1 with count 0, so nothing kept on purpose is lost there. The hot-water snapshot carries its count.
- Other design/r13-* notes that exist as text (per-room-r5, gate-three-v3, one-date-v3, help-page-v4) claim none of these seams; five -wip refs have no note yet.
- Not checked: the nine golden moves, the learner times, old emitter records, zone groups, combi, several kinds, the architecture score. No suite was run.
