# R12-SEAM-cycle-lifecycle: one task registry per entry, and an unload that ends work before it restores

Read at main 6502411cdb45, `plan/r12` 07d450e763c2 and the finding texts at 8b5cf8ff2e7f, 29e929663ca2 and c7f13c7dc551. A prototype was built and measured on that main; it is not pushed.

**Owner.** The coordinator owns the entry's lifecycle (ADR-R12-038). A new leaf module holds the mechanism, a class EntryTasks; the other modules only call it. New names carry no code marks here, because the citation linter resolves marked names against the tree.

**The critical finding, end to end at main.** A cut-off is waiting for its restore record to be saved when `async_unload_entry` runs. The switch then receives on, then off, and nothing is armed: the pump stays off with no record to restore it. An off call already in flight ends the same way.

## Readings

| finding | metric | main | perturbed | prototype |
|---|---|---|---|---|
| D1-s1-71 | seams acting after unload, of 4 | 4 | 0 | 0 |
| D1-s1-03 | backfills started against the replacement | 1 | 0 | 0 |
| D1-s1-04 | finished tasks left in the table | 1 | 0 | 0, table removed |
| D1-s1-05 | offer searches alive after unload | 2 | 0 | 0 |
| D1-s1-06 | refreshes active when shutdown returns | 1 | 0 | 0 |
| D1-s1-74 | listener calls from the solve's cleanup while released | 1 | 0 | 0 |
| D1-s1-73 | second entry's repeated warnings | 1 | 0 | 0 |
| D1-s3-04 | jobs rerun on a thread while stopping | 1 | 0 | 0 |
| D1-s3-71 | 2 MiB send stuck after 2.5 s (prototype deadline cut to 1 s) | 1 | 0 | 0 |
| D1-s3-76 | exception kinds that escape, of 2 | 2 | 0 | 0 |
| D9-s2-02 | causes kept after 1000 texts (perturbed: 200) | 1000 | 200 | 64 |
| D9-s2-03 | entry latches left after 200 entries (perturbed: 50) | 200 | 50 | 0 |

D9-s2-03 reproduces only where the unload callbacks run without `async_shutdown`, as after a failed setup. A full unload reads 0 because it clears every latch, which is D1-s1-73. Fixing D1-s1-73 alone would bring D9-s2-03 to every unload, so they land together.

**The D14 ids: `decision: orchestrator`.** The register's classes for these four ids do not match the texts under the same ids on origin: there D14-s1-02 is about untranslated text, D14-s1-03 about quote marks and D14-s3-03 about wood heat. Those texts are not designed here. The sites below are inferred from the register's class, the group's files and the class enumerators. Each has its own reading, but the ids stay open carries until the match is confirmed.

| register id, class | site inferred | main | prototype |
|---|---|---|---|
| D14-s3-03, N-restore-race | `room_record.py`: a second overlapping read replaces the history | 1 | 0 |
| D14-s1-02, N-restore-race | `scenario_offer.py`: a read overwrites a newer decline | 1 | 0 |
| D14-s1-03, N-unbudgeted-background | `async_diagnose_interval`: worker jobs for 5 presses | 5 | 2 |
| D14-s1-01, N-registry-leak | `pump_arbiter.py`: the supply wiring pins the coordinator after a full unload, of 5 | 5 | 0 |

## 1. The registry

The coordinator's constructor makes it (public attribute tasks, replacing `_background_tasks`), and a weak table finds it by entry.

- **spawn(coro, save, background)** starts and tracks a task. After release it closes the coroutine unrun and returns None. background names a task start-up does not wait for.
- **run(coro)** awaits a coroutine in the task Home Assistant already started for a tick, tracked while it runs; after release it does nothing.
- **refuse()** takes no more work and cancels all but saves. A save is still taken until the wait below is over, so a failed setup's last one is not lost. It is synchronous and registered with `async_on_unload`, so a failed setup runs it too.
- **end(refresh)** refuses, then awaits everything for 5 s, today's figure, and answers whether all of it ended. Home Assistant starts the refresh, so it is handed in.
- **settled(entry)** is awaited by the next setup before it reads a store.

