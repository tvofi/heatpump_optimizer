Design review: revise fff1dcd56570deaf42c52ea6e2a9a4f90e7c643d

Class: class-open, one point. Everything else in round 1's verdict is resolved, and the registry, the unbounded wait and the settled wait hold up under test. Read at main 6502411cdb45 (the note's base) against e24da1b7f0: no production file moved between them. Prototype read and run at f5f6bfc9995b; its only change after 7c1e52ad6de5 is a test double. The runs are in `ev/readings.md`.

The review began at 5a4aa6230298. The last commit adds the long suites' results and nothing else to the design; the prototype's move to 3c8c20786cf5 touches `tests/features.py` and `tests/plants.py` only, so the runs below hold for it. The suite results are the designer's and were not repeated here.

## Revise point

1. **class-open: the disinfection switch's turn-on has the critical finding's race, and the note does not cover it** (section 2 "No gap" and "When settled expires"; section 6, row "hot water: released after the restore, as now").
   - **Mechanism.** `LegionellaGuard._drive_switch` (`legionella.py:505`) turns the switch on from the refresh or the step tick. That write opens no in-flight block (`disinfection.py` has none), so the unload does not wait for it. `EntryTasks.end` cancels the task, and `async_release_switch` sends the off. With a synchronous switch the executor thread goes on, and its on lands last.
   - **Reading**, by the designer's own `unload_probe` harness through the real setup, refresh and unload, with a 0.5 s executor write: main lands off at 1.27 s, on at 1.66 s; the prototype lands off at 1.27 s, on at 1.65 s. `disinfection_left_on` = 1 at both. The off read back as landed, so `release_blind` has dropped the switch from its owned record: it stays on with nothing recorded to turn it off.
   - **Controls.** 0 when the write ends before the unload, and 0 when the call runs on the loop, where a cancel does stop it. With the same write put inside `off_restore.in_flight` on the prototype: on, then off, 0.
   - **Limits of the probe.** It replaces the follower's decision to switch on, and sets the pump mode to one that makes hot water. The race is not a regression: main has it too.
   - The note's reason for the unbounded wait ("cancelling a call an executor thread is making does not stop it") applies here word for word, and its sentence that no actuator write is left is not true for this one.
   - **Fix wanted.** Put the turn-on in an in-flight block of its own, so the unload waits for it before it cancels. Add `legionella.py` or `disinfection.py` to the file list, whichever holds the block, and name the order against R12-SEAM-actuation-release (#4854, whose head dd75ca236c95 edits `disinfection.py` and adds no block there) and R12-SEAM-actuation-lifecycle. Add the case to section 5 as a failing test. State the limit: `WRITE_TIMEOUT_S` (10 s) ends the await and not the thread, so a slower call can still land late.
   - **Rest of the class**, checked at every actuator call in the package: the supply, row, space set-point, valve, frequency, heat-curve, MQTT and circulation writes are all in a block. `pump_mode.write_mode` is not, but the unload writes nothing after it that it could overtake, so it needs one line, not a change. The set-point a user confirms in `repairs.py` is the same.

## Round 1's points

| point | result |
|---|---|
| 1, a cancel does not stop a call | Resolved for armed writes. sync_switch, past_bound, stubborn, reload and save_held read 1 at main and 0 on the prototype. |
| 2, two owners | Resolved by the orchestrator's ruling. |
| 3, setup waits for ever | Resolved. endless: unload 6.0 s, setup 5.0 s, row handed back, the old task's arm refused. |
| 4, finder harnesses | Resolved. `realloop.py`: race 1 to 0, coordinators alive 5 to 0. `detect_restore_race.py`: 1 to 0. `r12_state_races_replay.py`: rows overwritten 1 to 0, serial 0 at both. |
| 5, seams without a disposition | Resolved in section 3. |

## The new parts

- **Readings.** Every figure in section 5 that has a probe was reproduced at both ends. The null control is identical over 12 setups. The cancel-first mutation too: sync_switch 1, past_bound 1, stubborn 0.
- **Unbounded wait.** Its one self-wait (own_reload) reproduces and is stated. ADR-R12-008 rules the rest.
- **Settled wait.** Also tried: a setup that fails with an 8 s off call out. The retry began only at 8.0 s, because the coordinator's own shutdown callback waits as well; the old off landed before the new on.
- **Budget.** `module_excess_loc` reads 21528 against 21513, as the note says (+15), and nothing else is breached. Without the 27-line send, parts 1 and 2 are 12 under. Part 3's payment is a plan, not a measurement, as the note says.

## Mutations the note does not name

| mutation | result |
|---|---|
| `async_close` does not wait for writes | caught: sync_switch 1, reload 1 |
| the end does not wait for store work | caught: seams 2 of 3 |
| circulation send not blocking | caught: circ 1 |
| the closing test removed from `async_arm` (the note names it as a target) | **not caught** by sync_switch, failed or endless |
| the per-key wait removed from `async_restore` | **not caught** by sync_switch, save_held, circ or `realloop.py` |

## Notes for the fixer

- Carry: R12-SEAM-cycle-lifecycle (item drc-6): no probe fails without the closing flag. Write the test that does: a task that calls `async_arm` between the unload's first step and the cancel.
- Carry: R12-SEAM-cycle-lifecycle (item drc-7): `async_close` already waits at an unload, so the per-key wait in `async_restore` needs its own test: a restore outside an unload (mode off) while a write is in flight.
- Carry: R12-SEAM-cycle-lifecycle (item drc-8): `forget_entry` matches by substring. An entry that configures `sensor.room1` drops another entry's latch on `sensor.room10` (read 1; an unrelated name reads 0). Compare whole ids.
- Carry: R12-SEAM-cycle-lifecycle (item drc-9): `_entity_ids` reads top-level strings and lists only, so a latch on an entity configured inside a nested mapping stays after its entry leaves (read 1, on a made-up nested value). Check it against the real room list.
- Carry: R12-SEAM-cycle-lifecycle (item drc-10): #4854 (dd75ca236c95, `heat_curve.py:276` and `:297`) adds latches owned by `hass` and keyed by MQTT topic, and its design relies on `forget_held(self.hass)` to clear them. Part 2 removes that call, and a topic key names neither an entry nor an entity: it would stay while another entry is loaded.
- Carry: R12-SEAM-cycle-lifecycle (item drc-11): after a failed setup, what `settled` can mark abandoned is the end task, not the work that end is still waiting for. Home Assistant's own bounded wait makes this need a very slow call. Mark the run's tasks, or drop the claim for that path.
- Round 1's drc-2 to drc-5 stand as the note places them.

## Decisions

None open. The orchestrator's rulings in the brief (this group owns #4478 and #4462; no bound on an armed write; R12-SEAM-actuation-lifecycle merges after) are taken as given.
