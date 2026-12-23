# R12-SEAM-cycle-lifecycle, revision 3: every write in flight lands, then the unload ends the rest and restores

Read at main 6502411cdb45, `plan/r12` 07d450e763c2, the verdicts 437c2d0b8ea8 (round 1) and 353195359aba (round 2) and the finding texts at 8b5cf8ff2e7f, 29e929663c and c7f13c7dc5. The prototype is on `handoff-wip/r12-design-cycle-lifecycle-r2-proto` at 3c8c20786cf5, with its probes in `proto/`. Round 1's prototype was never pushed; the prototype is rebuilt, and revision 2 took every reading again.

**Owner.** The coordinator owns the entry's lifecycle (ADR-R12-038). `off_restore.py` owns which writes are in flight (ADR-R12-008). A new leaf module, entry_tasks, holds the registry. New names carry no code marks until they exist in the tree.

**Ownership between groups** (orchestrator, decision A). This group takes #4478 and #4462 from R12-SEAM-actuation-lifecycle, which keeps #4464 and #4485 and merges after this one. Part 1 starts from `prework/r12/4478` (ee6ccc8fb83a) and `prework/r12/4462` (59b679393cc0). Both were merged onto main 6502411cdb45 and checked again: `tests/features_actuation.py` passes all 213 checks, and the finder's `realloop.py` reads as in the table. The merge conflicts in `circulation.py` only because main now arms the restore for on and off alike; keep main's rule inside the branch's block.

Revision 3 answers round 2's one point: the disinfection switch's turn-on was outside every in-flight block. It adds "Every actuator write" below, changes "Refusing writes" and "No gap" in section 2 and follows them in sections 4 to 6. Nothing else moves; round 1's answers stand as the round 2 verdict records them. The change is a patch over the prototype, `proto/revision3.patch` on this ref (45 lines added, 10 removed).

## Every actuator write, and what the unload does with it

`python3 proto/actuator_writes.py <root> 2` on this ref lists every use of Home Assistant's service call in the package, handed-on senders included, and climbs each to the block that holds it. It reads 12 senders. Three are no actuator write: the AI task, the weather forecast, and the place that hands the call to the disinfection switch. `handle_assign_entity` in its list is a local variable of the same name.

| write | revision 2 | now |
|---|---|---|
| supply off, row, night registers, space set-point, valve, frequency, heat curve (both kinds), circulation | block, and its arm is asked inside | unchanged |
| **disinfection switch, on and off** (`_drive_switch`) | no block | block, asked inside |
| **pump mode back to heating** (`return_heating`) | no block | block, asked inside. It writes the row's own mode slot, which the unload hands back; round 2 took it for harmless |
| **a restore begun by the cycle or a mode change** | no block of its own | block; once the unload has begun, only the unload restores |
| supply on; MQTT displace | block, but nothing asked | asked inside |
| the unload's own restore, and the disinfection release | awaited by the unload | unchanged: they are its last writes |
| the set-point a user confirms in `repairs.py` | outside | outside: the user's command, sent by a dialog that holds no entry |

## 1. The two rules round 1 got wrong

**A write has landed only when its call has returned.** Main's `_send` in `circulation.py` is the one actuator write of the package that does not wait for its service call, so the branch's in-flight block ends before the pump has moved. Measured: the circulation pump is left off after an unload. The send becomes blocking, as every other write is.

**A load is never cancelled while a save may wait for it.** A save waits for its store's read. If the unload cancels that read, the save goes on and writes fresh defaults over the record. Round 1 cancelled start-up loads. Built that way, an unload during the ledger's read lost the stored ledger, which main keeps. Loads are therefore awaited like saves.

## 2. The shape

**The registry**, made first in the coordinator's constructor, public as tasks:

- **spawn(coro, stop, background)**. Store work, a load or a save, is the default: awaited at the end, and still taken until that wait is over. Work marked stop is cancelled at the end, and refused from the moment the unload begins. `_spawn` keeps its name and its meaning, so existing callers and test doubles stand.
- **run(coro)** awaits a tick's work inside the task Home Assistant started for it, so the unload can end it.
- **end(landed, refresh)** is the unload's one wait. A second call returns at once: Home Assistant runs the coordinator's shutdown again as an unload callback.
- **settled(entry)** is awaited by the next setup before it reads a store.

Marked stop: the cut-off's switch write, the arbiter's change listener, both offer searches, the backfill and its refresh, the peak-guard transition, the MQTT subscription. The two `_tick` functions in `pump_arbiter.py` go through run. Store work: every coordinator load and save, `_schedule_persist` and the three fault-log saves. Listeners get spawn when they are wired.