Listeners take the registry when wired, so an old one cannot reach the next coordinator's. The prototype still looks it up on each event in `early_cutoff.py`; the fixer moves that into `arm`.

**Users.** The cut-off's switch write, `_schedule_persist`, the fault log's three saves, the arbiter's change listener, both offer searches and the backfill. Every coordinator `_spawn` of a store write is marked as a save.

**Sibling sites.** A grep for spawns finds 8 on `hass` outside the coordinator; all move. A sweep for async functions handed to Home Assistant's trackers finds two more of the critical class, both named `_tick` in `pump_arbiter.py`; they await through run. Entry-level background spawns stay with Home Assistant, which cancels them only after `async_unload_entry` returns; until then the closing flag in section 2 keeps them from arming a new off.

**File list.** Add the new module, `boost.py`, `fault_log.py`, `pump_arbiter.py`, `off_restore.py`, `log_latch.py` and `docs/architecture.md`, whose module map is checked. Drop `solve_gate.py`: it is used unchanged.

## 2. The unload order

```mermaid
sequenceDiagram
  participant H as unload entry
  participant C as coordinator shutdown
  participant T as registry
  participant R as off-restore
  H->>C: platforms unloaded, plan handed over
  C->>C: set the latch, drop listeners and this entry's log latches
  C->>T: refuse, cancel, await 5 s
  C->>R: arm nothing more, restore once
  C->>C: release the disinfection switch and the arbiter, save its record
  H->>H: flush rooms, room source, slab, fault log
```

One restore replaces today's two. It still runs before the arbiter saves its record.

**A task past the bound** is cancelled again, logged by name, and awaited by the next setup. The restore runs now, but what was armed stays armed and deferred through the existing 300 s grace, so the timer, the next setup or a removal hands it back again. Measured with a switch call that ignores cancellation: on, off, and the switch still recorded.

**An off period cut in the middle.** `async_arm` saves the record before the off call, and the restore follows the awaited task, so on comes last. From the unload to the next setup a closing flag makes `async_arm` answer False, even when its save was already under way. A restore the switch refuses stays armed on disk, as today.

## 3. Loads, worker, bounds

- **Loads.** Start-up loads are cancelled and awaited, and `_async_load_ledger` returns early once released. `room_record.py` keeps the first read to land. `offer_store` becomes one store per `hass`, and a save waits for its read before filling the cache.
- **Stop.** `_await_off_loop` re-raises when `worker_stopping`, as `_await_optimize` does.
- **Send.** The job is written to a non-blocking pipe under `_REPLY_FRAME_TIMEOUT_S`. A timeout takes the existing arm that reaps the worker and frees the lock.
- **What-if.** `reference_days` moves inside `async_simulate`'s error handling. `steady_pair` already has its own. `async_diagnose_interval` takes `user_slot`, and an overtaken press answers None.
- **Per process.** `_FENCED_CAUSES` keeps the newest 64. A new cause still warns; a dropped one warns again if it returns.
- **Per entry.** `forget_held` moves to `_release_registrations`. It drops the keys that name this entry, or an entity no other loaded entry uses, and every key when no other entry is loaded.

## 4. Parts and merge order

| part | carries |
|---|---|
| 1, critical | D1-s1-71, D1-s1-03, D1-s1-04, D1-s1-05, D1-s1-06, D1-s1-74, the wiring leak |
| 2, after 1 | D1-s1-73, D9-s2-02, D9-s2-03, the two restore races |
| 3, after 1 | D1-s3-04, D1-s3-71, D1-s3-76, the diagnose budget |

Part 1 was built alone and breaches no structure budget; `module_excess_loc` falls by 21 lines (23 measured, less two added to the ticks since). Parts 2 and 3 use all of that, so part 3 first moves `_reply_ready`, `_frame_reader`, `_read_reply` (79 lines) and the new send into a pipe module. That move is not prototyped. `tools/audit/archscore/` reads IMPROVES for the whole prototype with nothing worse; nearly all of it is `shared_inplace_writes`, which the plan credits to R12-SEAM-cycle, so this group claims none.

