INCOMPLETE
Design review: revise 05ec43724dbec5442b00df608f9b541544ac77cc architecture-unsound
The head moved to 5db77edc06e84f1dcd16341f2890698149be8fb7 when my time was up. That difference is not read, so this verdict is on 05ec43724d only. By a search, not a reading: the new note names `solve_lead` or `held_record` on 0 lines, the one judged here on none.

# Design review of the power loop, round 2, made beside the designer
One point sends it back: one line of code, one test, one line of the harness. ADR-R13-002 allows no third review, so it can as well be the builder's first failing test (`decision: orchestrator`). The rest are carries. Full text with the same letters: FOUND.md.

## The point
1. **On a slow machine the first plan on a level asks the running pump for more than the level.** What the pump runs now gets a second owner.
   Who: a house on a level whose solves take 60 seconds or more (`solve_gate.expected_s` is 0 under that, and nothing happens) and land in the first half of a quarter of an hour.
   Line: `solve_lead.held_kw` and `solve_lead.landed`, called by `solve_pipeline._plan_and_commit`. The note names neither.
   What happens: for the part of the step that is gone the solve counts what the old plan asked, 0.6 kW, not the 3.2 the pump drew. It books the step at the level, 3.2, and `landed` asks the rest of the step to make up that mean: 3.49 kW with a tenth of it gone, then 3.85, 4.31, 4.93, and 5.80 with half gone. The loop aims at that and the pump speeds up; on this step nothing brings it down again, and the draw, no longer over its aim, loses its level.
   Should: in the part that is gone a leg that runs counts at the level; `held_record` has it as `record.band.held_kw`. With 3.2 there the step stays at 3.2 (run). Failing test: a plan on 3.2 after a plan of 0.6, landing with 0.4 of the step gone, asks 3.2. The closed loop calls neither function, so no row could show it: let it, at solve minute 5.
   Proven: run on the product's own functions. Two whole solves, radiators and floor, book 3.2 in each of the first five steps and land at 4.93. On that the law writes one degree over the water, and the closed loop's pump draws 4.48 kW ten minutes later, its level gone.

## Carries, each `Carry: R13-SEAM-POWER-LOOP`
2. (A) A draw that climbs is never a level: `_note_level` starts its 15 minutes again at a rise as well as at a fall. Second heat source, wood stove and one tank for both were on a level in 1 of 132 solves and draw 10.6 of 31.1, 5.8 of 19.7 and 7.8 of 9.2 kWh a day over the plan, before and after. Should: only a fall starts it again, or the houses table names them; #5064 does not close on "the plan follows the pump" for them. Proven: the design's runs counted.
3. (B) A house whose configured minimum is right gains nothing: no level under 1.27 x the minimum, and `run_level` drops one at it. With minimum 2.5 and no power switch radiators book 13 of 24 running steps under it, 4.9 kWh short on 10.7. Should: a line in the houses table and in the docs that the option for whole runs (`clamp_planned_levels`) is for that house. Proven: run, law and one solve; my closed loop never started the pump and says nothing.
4. (D) One run's level binds the whole horizon, so the day's planned energy moves -2.3 to +4.8 kWh when a run starts to hold and back after its end. Should: planned kWh and cost, solve by solve, over one day, and a line on what the cost sensors show. Proven: read, and the note's table.
5. (C) No two-zone house on a level has been run. One solve under a 4.0 kW limit plans 16.84, minimum 17.0; the closed loop held no level, as the note now says. Should: a row that is on one. Proven: the design's logs.
6. (G, H, I) The learned capacity ceiling, an estimate, drops a measured level; solve intervals over 30 minutes have no row; one name carries two minimums in the solve copy. Proven: read.

## Order, `decision: orchestrator`
7. (E) R13-SOLVE-INPUTS, R13-CAPS-AND-FLOORS and R13-SEAM-SOLVE-RECORD rewrite the lines this edits, and "Cost and order" names none. After the first, `run_level` reads `inputs.limits.power_caps_extra` and can have one call site instead of two. The group's entry lists three files; the spike edits seven more.

## Followed and found right
- The rule for limits asks the solver's own function with the solve's own limits; under a 3.0 kW limit the plan is today's, step for step (the design's log).
- Without a level `on_level` returns the same two objects. The arbiter maps and aims by the band without the level. A pump whose frequency the plan writes is left out.
- The record behind the price tiles and the fuse advisor is the house's own solve, and the advisor's question now carries the level with words of its own.
- The law holds a level as written: minimum 1.0, plan 0.6, standing at 2.5, held from minute 15. The loop's state has one owner; nothing is stored or learned.
- The two readers that refuse copied asks are enough: the heat scale's own probe gets its rows through `judge_ratio` only.
- The group has no open carry.

## Probes beside this file, run from the spike's tree like its harness
`rpl_landing.py` (the two functions and the law), `rpl_landing_solve.py radiators:19.3 floor:19.8` (whole solves), `rpl_level_law.py` and `rpl_right_minimum.py` (3).

## Unread
The newest heads of the write door and the hold ledger against what the note needs of them; honest saving, day record, quick solve, the what-if page; the spike's asks script beyond its figures.

Left: read 05ec43724d to 5db77edc06 against point 1 and give the verdict on that head; then the parts under Unread.
