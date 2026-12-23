# R12-SEAM-cycle-lifecycle, revision 2: armed writes land, then the unload ends the rest and restores

Read at main 6502411cdb45, `plan/r12` 07d450e763c2, the verdict 437c2d0b8ea8 and the finding texts at 8b5cf8ff2e7f, 29e929663c and c7f13c7dc5. The prototype is on `handoff-wip/r12-design-cycle-lifecycle-r2-proto` at 3c8c20786cf5, with its probes in `proto/`. Round 1's prototype was never pushed; this one is rebuilt, and every reading below was taken again.

**Owner.** The coordinator owns the entry's lifecycle (ADR-R12-038). `off_restore.py` owns which writes are in flight (ADR-R12-008). A new leaf module, entry_tasks, holds the registry. New names carry no code marks until they exist in the tree.

**Ownership between groups** (orchestrator, decision A). This group takes #4478 and #4462 from R12-SEAM-actuation-lifecycle, which keeps #4464 and #4485 and merges after this one. Part 1 starts from `prework/r12/4478` (ee6ccc8fb83a) and `prework/r12/4462` (59b679393cc0). Both were merged onto main 6502411cdb45 and checked again: `tests/features_actuation.py` passes all 213 checks, and the finder's `realloop.py` reads as in the table. The merge conflicts in `circulation.py` only because main now arms the restore for on and off alike; keep main's rule inside the branch's block.

## Answers to the review

| point | answer |
|---|---|
| 1, cancel does not stop a call | An armed write is never cancelled. The unload refuses new arms, waits with no bound until every write in flight has ended, and only then cancels. Round 1's order is kept as a mutation and fails (section 5). |
| 2, two owners | Settled by decision A. The branch's in-flight wait stands; round 1's bound on the restore and its "past the bound" path are gone. |
| 3, next setup waits for ever | It waits 5 s, warns by name and goes on (section 2). |
| 4, harnesses unused | All three are cited and run. Both D14 restore races are designed from their texts. |
| 5, nine seams without a word | Section 3. |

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

**Refusing arms.** A closing flag on the off-restore record makes `async_arm` answer False from the unload's first step until the next setup's `async_setup` in `off_restore.py`, which every path back to a loaded entry runs, a retry after a failed setup included. A write that armed before the flag is in flight and lands.

**No gap.** The cancel follows the last write's end without an await between, so no write can start there. A write that arms nothing (supply on) may still open; the restore waits for it by key.

**A failed setup** runs only synchronous callbacks that must return None (`tests/entities.py` pins it), so the callback starts the same end as a task, and the retry's settled waits for it. No restore is written then, as today; the key stays armed on disk.

**When settled expires** (5 s) the setup goes on. No actuator write is left, because the unload itself waited for those. What may still be written is the store of a save that is itself the named task; the last write wins. The task is marked abandoned: `async_arm` refuses it, and its registry takes no work, so it can command nothing. The hand-back does not depend on it: the restore ran at the unload, and the row an unload defers is handed back by `async_setup` or the existing 300 s timer. Measured with a task that swallows every cancel: unload 6 s, setup 5 s, row handed back, its later arm refused.

**Is the unbounded wait safe?** Yes, with one limit, stated and not bounded: a switch whose own turn-off action waits for a reload of this same entry waits for itself. Measured: main completes, the prototype does not until the action ends. The supply stays armed on disk. Any other wait lasts as long as the slowest call, which ADR-R12-008 accepts (a 6 s call gives a 6.1 s unload).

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
| 1, critical | D1-s1-71 with #4478 and the circulation send, #4462 and D14-s1-01, D1-s1-03, -04, -05, -06, -74 |
| 2, after 1 | D1-s1-73, D9-s2-02, D9-s2-03, D14-s1-02, D14-s3-03 |
| 3, after 1 | D1-s3-04, D1-s3-71, D1-s3-76 |

All three together breach one budget, `module_excess_loc`, by 15 lines, 27 of them the new send. Part 3 pays by first moving `_reply_ready`, `_frame_reader` and `_read_reply` (79 lines) and the send to a pipe module; that move is not prototyped. `tools/audit/archscore/` reads IMPROVES, nothing worse; nearly all of it is `shared_inplace_writes`, which the plan credits to R12-SEAM-cycle.