**Merge after #4854 and #4872**, the only two of the eight read whose `coordinator.py` conflicts with the prototype but not with main.

| pull request | relied on |
|---|---|
| #4872 at 95b3f25cce2d | deletes the clear of `_background_tasks` that part 1 replaces; leaves `reference_days` outside the handling |
| #4854 at dd75ca236c95 | its hand-back in the refresh's cleanup is skipped once released; a restore to an unavailable switch stays armed |
| #4843 at 3a00e18d32d8 | adds a `_spawn` of `_async_save_accuracy`: mark it as a save, whichever merges second |
| #4845 at 424d527aeb4d | adds a line to `_release_registrations`: keep it |
| #4808 at 9e37c828db7d, #4809 at ffe2a716c791, #4855 at 38001a33485f, #4857 at 353959a2278f | none of these functions |

## 5. Setups and null control

| D12 setup | behaviour |
|---|---|
| power switch absent / present | no cut-off or supply restore / section 2 |
| duty off / observe / control | no arbiter listener / ticks through the registry / also hands its row back in the grace, as now |
| space set-point, heat curve | same restore, once, after the work has ended |
| hot water, mixing valve | the disinfection switch is released after the restore, as now; the valve's writes are not changed |
| room list, fault entity, scenario savings | absent: no record or task; present: tracked and flushed |
| buffer, second zone, extra heat, other sensors | not read by this change |
| two entries | only the leaving entry's tasks and latches go |

**Null control.** One entry, no work in flight, 12 setups (six golden coordinator scenarios, duty off and control): service calls, stored documents, deferrals and listener counts are identical on main and the prototype.

## 6. Evidence for the fixer

- **Failing tests first**, in `tests/features_surface.py`: hold the cut-off's record save, run the real `async_unload_entry`, and assert the last switch call is on; again with the off call held; again with a call that ignores cancellation, asserting the record. Then one test per table row. The shared fake `hass` closes coroutines unrun, so these need one that runs them.
- **Mutation targets**: the closed test in spawn, the save test in refuse, the closing test in `async_arm`, the rule that still takes a save, the branch for unfinished work in the restore, and the restore's place after the await.
- **Existing scripts on the prototype.** Green: actuation on its final form; golden, cycle, manual plan, worker deadlines, debug collection, edge, finite boundary and contract on the form before the tick and late-save changes. Not green, for the fixer in part 1:
  - `tests/features.py` was not run to its end. In 2468 checks one failed: a pending save must finish at shutdown. The test starts it through `_spawn` unmarked, and unmarked work is now cancelled, so the test must mark it. Its uses of `_background_tasks` and one double of `_spawn` also need the new form.
  - `tests/features_surface.py` stops in the scenario-offer checks: one on the listener after start-up fails, and an entry double cannot be weakly referenced. The rest of that script did not run.
  - `tests/guard_pins.py`: the pin on the wedged-task warning. `tests/entities.py`: the module map and importer list in `docs/architecture.md`.
- **Enumerators.** The 8 spawns, D1-s1-05's two among them, leave the R12-INSTR-UNTRACKED-TASK list in part 1. If that list cannot see the two ticks, report the gap. On the prototype `n_order_coupling.py` goes from 5 to 2, `n_unbudgeted_background.py` from 1 to 0 and `n_restore_race.py` from 17 to 15; it still lists six coordinator loads that the cancel covers.
- No golden moved on the prototype and nothing is claimed.

## Alternatives that lost

- **Home Assistant's entry tasks everywhere**: cancelled after `async_unload_entry` returns, so after the restore and the flushes.
- **A released check at each site**: the check passes, the unload runs, and the write lands after it. That is this finding.
- **Cancelling saves too**: the save that records a cancelled boost could be lost.