```mermaid
sequenceDiagram
  participant H as unload entry
  participant C as coordinator shutdown
  participant R as off-restore
  participant T as registry
  H->>C: platforms gone, plan handed over
  C->>C: released latch, own listeners and log latches dropped
  C->>T: refuse new stop work
  T->>R: arm nothing more
  R-->>T: every write in flight has ended (no bound)
  T->>T: cancel stop work and the refresh, await all, 5 s
  T->>T: cancel what is left in one sweep, 1 s, warn by name
  C->>R: restore, once
  C->>C: release the disinfection switch and the arbiter, drop its wiring
  H->>H: flush rooms, room source, slab, fault log
```

**Refusing writes.** Waiting alone is not enough. A service handler, such as a duty toggle, runs in a task no registry holds, so it can reach its write after the restore. So one rule holds for every write in the table: it opens a block, and the first thing inside the block asks whether it may write. A write that arms a restore asks `async_arm`; the others ask a new check beside it, which reads the same closing flag and abandoned mark. The disinfection switch stays free of Home Assistant imports: it is handed the block as a callable, as it is handed the service call. Its record is saved, written and withdrawn inside that one block.

A closing flag on the off-restore record makes `async_arm` answer False from the unload's first step until the next setup's `async_setup` in `off_restore.py`, which every path back to a loaded entry runs, a retry after a failed setup included. A write that armed before the flag is in flight and lands.

**No gap.** The cancel follows the last write's end without an await between, so no write can start there. A block opened later is refused by the check.

**A failed setup** runs only synchronous callbacks that must return None (`tests/entities.py` pins it), so the callback starts the same end as a task, and the retry's settled waits for it. No restore is written then, as today; the key stays armed on disk.

**When settled expires** (5 s) the setup goes on. No actuator write is left, because the unload itself waited for those (one limit, below). What may still be written is the store of a save that is itself the named task; the last write wins. The task is marked abandoned: `async_arm` refuses it, and its registry takes no work, so it can command nothing. The hand-back does not depend on it: the restore ran at the unload, and the row an unload defers is handed back by `async_setup` or the existing 300 s timer. Measured with a task that swallows every cancel: unload 6 s, setup 5 s, row handed back, its later arm refused.

**Is the unbounded wait safe?** Yes, with one limit, stated and not bounded: a switch whose own turn-off action waits for a reload of this same entry waits for itself. Measured: main completes, the prototype does not until the action ends. The supply stays armed on disk. Any other wait lasts as long as the slowest call, which ADR-R12-008 accepts (a 6 s call gives a 6.1 s unload).

**The limit of the wait.** The disinfection write gives up after `WRITE_TIMEOUT_S` (10 s). That ends the await and not the thread, so a switch that needs longer can still turn on after the unload; its record is withdrawn at the timeout, as on main. Every other write waits with no bound.

**Other parts.** `_await_off_loop` raises again when `worker_stopping`. The job is sent through a non-blocking pipe under `_REPLY_FRAME_TIMEOUT_S`; a timeout takes the arm that reaps the worker. `reference_days` moves into the solve's own handling in `async_simulate`. `_FENCED_CAUSES` keeps the newest 64. `forget_held` becomes a per-entry drop in `_release_registrations`: keys naming the entry, or an entity no other loaded entry configures, or all when no other is loaded. A key that names neither (`off_loop_timeout`, drc-4) stays while another entry is loaded.

## 3. Restore races

