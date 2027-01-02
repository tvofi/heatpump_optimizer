INCOMPLETE

# Live review of R13-SEAM-LIFECYCLE, until 2027-01-02 01:48Z
The branch has no frozen head yet, so this is no verdict. Base 84e9033049; newest head seen 13d027b189.
Findings: two blocking, both sent early, both corrected, both closed by my own run. One note, not sent. Nothing blocking is open.
- L1 (sent at c0ea6fb6b4, closed at 03728ac8fa, run again at 13d027b189): a failed set-up no longer moves the outage heartbeat; 180 min old, recovery window open, hot water held back, as at the base.
- L2 (sent at c0ea6fb6b4, closed at 02794f2b06, run again at 13d027b189): a reload 12 min into an interval keeps the hybrid house's month; 29.7 h, fuel 178.2 kWh, saving stated.
- L3, note (13d027b189, coordinator.py _close_books): the cut interval's replay stands before both saves. With a model worker made to take 6 s, a hybrid house's unload takes 5.0 s and its last energy save is not made (p7_slow_worker.py, p8_unsaved.py). The base makes no energy save at an unload, whatever the worker does, and unloads at once; the ledger and the slab record are written at both. An unload inside a solve kills the worker, so the replay then starts a new one; how long that takes on a small machine is not measured.

## The main questions
1. Nothing learned is lost.
   - Each of 11 stores made unreadable over two cycles and an unload: its document is unchanged (03728ac8fa and the base).
   - Each read made to hang 7 s over an unload (03728ac8fa only): 10 of 11 unchanged; the ledger differs, and I did not list its leaves.
   - Two reloads, and two stops, in a row (03728ac8fa and the base): only stamps move, plus six scenario back-fill leaves of the ledger that move at the base too.
   - A full disk: read, not run. Home Assistant's store logs a failed write and returns, so a save counts as landed; the base is the same.
   - A kill, and what the stores hold after an unload inside a real solve: not run.
2. The mode. Off, comfort and boost pressed at each of the four writes of a cycle: 12 cells end as a press after the cycle does (03728ac8fa, 13d027b189; not run at the base).
3. Energy before the last save: booked once, 29.5 to 29.7 h; L3 is the exception.
4. No task left. Unload-race harness at 02794f2b06: 76 of 76 cells, 0 leaked registrations, 0 late writes, 0 coordinators alive, 0 escaped exceptions. At 13d027b189: 76 cells reached, 0 leaked, 0 late writes, 0 alive, 0 escaped. Nothing is kept at idle (03728ac8fa).
5. Against the hold ledger (359fca9573), by reading only: other store keys; at an unload the last saves end before the hand-back; at a stop the two run side by side.

## The finders' harnesses, base then head 03728ac8fa unless named
- h1 stale_step 2, 0. h2 refreshes in the constructor 1, 0, solves in set-up 1, 0.
- m4_post unguarded_seams 4, 0 (13d027b189: 0). m4_room race_failures 2, 0. m1_worker unreaped 1, 0.
- m5_pool gaps 3, 0. gate leak 5, 0 (13d027b189: 0). implied order, clobbered parameters 1, 0.
- h_m2 double_load_early_unblock 1, 0 at 02794f2b06, with the new argument of _new_record handed in. Its clobbered_savers reads 2 at both ends (room history, tank record); I did not settle why.
- m1_leaks m1_defects 4 at the base; no reading at a head, as two of its calls no longer fit the new signatures.

## Read
Every changed line of the package up to 13d027b189, with the callers and readers of the last saves, the solve's awaits, the store, the gate and the fault record.

## Not done
No gate, no mutation table, no closures, no mutant of mine. The surface suite at 02794f2b06 was stopped unfinished after ten minutes, so it says nothing.
Probes: the files beside this one, next to rig.py and house.py of the finder's D1/s1 folder, HPO_TREE=<tree> python3 <probe>.

Left: the frozen head's delta, scoped gate, mutation table and closures; the ledger under a hanging read; h_m2's two clobbered savers; m1_leaks at a head; a full disk, a kill and an unload inside a real solve, by run; a worker's start time on a small machine (L3); the carries one by one; test changes outside features_surface.py, seam_map.json and the mutation ledger rows.
