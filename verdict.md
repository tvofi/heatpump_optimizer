Design review: approve a2e3bc40d3fdf25633b3fb9ed169538b6800c7af


The fixer may start. The shape holds on the three points, both rulings and the predecessor's new head. Notes 1 to 3 would reach a home if built as the note or prototype stands; each is a line or a sentence, so by the brief they are notes. Runs: `runs/` (my scripts, `rows.txt`).

## Held
- Blocked channels, mode read by a full cycle: where the pump's mode counts as blocking, a cold tank lifts nothing for the rooms, nor cold rooms for a tank; no tank, one tank, buffer and tank, combi; 0 kW at 17:00. Designer's 18 rows repeated, also on the new head. A climate entity, or a plain sensor saying "Heating", counts as full capability, as today.
- Source, 60 s solves, on/off: one drop to 0 is answered at once, 1 min over; a source that dies low is replanned at once without a limit; a restart inside the interval holds the limit, 2 min over where the source returns late. Designer's `often`, modulating, full and 0 in turn, repeated: 120, 120 and 13 solves, 2 min over; the other pairs were not rerun.
- Figures 18.1 and 20.9 °C are the floor's own.
- Fields unset: the designer's 94 houses equal. My 19 (setpoints, switch, fuse, boosts, blocks, windows, valve, MQTT curve, guard), four cycles: calls, plans and actions equal, on 1b13ad5447 and on my port to d5d752131f. The control, a shower under the guard, moves the plan, as intended.
- Power loop (828b056ad5): one owner each. `run_level` decides whether a solve takes the held level, this group what a limit does. Read, not run together.

## Notes for the fixer
1. **Refreshes without end.** `landed()` runs after every cycle and judges the old plan. One write of 0 kW in Off, Comfort or Boost, or when solves fail: 40 of 40 cycles each asked for the next (count stopped). Judge only in Auto and Economy, and after a solve that succeeded: with that one condition 0, and 1 after a failure (`loop.py`). Test both.
   Carry: R13-CAPS-AND-FLOORS (item limit-refresh-loop)
2. **Three boost sites are not all.** `pump_arbiter.step_supply` answers on for any live channel boost. With the three sites repaired and the fuse full, an on/off pump is still switched on, for rooms and for tank (`fuse.py`). A waiting boost must be off there; check `supply_hold._passes` and `early_cutoff` too. Assert the switch call, not the action.
   Carry: R13-CAPS-AND-FLOORS (item boost-waits-supply)
3. **Two more paths pass the fuse today:** Comfort (2.1 kW planned, switch on) and a measuring experiment (3 kW). See the decisions. Read, not run: a disinfection cycle under way also keeps the supply on. The frost hold does too, and stays.
   Carry: R13-CAPS-AND-FLOORS (item fuse-other-paths)
4. **The user's own hot-water block is not in `dhw_blocked`.** 16:00, rooms 21, tank 30, limit 0, block switch on: ceiling 3 kW, 2.2 kWh planned for the rooms. Inside the window the block gives way by itself. Ask `block_in_force` too, for both channels.
   Carry: R13-CAPS-AND-FLOORS (item user-block)
5. **A fourth change on d5d752131f:** `SolveReadings.passing()` must name `outside_kw`. With `lasting()` alone repaired it says False under 1.5 kW though the costs differ (23.94 and 23.50), so the month's cost keeps the limit (`passing.py`). With the three changes the patch ports and runs.
   Carry: R13-CAPS-AND-FLOORS (item passing)
6. Slow computer, 20 min solves every 15: a limit set during a solve is answered by the next one, 27 min over. No extra solves. Say it under Weak points.
   Carry: R13-CAPS-AND-FLOORS (item slow-solve)
7. Interval 120 min: a second one-minute dip holds the pump about two hours after it is lifted (121 min). Remember for 30 min at most, or say it.
   Carry: R13-CAPS-AND-FLOORS (item long-memory)
8. Help text: the floor is never above the comfort target (at 20 °C, factor 0.65 gives 20, not 20.9), and there is none without the guard and a live humidity. `points.py text` reads English only; check all six languages.
   Carry: R13-CAPS-AND-FLOORS (item frsi-text)

## Decided in the owner's place
- The fuse ruling covers Comfort and experiments: Comfort's row is held as the boost's in `_fixed_mode_action`; an experiment stands down where the fuse leaves less than its level. Comfort does not follow the other automation's limit, and the help text says so.

## Not run
Messages, notice, options page, slow hardware, the suite; `source.py` stands in for the refresh scheduler.