- **D14-s1-02** (text under origin's D14-s1-01): `load_offer_state` returns the cached state if a save filled it during the read.
- **D14-s3-03** (text under origin's D14-s3-02): `room_record.py` keeps the first read to land.
- **D14-s1-01** is #4462's wiring leak. **D14-s1-03** has no readable text: carried, not designed; `async_diagnose_interval` is unchanged.

`n_restore_race.py` reads 17 at main and 16 here. The harnesses, not that count, close the two findings: it lists shapes and cannot see either fix.

| seam it still lists | disposition |
|---|---|
| `_away_store`, boost's `_store`, `_hybrid_store`, `_room_source_store` | one read each, in `restore_session`; user writers wait for its gate. It is awaited, not cancelled: a cancel would open the gate to a waiting writer. The room source's own save has no gate: lead, no reading |
| debugger's `_store` | read before its listener is attached |
| off-restore's `_store` | read once, under a lock |
| `SlabKeep.store` | the read returns a value and replaces nothing in memory |
| `offer_store`, `async_note_cycle` | the two fixes above |
| `store_of` | `load_record` sets its loaded flag before the read, so a second pass can go on without it. Lead, no reading: carry to R12-SEAM-actuation-lifecycle, whose files hold it |
| five coordinator loads, and the clean-up save in `_async_load_manual_plan` | awaited at the unload; that save runs inside the load |

## 4. Parts, budgets, order

| part | carries |
|---|---|
| 1, critical | D1-s1-71 with #4478, the circulation send and the table of writes, #4462 and D14-s1-01, D1-s1-03, -04, -05, -06, -74 |
| 2, after 1 | D1-s1-73, D9-s2-02, D9-s2-03, D14-s1-02, D14-s3-03 |
| 3, after 1 | D1-s3-04, D1-s3-71, D1-s3-76 |

All three together breach one budget, `module_excess_loc`, by 16 lines (revision 3 adds one), 27 of them the new send. Part 3 pays by first moving `_reply_ready`, `_frame_reader` and `_read_reply` (79 lines) and the send to a pipe module; that move is not prototyped. `tools/audit/archscore/` reads IMPROVES, nothing worse; nearly all of it is `shared_inplace_writes`, which the plan credits to R12-SEAM-cycle.

**Merge after #4854 and #4872.** Conflicts with the prototype, at today's heads, none of them with main unless said:

| pull request | conflict |
|---|---|
| #4854 dd75ca236c95 | `coordinator.py`, `heat_curve.py`, `pump_arbiter.py`: its writes go inside the in-flight blocks. It also edits `disinfection.py`, `pump_mode.py` and `off_restore.py` and adds no block there: revision 3 goes on top of its text |
| #4872 95b3f25cce2d | `coordinator.py`: it deletes the `_background_tasks` clear part 1 replaces |
| #4843 3a00e18d32d8 | `tests/features_actuation.py` only; its `_spawn` of a save needs no mark now |
| #4809 ffe2a716c791 | `coordinator.py`, and with main already |
| #4808 cfd6c77fc547, #4845, #4855, #4857 | none |

**R12-SEAM-actuation-lifecycle** merges after this group and holds `disinfection.py`, `legionella.py` and `off_restore.py`; a write it adds follows the one rule. `legionella.py` does not change here.

**Files beyond the brief's list:** the new module, `boost.py`, `circulation.py`, `disinfection.py`, `supply_hold.py`, `fault_log.py`, `heat_curve.py`, `log_latch.py`, `off_restore.py`, `pump_arbiter.py`, `arbiter_record.py`, `tests/seam_map.json`, `docs/architecture.md`. Drop `solve_gate.py`. Carries for the fixer: drc-2 (`tests/plants.py` to one restore), drc-3 (a closure for each new module); drc-1 waits for D14-s1-03's text; drc-6 to drc-11 stand as the round 2 verdict words them.

## 5. Evidence

Main against prototype. "Left off" is the pump's last landed call.

| finding | harness or probe | main | prototype |
|---|---|---|---|
| #4478 | finder's `realloop.py` (fab576b0cecb): race_switch_left_off | 1 | 0 |
| #4462, D14-s1-01 | same run: coordinators alive, 6 instances | 5 | 0 |
| D1-s1-71 | unload_probe save_held: left off | 1 | 0 |
| D1-s1-71 | sync_switch, off in an executor thread; reload is the same on a reload | 1 | 0 |
| D1-s1-71 | past_bound, 6 s call; stubborn, call that ignores a cancel | 1 | 0 |
| D1-s1-71 | circ, circulation pump left off | 1 | 0 |
| D1-s1-71 | seams: boost save, fault-log save, arbiter pass that act after the unload, of 3 | 3 | 0 |
| none (round 1's fault) | load_save: stored ledger lost | 0 | 0 |
| D1-s1-03 | ledger: backfills from the old run | 1 | 0 |
| D1-s1-04 | the table is removed | 1 | 0 |
| D1-s1-71 | write_probe disinfect: the switch left on after the unload | 1 (revision 2: 1) | 0 |
| D1-s1-71 | mode: the write lands after the unload, and the slot ends on it and not on the handed-back mode | 1 (1) | 0 |
| D1-s1-71 | restore: a cycle's restore lands after the unload | 1 (1) | 0 |
| D1-s1-71 | handler, supply_on, mqtt: sent after the unload by a handler | 1, 1, 1 (1, 1, 1) | 0, 0, 0 |
| D1-s1-05, -06, -74 | offers: searches alive, refresh active, listener calls | 2, 1, 1 | 0, 0, 0 |
| D1-s1-73 | unit_probe: other entry's repeated warnings, of 3 | 3 | 0 |
| D9-s2-02, D9-s2-03 | causes kept of 1000; latches after 200 failed setups | 1000, 200 | 64, 0 |
| D1-s3-04, D1-s3-71 | reruns while stopping; 2 MiB send stuck (deadline cut to 1 s) | 1, 1 | 0, 0 |
| D1-s3-76 | steady: kinds that escape, of 2 | 2 | 0 |
| D14-s1-02 | finder's `detect_restore_race.py` (29e929663c) | 1 | 0 |
| D14-s3-03 | finder's `r12_state_races_replay.py` (c7f13c7dc5): rows overwritten; serial arm 0 at both | 1 | 0 |

D1-s1-04's figures are the finding's at main and the removal here, not a run.

**Mutation run.** Cancelling before the wait: sync_switch and past_bound read 1 again. stubborn stays 0, so it cannot replace them. Revision 3's three, each caught: the check always answers yes (handler, supply_on and mqtt read 1), the check without its block (disinfect and mode read 1), the restore without its block (restore reads 1).

**Null control.** 12 setups (duty off, observe, control; reload and disable; circulation pump absent and present), nothing in flight: service calls, stored documents, top-level keys, deferral and live registrations are identical at both ends, on this patch too. For the disinfection switch: the same turn-on, ended before the unload begins, reads 0 at main, revision 2 and here, on then off.

**Failing tests first**, in `tests/features_surface.py`, on a fake `hass` that runs its tasks: one per row, starting with sync_switch, then disinfect, handler, mode, restore, load_save, circ, and a setup beside a task that never ends. The disinfect test runs the real `_drive_switch` from a refresh, with a turn-on that lands from a thread 0.5 s later, and asserts that the last call is off; its control ends the call first. **Mutation targets**: the order of wait and cancel in end; the closing test and the abandoned test in `async_arm` and in the new check; the block around the disinfection write, the mode write and the restore; the stop mark on refusal; the blocking send; the bound in settled; the single sweep.

**Existing scripts on the prototype**, read at revision 2 and not run again on the patch; on the patch, unload_probe's arms and null control, write_probe and `tests/structure.py` were run, and every arm of unload_probe but own_reload (not run) reads as in the table. With the hand-built doubles in the suites moved to the new calls (the edits are in the prototype), these pass whole: features (6488 checks), actuation, golden, plan, cycle, manual plan, finite boundary, inputs and debug collection. The features double that builds a reloaded coordinator by hand must also run `async_setup` in `off_restore.py`, as every real setup does. Inputs ran on the form before loads were awaited. One check is red in each of two scripts, both for the fixer in part 1:
  - `tests/features_surface.py`, 1 of 855: R11-SCEN-COV-3 loads the ledger twice and expects the second to cancel the first's backfill. The coordinator loads it once per run, so the pin goes with the table.
  - `tests/guard_pins.py`, 1 of 614: pin 69b933a6 on the wedged-task warning, whose text and count change.
  - Not run: `tests/entities.py`, which will ask for the module map and importer list in `docs/architecture.md` and still names the removed backfill table, and `tests/doc_claims.py`. No golden moved and nothing is claimed.

## 6. Setups

| D12 setup | behaviour |
|---|---|
| power switch absent / present | no cut-off or supply restore / section 2 |
| duty off / observe / control | null control identical / also hands its row back in the grace, as now |
| circulation pump | its send now waits for the call, in the cycle too |
| space set-point, heat curve, MQTT, valve, frequency | armed and sent in one block, restored once |
| hot water, disinfection switch present / absent | a turn-on in flight lands, then the switch is released after the restore / no write |
| mode select, with "no cooling circuit" set / unset | a mode write in flight lands before the row is handed back / this write is never made |
| room list, fault entity, scenario savings | absent: no record or task; present: tracked and flushed |
| two entries | only the leaving entry's tasks and latches go |
| buffer, second zone, extra heat, other sensors | not read by this change |

## Alternatives that lost

- **A block for the disinfection turn-on alone** (round 2's fix): it leaves the mode write, the cycle's restore and a late handler, which read 1 with it.
- **Track every service handler in the registry**: the package has many and Home Assistant owns their tasks; the check at the write needs no list.
- **Hold the disinfection block past its 10 s**: a device that never answers would then stall every unload, which that bound exists to prevent.
- **A bound on the write wait**: past it the restore lands before the off. That is the finding, and it changes an approved decision.
- **Re-arm past a bound and let the timer hand back**: the pump stays off for up to 300 s, and a call that lands after the timer still wins.
- **Cancel, and trust the task's end**: the executor thread goes on after its task has ended (the review's point 1).
- **Cancel loads**: loses the record a waiting save then overwrites (section 1).
- **Refuse the setup until the old task ends**: one stuck task would keep the entry unloaded until a restart.
- **Home Assistant's own entry tasks**: cancelled only after `async_unload_entry` returns, so after the restore.
