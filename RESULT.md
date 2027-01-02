INCOMPLETE
Second reader from the home's side, group R13-SEAM-LIFECYCLE. Read at 02794f2b06 (base 84e9033049), and the production changes from there to
fc872feaf2, which repair none of the findings. Two probes ran at 02794f2b06 on the finders' rig, without a solve: p_fuse.py and p_slow.py, beside
this file (they need rig.py and house.py of handoff/audit-r13-find-B4 and the first reviewer's lv.py).
In both the cause is set by hand: the advice is written into the store, the replay is made to sleep. All else is by reading. No suite, no gate.

## Findings by weight (none blocking: none of them changes what the pump is told)
1. Carry R13-INTAKE-R12-RESIDUE#84 is half built. By path. Who: anyone who changes a set point. The entry reloads and the old plan is
   published again until the first solve lands, minutes on a small computer. The new mark (first_solve_pending_since, _bound_s) goes into that
   payload (_republish_handover_ages), but sensor.py:1622 gives the two keys only on the path without a plan, and the card's startupPhase() asks
   for the state "no plan". So the old plan stands on the card with nothing to say it is old. The carry asks to bound the window and to show it
   on the card: the bound is there, the showing is not. origin/main has no mark. Repair: give the keys beside a plan too, and let the card say it.
2. The fuse advice outlives the fuse it is about. By probe. Case (a) is new with this change, from the repair of D15-s1-04.
   Who: a home with a capacity tariff, a main fuse set and the monthly peak sensor enabled (off by default), where the fuse option is changed,
   for example because the advice said so. FuseWatch.restore (coordinator.py:5777) takes the stored verdict back with the ledger, and nothing
   compares its current_fuse_a with the configured fuse.
   (a) 20 A to 16 A (the smallest on FUSE_LADDER_A), or the option emptied: _maybe_run_fuse_advisor (coordinator.py:6326) returns before the
   review, so the advice "16 A instead of 20 A" is there after the reload and still there 40 days later. Base: none in either case.
   (b) 20 A to 25 A: the old advice stands until its due date, up to 7 days. Base: the same.
   Should: restore() drops a verdict whose current_fuse_a is not the configured fuse. The new check's advice (_sl_kept) has no current_fuse_a.
3. A home with a priced second source can lose the last save at a reload. By probe for the bound, by path for the cause.
   _close_books waits for an off-loop replay before it saves totals, heartbeat and ledger; EntryTasks.end() cancels it after 5 s. Measured, an
   interval cut after 12 min: replay at once, 0.3 kWh booked and the heartbeat fresh; replay of 7 s, unload 5.0 s, 0.0 kWh, heartbeat 12 min old.
   The replay uses the one shared worker (_run_in_process, _PROCESS_LOCK). A cut solve kills that worker, so a new one must start first, and another
   entry's solve holds it for its whole run. Not measured: how long a start takes on a small computer. The base saved neither at an unload, so it is
   a promise that does not hold, no loss against the base. Repair: bound the replay well under 5 s and leave the interval unbooked past it.

## Suspicions
4. Low. fault_log.py:330: async_close(entry) pops the record by entry, not that of its own run. The order holds after a failed set-up (the close
   starts within 5 s, the next set-up waits 5 s), unless an armed write is still in flight then, which end() awaits without a bound.
5. Low. At an unload cycle_draw is detached before the last close: a meter that changes in between books the cut interval at the instant reading.
6. _sl_throttled finds throttled saves by the names SAVE_* and *_SAVED_AT only, so not duty_switch's rec.dirty, the accuracy store (a refresh
   cancelled between _record_accuracy and its save loses that sample) or legionella.async_track, which saves only when a hold is complete: a
   restart inside a hold may start its minutes again. Not read: whether the saved form has them. Not compared with the base.
7. Background tasks outside EntryTasks, which an unload cancels, not traced for saves: away.py:256, coordinator.py:2839 and :3915,
   debugger.py:1139, entity.py:486, __init__.py:366, notifier.py:334, setup_history.py:368.

## Carries
Built: prework-stale-and-restore.md:7 and :11; R13-INTAKE-R12-RESIDUE#55, #60, #75, #134; #84 by half (finding 1).
No build seen: prework-learner-and-scope.md:4 and :5; prework-stale-and-restore.md:3; R13-INTAKE-R12-RESIDUE#51 and #69;
R12-CLASS-CLOSE-PRODUCT#15, #17, #18, #20, #21, #22 (the builder's note says these stand in the plan's entry, not the roster's).
Not checked: R13-INTAKE-R12-RESIDUE#178-180 (harness r13_outdoor_replan.py, unread); issues 3744, 3784, 4767.

## Followed and found right, by reading
D1-s1-01 and -73 (_still covers prepare, solver, experiment, tail); D1-s1-02 (refresh requests dropped during set-up); D1-s1-72 (the room report
works on a copy); D1-s1-75 (EntryTasks, whole); D1-s2-72 (overlapping reads counted); D1-s3-80 (worker reap bounded); D14-s2-71 (the gate goes at
release); D7-s2-77 (publishing through the live context); D15-s1-04 (advice back with the ledger document, but finding 2); D15-s3-75 (the cut
interval settled before the energy save, booked once, also with a cycle in flight). The peak tracker takes one instant sample a cycle, so an end
cuts nothing there. The four D15 findings have no text on origin: their subject is taken from the code. Not settled: D1-s1-78, D15-s1-72, D15-s3-09.

Left: the eight homes hour by hour; the open points of 3 to 7; whether each check fails without its fix (bodies read in part); notifier and dhw_learning saves; every head after fc872feaf2.
