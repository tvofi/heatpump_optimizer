INCOMPLETE
# Design review of the power loop, round 2, made beside the designer
Read at 00bb1e5f74 and the note's working text of 01:28Z. `design/r13-power-loop` is not frozen on round 2, so there is no verdict yet.

## Findings by weight (the full text is in FOUND.md, letters as there)
1. (A) **A draw that climbs is never a level.** Who: second heat source, wood stove, one tank for both. Line: `power_loop._note_level`, `moved`. What happens: 1 of 132 solves was on a level; 10.6 of 31.1, 5.8 of 19.7 and 7.8 of 9.2 kWh a day are drawn over the plan, before and after. Should: only a fall starts the wait again, or the houses table names the house and its loss. Proven: the design's own runs counted; the cause by the code and the 15-minute means.
2. (B) **A minimum that is right gains nothing.** Who: a house whose minimum is over about 0.8 of the level its pump holds, without a power switch. Line: `LoopPass.aim_kw`, `solve_record.run_level`. What happens: no level; 13 of 24 running steps booked under what the pump draws, 4.9 kWh on 10.7. Should: the configured minimum is a level too, or the house is named. Proven: run (law and one solve).
3. (C) **Plans under the minimum temperature on a level.** Who: two zones with a limit just over the level (16.84, minimum 17.0). Should: a closed-loop row that is on a level, or such a level is not taken up. Proven: the note's own figure.
4. (D) **The level of one run binds later runs, hot water, pins and the start price.** What happens: the day's planned energy moves -2.3 to +4.8 kWh at a run's start and back after its end. Should: measured and said. Proven: read, and the note's table.
5. (E) **Three groups in flight rewrite the lines this edits** (solve inputs, caps and floors, solve record) and the note names none. Proven: read on their branches.
6. (F, G, H, I) A sentence on the full tank that is not what the code does; an estimate that outranks a measurement; intervals over 30 minutes unmeasured; one name for two minimums. Proven: read.

## Followed and found right
- The rule for limits asks the solver's own function (`runs.off_under_floor`) with the solve's own limits, so the two cannot disagree; under a 3.0 kW limit the plan is today's, step for step (the design's log, wood stove).
- Without a level `on_level` returns the same two objects, and the null houses run on them.
- The arbiter maps and aims by the band without the level, so a level does not hold itself up. A pump whose frequency the plan writes is left out.
- The record behind the price tiles and the fuse advisor is the house's own solve. The loop's state has one owner; nothing is stored or learned.
- The law holds a level as written: minimum 1.0, plan 0.6, standing at 2.5, held from minute 15.
- The group has no open carry.

## Unread
The newest heads of the write door and the hold ledger against what the note needs of them; honest saving, day record, quick solve and the what-if page; the learners' refusal of copied asks, which the spike leaves out.

Left: the verdict on the frozen head, the closed loop for B, the two-zone row, and who else reads the asked level.
