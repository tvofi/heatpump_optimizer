INCOMPLETE
Second reader from the home's side, group R13-SEAM-LIFECYCLE. Read at 02794f2b06 (base 84e9033049); no later head was read.
Everything here is by reading. No probe, test or gate was run.

## Findings by weight (none blocking)
1. Carry R13-INTAKE-R12-RESIDUE#84 is half built. By path.
   Who: anyone who changes a set point. The entry reloads and the old plan is published again until the first solve lands, which
   takes minutes on a small computer. The new mark (first_solve_pending_since, first_solve_pending_bound_s) is put into that payload
   (coordinator.py, about 3970-3980). But sensor.py:1622 gives the two keys only on the path without a plan, and the card's
   startupPhase() asks for the state "no plan". So the old plan stands on the card with nothing to say it is old.
   Should: the carry asks to bound the window and to show it on the card. The bound is there, the showing is not.
   origin/main has no mark at all. Smallest repair: give the keys beside a plan too, and let the card say it.
2. The fuse advice outlives the fuse it is about. By path at this head, with three points open.
   Who: a home with a capacity tariff, a main fuse set and the monthly peak sensor enabled (off by default), where the fuse option is
   changed, for example because the advice said so. The option reloads the entry, FuseWatch.restore (called at coordinator.py:5777)
   takes the stored verdict back, and advice_stands() looks at the month and the due instant, never at current_fuse_a. The old
   fuse's advice is shown for up to 7 days. With the fuse option emptied, or no smaller size on the ladder,
   _maybe_run_fuse_advisor (coordinator.py:6326) returns before the review, so nothing ever replaces it.
   Should: a verdict on another fuse than the configured one is dropped at the restore.
   Open: whether the base does the same; whether the store's admission rule (_ADVICE) has an age limit; whether the payload
   block at coordinator.py:5561 is left out for a home without a fuse.

## Suspicions, not settled
3. fault_log.py:330: async_close(entry) pops the record by entry, not the record of its own run. If a failed set-up's end outlasts
   the 5 s the next set-up waits, it would close the new run's record: no fault history until the next reload. The base
   released its own record at once. It is not shown that this order of events can happen.
4. A home with a priced second source: _close_books waits for an off-loop replay before it saves totals, heartbeat and ledger. A
   replay slower than the 5 s bound would be cancelled, and none of the three saved at that end. The checks read so far have a
   replay that answers and one that fails at once, none that is slow.
5. Low: at an unload cycle_draw is detached before the last close. If the meter changes in between (about 5 s at most), the cut
   interval is booked at the instant reading, not at the mean.
6. _sl_throttled finds throttled saves by the names SAVE_* and *_SAVED_AT only. It does not see duty_switch's rec.dirty,
   legionella's _unsaved, or the accuracy store, where a refresh cancelled between _record_accuracy and its save loses that
   sample. Whether a person loses anything by these is not settled.
7. Background tasks outside EntryTasks, which an unload cancels: away.py:256, coordinator.py:2839 and :3915, debugger.py:1139,
   entity.py:486, __init__.py:366, notifier.py:334, setup_history.py:368. Not traced whether one of them carries a save.

## Carries at this head
Built: prework-stale-and-restore.md:7 and :11; R13-INTAKE-R12-RESIDUE#55, #60, #75, #134; #84 by half (finding 1).
No build seen: prework-learner-and-scope.md:4 and :5; prework-stale-and-restore.md:3; R13-INTAKE-R12-RESIDUE#51 and #69;
R12-CLASS-CLOSE-PRODUCT#15, #17, #18, #20, #21, #22 (the builder's note says these stand in the plan's entry, not the roster's).
Not checked: R13-INTAKE-R12-RESIDUE#178-180 (harness r13_outdoor_replan.py, unread); issues 3744, 3784, 4767.

## Followed and found right, by reading
D1-s1-01, D1-s1-73: SolvePipeline._still covers prepare, solver, experiment and tail.
D1-s1-02: the gate drops refresh requests during set-up; loads start after construction.
D1-s1-72: the room report works on a copy and checks its keys. D1-s1-75: EntryTasks, read whole.
D1-s2-72: overlapping store reads are counted. D1-s3-80: the worker reap is guarded and bounded.
D14-s2-71: the gate lets its coordinator go at release. D7-s2-77: publishing goes through the live context.
D15-s1-04: the fuse advice comes back with the ledger document (see finding 2 for what it can bring back).
D15-s3-75: the cut interval is settled before the energy save and booked once, also with a cycle in flight; the next set-up does not repeat it.
Capacity tariff: the peak tracker takes one instant sample a cycle, so an entry's end cuts no interval there.
The four D15 findings have no text on origin: their subject is taken from the code and the names of the checks.
Not settled: D1-s1-78, D15-s1-72, D15-s3-09.

Left: the eight homes hour by hour; the open points of 2 to 7; whether each check fails without its fix (bodies read in part); legionella.async_track, notifier and dhw_learning saves; every head after 02794f2b06.
