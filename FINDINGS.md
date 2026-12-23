# Finding texts for R12-SEAM-cycle-lifecycle

## D1-s1-03

**Claim:** Unload waits five seconds for start-up loads and then forgets those still running without cancelling them. A slow ledger load finishes later and starts a backfill, with the old ledger, on the new coordinator.

**Seam:** W/coordinator.py: async_shutdown, _async_load_ledger; W/scenario_offer.py: on_ledger_loaded

**Metric:** Backfills the old coordinator starts against its replacement.

- Reading: 1
- With the perturbation: 0

**Perturbation:** Cancel what is still pending, and return early from a load whose entry is released.

**Issue:** none

## D1-s1-04

**Claim:** When a backfill finishes at once, its cleanup runs before the task is stored. The finished task then stays in the module's table.

**Seam:** W/scenario_offer.py: schedule_backfill

**Metric:** Finished tasks left in the table right after scheduling.

- Reading: 1
- With the perturbation: 0

**Perturbation:** Do not store a task that is already done.

**Issue:** none

## D1-s1-05

**Claim:** Both ways of scheduling the offer search start a task that nothing cancels at unload. The tasks go on and raise a notice for an entry that is gone.

**Seam:** W/scenario_offer.py: schedule_offer_discovery

**Metric:** Offer-search tasks still alive after unload.

- Reading: 2
- With the perturbation: 0

**Perturbation:** Register their cancellation with the entry.

**Issue:** none

## D1-s1-06

**Claim:** Unload flushes several stores before the coordinator is shut down, so a running cycle can still write to them. Shutdown then cancels the refresh without waiting for it to end.

**Seam:** W/__init__.py: async_unload_entry; W/coordinator.py: async_shutdown

**Metric:** Refresh tasks still active when shutdown returns.

- Reading: 1
- With the perturbation: 0

**Perturbation:** Shut down first, and wait for the cancelled refresh.

**Issue:** none

## D1-s1-71

**Claim:** Work that belongs to one config entry is started as free-standing tasks in four modules and outlives unload. It can leave the heat pump switched off with nothing recorded to restore it, bring a cancelled boost back from disk, save the fault log twice at once, and apply the pump arbiter after unload.

**Seam:** W/early_cutoff.py: on_room_event; W/boost.py: _schedule_persist; W/fault_log.py: _save; W/pump_arbiter.py: apply

**Metric:** Of the four seams, those that act after unload or race the restore.

- Reading: 4
- With the perturbation: 0

**Perturbation:** Start them through the entry with a released check, and cancel them at shutdown.

**Issue:** none

## D1-s1-73

**Claim:** Unloading one entry clears the log latches of the whole Home Assistant instance. Another entry's continuing problem is then logged as new.

**Seam:** W/coordinator.py: async_shutdown; W/log_latch.py: forget_held

**Metric:** Repeated warnings from the second entry right after the first unloads.

- Reading: 1
- With the perturbation: 0

**Perturbation:** Keep the latches while another entry is loaded.

**Issue:** none

## D1-s1-74

**Claim:** Unloading in the middle of a solve cancels the refresh without waiting for it. The solve's cleanup then notifies listeners of an entry already released.

**Seam:** W/coordinator.py: async_run_optimization, async_shutdown

**Metric:** Listener calls made while the entry is released.

- Reading: 1
- With the perturbation: 0

**Perturbation:** Notify only while the entry is not released.

**Issue:** none

## D1-s3-04

**Claim:** When Home Assistant is stopping, the solver process is ended on purpose. The coordinator treats that as a failure and runs the job again on a thread.

**Seam:** W/coordinator.py: _await_off_loop; W/solve_gate.py: worker_stopping

**Metric:** Jobs re-run on a thread while stopping.

- Reading: 1
- With the perturbation: 0

**Perturbation:** Raise when the worker is stopping.

**Issue:** none

## D1-s3-71

**Claim:** Sending a large job to the solver process has no time limit. If the process is alive but not reading, the write blocks for ever while holding the lock.

**Seam:** W/coordinator.py: _run_in_process

**Metric:** Whether a 2 MiB send to a stopped worker fails to return within 2.5 s.

- Reading: 1
- With the perturbation: 0

**Perturbation:** Write with a deadline.

**Issue:** none

## D1-s3-76

**Claim:** The steady what-if computes its reference days outside the error handling of the rest of the call. A timeout or failure there escapes instead of returning an error.

**Seam:** W/coordinator.py: HeatPumpOptimizerCoordinator.async_simulate

**Metric:** Of 2 exception kinds raised there, those that escape.

- Reading: 2
- With the perturbation: 0

**Perturbation:** Move the call inside the same handling.

**Issue:** none

## D9-s2-02

**Claim:** Each different error text from a best-effort step is kept for the life of the process. Texts that vary make the set grow without limit.

**Seam:** W/coordinator.py: _best_effort_cycle_step, _FENCED_CAUSES

**Metric:** Entries kept after 1000 calls with different texts.

- Reading: 1000 (about 275 bytes each)
- With the perturbation: 200

**Perturbation:** Make 200 calls.

**Issue:** none

## D9-s2-03

**Claim:** The log latch for a solver timeout stays in memory after its entry is unloaded.

**Seam:** W/coordinator.py: HeatPumpOptimizerCoordinator._release_registrations; W/log_latch.py

**Metric:** Latches left after unloading 200 entries that timed out.

- Reading: 200
- With the perturbation: 50

**Perturbation:** Unload 50.

**Issue:** none
