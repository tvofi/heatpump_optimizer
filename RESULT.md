Done

Design review: revise
Head read: 0276afdb72513e1385e5b1a2f2cbd32172400aad (`Design done`, `design/r13-hybrid-source`). One owned answer, its one application in `_solve_hubs`, the comparison, the idle row and the wood advisor hold.
The rule that takes the tank from the source and gives it back does not yet: points 1 to 5. Tracks and tables: FOUND.md on this ref. The tracks were run again on the frozen head's prototype.

## Points, by weight: the line, who meets it, the fix wanted
1. `design.md:27-29, 131, 140`. A boiler that is out is trusted again almost every day, not once. The rule needs every charge since the reading before; the prototype is told the plan's first step or whether one runs now.
   Measured, 28 days, half-hour readings: 1 hand-back with the charge remembered, 30 and 17 without (0.90 against 1.84 and 1.41 K h under 45 C a day). The fact is given to R13-SEAM-STEP-PASS, which has no branch.
   Fix: one flag on `duty_switch`'s record, raised in `note_charge`, cleared when the solve has read it; its test in commit 2.
2. `design.md:110`. A pump that is not steered (duty control off, the default) or has no hot-water set-point keeps the tank warm by its own thermostat, so the tank proves nothing and the answer stays Yes for ever, also with
   the boiler out. Plan, cost, fuse and peak then lose 4 to 5 kWh a day the pump draws; today they have them. Run as a track. Fix: where the pump's report is read, a charge nobody asked for is a No with its own code.
3. `design.md:27`. One half-hour reading under the minimum takes the tank from a healthy boiler: a burner needs minutes to start, and the driven tank's boiler starts at once. Measured, 30 days: 45 to 50 C, 5 minutes to
   start, trusted 42 % of the time, 29 hand-backs, 2.9 kWh of heat a day from the pump; 46 to 55 C with 10 minutes, 71 %. Most of #5164 stays in those houses.
   Fix: hand back on the second short reading in a row: 87 % and 100 %; a dead boiler then costs 6 K h more, once. Give the driven tank's boiler a start time.
4. `design.md:28`, `cycle_fields` in `spike/prototype.patch`. The note forgets the fall when the season switch goes off and on, the prototype on every code: one `unavailable` or stale reading trusts a dead boiler again. Run as
   a track. Fix: `off` and `disabled` alone; one row a code in commit 2.
5. `fall_after`, `tank_c is None`. A charge made while the tank's sensor is unread passes for the source. Run as a track. Fix: an unread tank with a charge asks for a new charge and a new turn.
6. `design.md:11, 99`. A reader is missing: `_maybe_run_fuse_advisor` skips a channel the pump's mode blocks, not a held tank. At -12 C the day it judges a smaller main fuse on holds 16.5 kWh in place of 21.6, and the
   verdict stands a week; when the boiler stops the pump makes the water under that fuse. Size run, verdict read. Fix: a held tank skips the advisor, or it asks with the tank given back.
7. `design.md:110` against `125`. Section 6 rests on a help text that says to set the pump's thermostat below the source's; the text has no such sentence, and "only while its sensor reads below the minimum" is untrue of a
   pump that is not steered. Fix: both in the text.

## For the builder
- Carry: `hot_water_reason`'s codes need translated states beside `refusal` and `freeze_reason` in `strings.json`, six languages, and README's table of the hybrid entities; neither is in commit 5.
- Carry: line 82 accounts for 21 of its 24 kinds of house; name the other three.
- Carry: Home Assistant's stop gives back the power switch, not the hot-water set-point. A gate that stood for idle steps now stands for months: settle with R13-SAFE-STOP who gives it back. Read, not run.
- decision: orchestrator. Free solar power heats the tank today and not a held one (`design.md:139`, open): decide it or name it in the option's text.
- Simpler, if point 1 finds no owner: no proof of work at all, handed back until the season switch goes off and on or a restart. With point 3's fix boilers that start at 46 C or above with 12 kW were never handed back in the month.

## Followed and found right
- One owner each: `store_short_of_tap` for "too cold", `freeze_fields` for the learners' wider question, `legionella.py` for the cycle. The what-if solves through the same `_solve_hubs`.
- The comparison of a held tank does not move with the tank: 46, 50, 54 and 60 C give the same cost and saving to the digit.
- A cooling rate of exactly 0 is out of reach of form, service, learner and store. Away keeps its own floors. A stale plan falls back to the baseline row with the full set-point.
- R13-HOT-WATER-WISH (`f43e4d25`) raises floors per step and touches none of the held tank's four parameters: either order works.
- #5170 apart and first is right: no group below it is needed.

Left: the designer froze the note before these points reached him, so none is answered in it. Unread: the sibling designs for the stop, the pause and the hold ledger. Not run: #5170's harness, the tests of the five commits, any suite.
