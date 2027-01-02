Done
Design review: revise 1597c59d6340c1b3d0609e72dbee5e6aa82e6364

Class: harness (1: the text builds another start than the one measured), architecture-unsound (2: one fact in two lifetimes). Two sentences and one correction, no new design. Nothing in the note changes a home's plan and the gate stays shut; both are right. Numbers in brackets are those of FOUND.md. Rows: my runs on the harness of e1f06b221fcb or 0859267645, weather named; the newest head was read, not rerun.

## Findings, by weight

1. (17) Any house where the law runs, through R13-NZONE-ROOM-LAW. "Each plan also starts from the last plan's ceilings" (In short, test 6, the last section). The harness carries the whole last plan, pump heat and ceilings (`from_standing`), and only that pays. Ceilings alone, sunny room, weather 1: 125.5 against today's 120.1, +5.4. The whole plan: 108.2, -11.9. The room law's part 1, point 5 also names the ceilings only, with the pump's heat from the first plan. Should: "starts from the last plan, its pump heat and its ceilings", in all three places. Proven by run, one weather.
2. (13) A house under control that restarts. Rule 1 stores "seen open and seen regulating"; where the offset lives is not said, and the shift is in memory (`ValveCurveShift()` in thermal_learning.py has no store). The gate is then open and the correction gone, the state the note prices at up to 28. Should: fact, offset and slope stored as one, and test 5's restart checks the offset. Proven by reading.
3. (15) The one weather that keeps the gate shut is a house E3 does not let in, and so are most of the proof's. "E3 would let in that room alone": in ten days of today's plan, weather 0, by the harness's own calls, every room of four cells, the equal rooms among them, calls all the time, and E3 answers that with `always_calling` (over 95 %); only the sunny room stays under it, at 0.94. So +4.8 (and +2.8, +4.7 with the valve 3 K off) cannot hold the gate, and "the equal rooms' bad weather first" sends the builder to the wrong row. What decides is the admitted room alone: sunny room, before rule 3's last change, +3.2 in weather 0 and +2.6 in weather 3 (floor 0.1). Should: say for each row whom E3 admits, run those rows first; a cell that admits nobody proves the readings only. Proven by run, weather 0; the other weathers' calls were not counted.
4. (6) On/off thermostats and actuators. Rule 5 keeps the measured share there. Read once each half hour it teaches 0.51 of the truth in the room at 17 and the law costs +37.5; the law's own opening teaches 1.56, +12.8 (weather 0). Neither clears. That their rows are owed stands in the answers only. Should: a line in the table of houses, they stay out until their rows clear. Proven by run, one cell.
5. (16) Every house the outlet rule serves, the hotfix's too. The offset is the smallest gap ever seen and nothing brings it back. The class alone on a made tank and curve, true offset 2 K: with noise of 0.3 K it finds 1.1, with 0.5 K 0.8 after ten days and 0.4 after sixty; with the tank's top 2 K warmer than its sensor while charging 0.0, with 4 K -2.0, the wrong side. Noise is named as open, layers are not. Should: layers named, one row, and the hotfix told before it is merged. Proven by run without a house. `Carry: the outlet hotfix (item 16)`.
6. (12) A room whose thermostat reports idle at its setpoint. `_nzone_vectors` sets `water_moves` false and `_open_parts` gives 0, whatever rule 5 says. Should: say which of the two counts. Proven by reading.
7. (10) After "evidence lost: C11, then the same" today's plan runs on which learner? And nothing tests the first write, when the copy takes over. Should: one sentence, one test.

decision: orchestrator: built now, this group changes no home's plan; the gate's commit waits for rows. Whether it takes a slot before R13-NZONE-ROOM-LAW has landed.

## Followed and found right

- "The copy starts empty". A month on main's readings, seven days of shadow, one room at 17, weather 0: a copy of what main has learned +47.3 (coldest room -1.28 to -1.70), an empty copy -8.0. One small emitter at wanted: +84.8 (-5.30 to -5.77) and 0.0. Both on the harness of e1f06b221fcb.
- The row the note calls not run, today's plan with the same extra start: sunny room, weather 1, no change at all (120.13 twice on main's readings, 108.72 twice on the corrected). The gain of the start is the law's.
- Stored figures instead of `reason`: with a start three times too weak `reason` is None while three rooms have been taught no day; with one three times too strong it never is.
- A start three times too strong comes right within 4 % in ten days; three times too weak within 7 % in equal rooms, 14 to 16 % low in the room that differs.
- The valve turned by hand 3 K down or up, equal rooms, weather 1: the law still gains 40.4 and 51.0.
- The sun struck from the balance: my count of its worth was -0.1, +1.1, -1.0.
- The table of e1f06b221fcb: every mean, error and weather above the floor comes out of its rows. No opening is counted twice in the plan; E3 and the learner read the same report.

## Left

Left: nine weathers for every row above (each is one or two); a rerun on the newest harness, which was read only, with its shift in warm rooms; the outlet hotfix, not on origin under the name the note gives; R13-SENSOR-PLACEMENT, read in part.
