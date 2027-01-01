# State, 1 January 2027

Base read: `d162a52a6ae45f8774d5795d4018bd75d8fc53a0` (handoff-wip/r13-hotfix-joined). Write door read: `8c555d25f0` (its -wip twin).

Done
- The finder's harness at the base: mean error 0.960 kW at a 1 K step, 0.600 at 0.5 K, 0.080 at 0.1 K. The hotfix does not move it, since no hysteresis is read there.
- `draw_range.update_floor` already learns the lowest level a pump draws and `solve_band` books it, but only where the plan's levels are clamped. A home with a flow set-point and no power switch is not clamped.
- There a higher minimum alone changes nothing: with no start price the plan does not commit to runs. Same house, minimum 2.4 kW: 14 of 24 running steps under it; clamped, 0 of 16.

Next
- Closed loop, real solver and arbiter: today, learned floor with committed runs, committed runs alone; then a week, to see whether the floor climbs.

Ruled out
- Raising `min_electrical_power` alone (above).
- A step under the water for pumps whose hysteresis is read: the hotfix's own grid counted 1586 starts against 1070, and no setting gives the stop hysteresis.

Measured since (1 K step, hysteresis not read, harness `r13_power_loop.py`, 30 h, house and pump independent of the planner)
- The level a run holds is no constant of the pump. A cold run follows its plan (asked 2.0, drew 2.0); with the water at 55 every ask from 1.3 to 2.9 kW draws 3.9 until the pump stops. A learned floor is the wrong fact, and gathered 32 to 34 of its 48 samples in four days.
- Floor house, kWh over the plan: today 10.3, the held level told to the solve 6.0, runs committed at the configured minimum 1.8. Cost -0.20 of 29.3, starts 5 to 2.
- Light house: no arm moves more than 0.04.
Running: heavy, hot water, buffer, two zones, radiators, valve, half-degree step, another solve minute, and the two null rows.

# Continuation, 20:10Z (seat b)
- Base is now origin/main `4989674191b5`. The harness was recovered from comms snapshot `b82940bc3f` and runs there; its null arm is exactly 0.
- Cause read in the code: `InstallCapability.can_duty_cycle` counts a home without a power switch as able to average below the pump's minimum. The power loop never aims below 1.1 times that minimum, so such a plan cannot be followed. Candidate: that one predicate answers no where the loop drives the set-point.
- Running, 24 h a row: clamp (runs committed), clampfloor (with the learned floor), clampnow (with the level held), on 10 houses; clamp alone on steps 0.5 and 0.1, hysteresis read, return unit, two other seasons.

# 20:20Z
- The runs-committed gain above is not stable: with 6 h settling and 24 h it is 6.7 against 5.9 kWh over the plan (floor), 5.2 against 6.4 (heavy). Measured again over 48 h.
- Arm `now`: while a run holds a level no writable value can lower, that level is the solve's lowest and the plan is runs; nothing else changes. Matrix of 17 rows running.
- Trap found in the code: the solve's band is stamped on the plan and the arbiter aims at 1.1 times its low end, so the held level must go to the solver only, never into the stamped band.
- Spike: `power_loop.py` with the loop's state and one frozen input record, on write door `cac7ac6edc`; 60 closed-loop cases, 7200 minutes, no written value differs.

# 20:45Z
- The held level must stand until the run stops or the pump comes down: cleared as soon as the plan took it up, the next solve asked 0.6 kW again. Fixed in the spike (`design/r13-power-loop-wip`).
- On the spike's own code, 48 h, kWh over the plan: buffer 17.2 to 4.9, floor 8.6 to 1.6, heavy 9.7 to 1.2; cost -0.17, -0.09, 0.00 of about 40; starts equal. Finder's cells: 0.96 kW to 0.12 against the lowest level the next solve may book.
- Runs committed at the configured minimum instead (heavy): 9.0, cost +0.06. Refused.
- Score against the write door dS +0.0014, no structure row over its cap.
- Learners: a window whose asks are 90 % copies of the draw reads as a pump that follows its ask. Such intervals must stay out of that window.
- Running: the other houses, the null rows, the trap of stamping the held level.
Next: the note on `design/r13-power-loop`.

# 20:55Z
- Two rules sharpened after a null run: a level is held only where the step has no value under the water down to 0.3 K (tenths: 192 of 238 passes before, 0 now), and never where the plan writes the frequency. All rows are being repeated on that code (head of `-wip`); rows named above are of the code before.
- Radiators: 4 starts become 8 in two days for -0.87 of 42.7. To be stated in the note.

# 21:00Z, final code of the spike
48 h, two solve minutes each, kWh over the plan / cost / starts, today to held level:
buffer 17.2 to 4.9, 18.1 to 4.3 / -0.17, -0.17 / 4 to 4, 2 to 4; floor 8.6 to 1.6, 9.3 to 0.8 / -0.09, +0.03 / 3 to 3, 2 to 4;
heavy 9.7 to 1.2, 10.0 to 1.8 / 0.00, -0.45 / 2 to 2, 2 to 3; radiators 8.9 to 2.6, 11.4 to 3.9 / -0.87, -1.49 / 4 to 8, 7 to 12.
Move alone: 150 closed-loop cases, 18000 minutes, none differs. dS +0.0014, module_excess_loc 16618 to 16486.
Next: other houses and null rows finish, then the note (drafted).

# 21:30Z
- Valve house: the rule above cost more at all five solve minutes (+0.27 +1.19 +0.11 +0.33 +0.49 of about 17.5). Cause: early in a run the draw still falls by itself; telling 5.5 kW made the plan ask for 5.5 and kept the pump there. New rule, in place of "from the fifth minute": a level is held once the draw has kept it within 15 % for 15 minutes. Head of `-wip`; every row is being repeated on it, valve house first.
- The note is drafted; only its table and the rule row change.

# 21:45Z
- Final rule: held = asked for less for 15 minutes and not come down by 15 %. Counting the time it was asked for that much made the first solve of a run hold 5.0 kW (valve house +0.15 -0.23 +0.26 +0.40). Now valve house +0.15 0.00 +0.06 +0.12 of 17.5. Head of `-wip`; the other rows are running on it.

# 22:02Z, final rule, all rows done but one check
buffer 17.2 to 4.3, 18.1 to 3.9 (cost -0.06, -0.16); floor 8.6 to 1.6, 9.3 to 3.4 (-0.09, +0.02); heavy 9.7 to 1.2, 10.0 to 1.8 (0, -0.45); radiators 8.9 to 3.3, 11.4 to 2.8 (-1.62, +0.08); starts 26 to 26 over these eight.
Tenths, light, two zones, shoulder season: equal. Radiators with hot water +2.22 of 33 over one day: the run ends at 06:00 with the night's heat still in the slab, valued at the night price. Repeated to midnight (`m-` rows, running), with the valve house.

# 22:40Z
Done: the note is published, see RESULT.md. Nothing is running.