**Merge after #4854 and #4872.** Conflicts with the prototype, at today's heads, none of them with main unless said:

| pull request | conflict |
|---|---|
| #4854 dd75ca236c95 | `coordinator.py`, `heat_curve.py`, `pump_arbiter.py`: its writes go inside the in-flight blocks |
| #4872 95b3f25cce2d | `coordinator.py`: it deletes the `_background_tasks` clear part 1 replaces |
| #4843 3a00e18d32d8 | `tests/features_actuation.py` only; its `_spawn` of a save needs no mark now |
| #4809 ffe2a716c791 | `coordinator.py`, and with main already |
| #4808 cfd6c77fc547, #4845, #4855, #4857 | none |

**Files beyond the brief's list:** the new module, `boost.py`, `circulation.py`, `fault_log.py`, `heat_curve.py`, `log_latch.py`, `off_restore.py`, `pump_arbiter.py`, `arbiter_record.py`, `tests/seam_map.json`, `docs/architecture.md`. Drop `solve_gate.py`. Carries for the fixer: drc-2 (`tests/plants.py` to one restore), drc-3 (a closure for each new module); drc-1 waits for D14-s1-03's text.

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
| D1-s1-05, -06, -74 | offers: searches alive, refresh active, listener calls | 2, 1, 1 | 0, 0, 0 |
| D1-s1-73 | unit_probe: other entry's repeated warnings, of 3 | 3 | 0 |
| D9-s2-02, D9-s2-03 | causes kept of 1000; latches after 200 failed setups | 1000, 200 | 64, 0 |
| D1-s3-04, D1-s3-71 | reruns while stopping; 2 MiB send stuck (deadline cut to 1 s) | 1, 1 | 0, 0 |
| D1-s3-76 | steady: kinds that escape, of 2 | 2 | 0 |
| D14-s1-02 | finder's `detect_restore_race.py` (29e929663c) | 1 | 0 |
| D14-s3-03 | finder's `r12_state_races_replay.py` (c7f13c7dc5): rows overwritten; serial arm 0 at both | 1 | 0 |

D1-s1-04's figures are the finding's at main and the removal here, not a run.

**Mutation run.** Cancelling before the wait: sync_switch and past_bound read 1 again. stubborn stays 0, so it cannot replace them.

**Null control.** 12 setups (duty off, observe, control; reload and disable; circulation pump absent and present), nothing in flight: service calls, stored documents, top-level keys, deferral and live registrations are identical at both ends.

**Failing tests first**, in `tests/features_surface.py`, on a fake `hass` that runs its tasks: one per row, starting with sync_switch, then load_save, circ, and a setup beside a task that never ends. **Mutation targets**: the order of wait and cancel in end; the closing test and the abandoned test in `async_arm`; the stop mark on refusal; the blocking send; the bound in settled; the single sweep.

**Existing scripts on the prototype.** With the hand-built doubles in the suites moved to the new calls (the edits are in the prototype), these pass whole: features (6488 checks), actuation, golden, plan, cycle, manual plan, finite boundary, inputs and debug collection. The features double that builds a reloaded coordinator by hand must also run `async_setup` in `off_restore.py`, as every real setup does. Inputs ran on the form before loads were awaited. One check is red in each of two scripts, both for the fixer in part 1:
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
| hot water | the disinfection switch is released after the restore, as now |
| room list, fault entity, scenario savings | absent: no record or task; present: tracked and flushed |
| two entries | only the leaving entry's tasks and latches go |
| buffer, second zone, extra heat, other sensors | not read by this change |

## Alternatives that lost

- **A bound on the write wait**: past it the restore lands before the off. That is the finding, and it changes an approved decision.
- **Re-arm past a bound and let the timer hand back**: the pump stays off for up to 300 s, and a call that lands after the timer still wins.
- **Cancel, and trust the task's end**: the executor thread goes on after its task has ended (the review's point 1).
- **Cancel loads**: loses the record a waiting save then overwrites (section 1).
- **Refuse the setup until the old task ends**: one stuck task would keep the entry unloaded until a restart.
- **Home Assistant's own entry tasks**: cancelled only after `async_unload_entry` returns, so after the restore.
