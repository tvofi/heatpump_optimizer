STATE: not for v12.0.1. #5209 moves to v12.1, because its code still changes.

The runner of the whole suites was stopped at 01:57:02Z; nothing starts by itself any more. 22 of its 51 jobs had passed on 6b117bc4d6. `card_drift` was red once,
because my list started it before `plan_view.py` had written its input; the list is corrected, it has not run again. None of this counts for a later head.
One whole run of `tests/features_actuation.py` on 6b117bc4d6, started by hand earlier, goes on at low priority; its last line goes to `out/join/actuation.txt`. The ledger commit was not made.

## The third blocker: the mode the pump SHOWS must count too

Found by the reviewer. `pump_arbiter.barred` asks which mode the arbiter would write, never which mode the slot shows. A pump that refuses the mode,
takes it late, or has a read-only mode sensor therefore gets the frequency of a duty it is not in. v12.0.0 wrote nothing there, except in the cells named.

The reviewer's figures (stuck_mode.py, sensor_mode.py), 90 minutes, writes for the other duty / minutes they stand, v12.0.0, 6b117bc4d6, with the repair:

- the mode call fails or is ignored for good, pump in hot water: 0/0, 3/40, 0/0; pump in heating: 0/0, 2/45, 0/0;
- refused from minute 20 to 50: 0/15, 1/15, 0/0;
- pump and select 1, 3 and 6 minutes late: 0/1, 0/4, 0/7, then 4/4, 4/16, 4/28, then 0/0;
- a read-only sensor that lists its options: 1/10, 3/40, 0/0.

The repair, by the reviewer, uncommitted on 6b117bc4d6 in the tree `dr-freq/frepb` beside this job's folder `dr-freq-duty`, its probes in `dr-freq/p`:

    -    other = {pump_mode.MODE_DHW: (True, False), pump_mode.MODE_HEAT: (False, True)}.get(_mode_for(inp, served) or "")
    +    shown = _slot_state(inp, "mode")
    +    live = pump_mode.resolve(getattr(shown, "state", None), strict=not pump_mode.declares_current_option(shown)) if shown else None
    +    other = {pump_mode.MODE_DHW: (True, False), pump_mode.MODE_HEAT: (False, True)}
    -    return books == other
    +    return books in (other.get(_mode_for(inp, served) or ""), other.get(live or ""))

**As it stands this patch is not ready.** I ran the three kept-duty checks of `tests/features_actuation.py` on it, 2 of 3 fail, the null control among them: where
the pump takes its mode at once, the frequency goes out one minute later at every change of duty (minute 15 to 16; at the end of a kept leg 18 to 19, 29 to 30,
10 to 11, 20 to 21). The step tick runs ahead of the arbiter's pass, so the select still shows the old mode when the tick asks. The reviewer's own probe shows no
difference there. Output: `out/cut-frepb.txt`.

## What a fresh seat does next

1. Keep that null control green while a shown mode counts: every minute outside a kept leg writes as at 6b117bc4d6 where the pump takes its mode at once. Two ways to
   look at: count the shown mode only once the arbiter has written the step's mode and the pump still shows another, or let the owed write go out after the pass of the
   same minute. Neither is tried.
2. Failing check first, in `tests/features_actuation.py`: a select that ignores the mode write for some minutes and then takes it. No frequency for the
   step's duty before, the write in the minute it takes it. Red on 6b117bc4d6.
3. The repair in `barred` on top of 38e8ece3d6 (handoff-wip/r13-freq-split-ready). Its lines are to be paid for, `tests/structure.py` has no room: the
   reviewer names one sentence each in the docstrings of `own`, `_mode_for` and `_served_split_kw` that the module text already holds.
4. Again: the finder's harness at both ends, the reviewer's kept_leg.py, stuck_mode.py and sensor_mode.py, the hand mutants, the seeded houses
   (`bin/mix.py`, `bin/mixcmp.py`).
5. Join on the main that holds v12.0.1. Measure `tests/closures.json` and `tests/structure_budgets.json` again, do not merge them by hand.
6. BODY.md: a mode the pump shows for the other duty holds the frequency back; then "a mode it did not write still blocks as before" is true in effect.
7. Suites and pins: move the trees `join`, `pins` and `red`, the sha in `out/join/JOINED` and `C=` in `bin/pins.sh` to the new head, delete `out/DONE.txt` and
   `out/PINS_HEAD`, then the start line in RESULT.md. It starts everything at once now.
