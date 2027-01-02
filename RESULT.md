INCOMPLETE

Second reader of R13-SEAM-SPEED, from the home's side. Read at 5622f51bc1 of handoff-wip/r13-seam-speed-wip against 696222f63b (the step kernel) and v12.0.0. Stopped by a restart before the walk through eight homes. Nothing below was sent to the builder.
Newest head when written: 1660b4bd65. Of the files the findings rest on, changed since 5622f51bc1: cop_law.py, valve_store.py, zone_physics.py, r13_slow_houses.py, features_surface.py, work_budgets.json; those changes are unread.

## Findings, by weight

1. **#5508 (D9-s3-04) is still open at 1660b4bd65.** At 5622f51bc1 `tests/stress_budgets.json` holds `summer/1z/space/valve` at ratio 1.54; the builder's STATE.md says it takes 4.2 now and took 4.4 before this work. d74d1ed585 raises `traced_peak_mb` alone and no ratio changed since 696222f63b. The ruling in the builder's inbox (record it at what it measures, say what was wrong with the old record) is acked and not carried out. The new `drifted_rows` prints such a row and is never red. No home meets it: the check cannot see that house cost 2.7 times its record. Proven by reading the file and the diff.
2. **The list of slow houses lacks the house the roster's second carry names, at 1660b4bd65 too.** That carry: two zone groups with a 35 l tank take 286 s for a full day and stand in no row. At 5622f51bc1 the list has 50 kinds, 29 over 60 s: three zone groups (35 l, and 100 l with two tanks), none with two groups, none with more than three, none without a valve. The harness says it has every kind behind a valve that the setup can describe, and the goal is 60 s in all houses. Proven by reading `_KINDS` and `tests/work_budgets.json`. Added since: bent emitters, 10 l, bent emitters, two tanks, 35 l.
   The carry's control, one house with 6 and with 24 hours printed side by side, is in none of the files I read.
   Measured with the branch's own harness at 5622f51bc1, whole days, on a busy machine: **two zone groups and two tanks, 35 l: 362 s**; eight zone groups, 35 l: 117 s; two zone groups, 35 l: 61 s. The control, one tank 35 l, read 42 s where the list says 52 s, so these read about a fifth too low. Without a valve, 35 l: two floors with hot water 6 s, eight zone groups 29 s.
3. **The first day after the update from v12.0.0, on a computer that was too slow for full plans.** `work.stored_pace` takes over `kills` and `waited`, and with `need` 0 `_fits` says no, so `budget` tries a full solve only after 24 h of shortened plans, although this change is what makes it finish in time. Played with v12.0.0's and the branch's own pace functions, 24 cases: in the 16 where the full solve now fits (595 to 1,429 s of the 1,800 allowed) the first full plan comes 2.2 to 21.6 h after the update. Assumed: 600,000 units, 2,500 to 6,000 s on v12.0.0, 1.8 or 4.2 times faster now, a cycle every 15 minutes, a unit costing a shortened solve 1.6 times as much. Not worse than v12.0.0, which waits as long. Cure, not tried: a stored record without `short_speed` counts as at most one kill, so the wait is 2 h.
4. **Nothing I read measures the limit in seconds.** `tests/features_surface.py` holds the sub-steps, schedules and calls of one gradient. `pi4_s` is only kept from being edited upwards, and `gradients` is FREE in `budget_raise_gate.py`. A later change that doubles the descents doubles a house's time and leaves this check green. By reading; no mutant tried, the workflows not searched.
5. **Low, a trade.** After two kills a computer that has recovered waits 4 h or more for its full plan, where v12.0.0 tried it at the next cycle, if the full solve's time multiplied by what its starts gain side by side is over 1,800 s (`_fits`, gain 1.0 from the second kill). By reading and arithmetic.

## Open, and named here for the next group

- The quick solve under 9 s has no figure and no row per kind. The design estimates 8 s with one zone and a tank, 28 s with two, 23 to 31 s with a wood tank, and says it did not measure them; with one start its table shows 1.03 to 1.75 times faster, where the roster's note asks for about five times. R13-QUICK-SOLVE must know.

## Followed and found right (by reading, unless said)

- v12.0.0's pace record: `short_speed` starts as its `speed`, which was measured with the starts in turn. Back on v12.0.0 the new field is ignored by its `stored_pace`; its store loader is unread.
- The starts in lanes: one runs at a time in a fixed order, all charge one meter, the widened corners stand until every lane has ended, the first error raises as before. Under a budget they run in turn, on short horizons too.
- The free walk: a bound met in the first step makes the next walk ask at once, so it cannot stand still; only whole steps before the bound are kept; the heat of a hot-water charge is written again by the second walk.
- `wood_share`'s three short cuts give the old law's values for readings that are numbers.
- Each kind over 60 s in the list says what takes the time and what is next, as the first carry asks.
- No other branch in flight adds a use of a name removed here (`carnot_ratio`, `priced`, `run_sequentially`, `assign_dropping_stamp`): counted by grep in production code, not in tests.
- 229 walks from odd openings on both trees (tanks unread, cold or over their ceiling, rooms at 5 or 35 degrees, a missing outdoor or free-heat value, a second source, 1 to 100 steps): the same on both trees, every track to the bit (47 raised on both). In a first run 62 of the 183 with a missing value differed; run twice more on their own they are equal; the cause of that first difference is not found.

## Two suspicions, looked up

- The tank's track without a valve and the flows a plant has not are read-only views now: no production line writes into a run's track (by grep), and of 500 odd walks, with and without a valve, 97 raised, 97 of them in the same words on both trees and 0 over a read-only array; why the others of these set-ups raise was not looked into.
- `_prepared_plant` compares every compared field at each step; a field holding an array would raise. None of the 110 holds one, by type and by value in a house with a valve, a wood tank and two floors.

## Unread

- The changes in guard_pins, features_plan and features_model, the mutation rows, `house_tracks`, `solve_lead`, the store loader, and every commit after 5622f51bc1; the newest head changes `zone_physics.py`, `valve_store.py`, `cop_law.py`, the list and its budgets.

Left: send findings 1 and 2 to the builder (not sent); walk the eight homes hour by hour (only the slow computer and the update day were played); read the commits after 5622f51bc1; look for the same repeated work in the hot-water program and in houses without a valve.
