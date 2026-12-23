Design review: approve 3dfeec06887dcb84b84404d625139db5932e22d0

Round 2's one class-open point is resolved, and I found no in-flight write of the class left without a block at an unload. This is a delta review of `fff1dcd565..3dfeec0688`. Bases run: main 6502411cdb45 (no production file differs at 0c3dbf01df4c), the prototype 3c8c20786cf5, and the prototype with `proto/revision3.patch`. This is an approve, not a third revise, so the re-cut order does not apply. The fixer starts from this note and the carries below.

## The point under review

**The disinfection turn-on.** `_drive_switch` reaches the device only through `DisinfectionSwitch.turn_on` and `release`. Both writes now run in the guard, with the record's save, write and withdrawal inside one block. `release_blind` is deliberately unguarded and runs after the unload's wait. The switch lands on, then off.

**The enumeration.** `proto/actuator_writes.py` reads 12 senders. A separate text search for service calls, handed-on callables, entity methods, MQTT helpers and HTTP writes found no other device write; the HTTP calls are price and weather queries. The three senders the note excludes are correctly excluded, and `handle_assign_entity`'s `write_setpoint` is a local flag. `repairs.py` stays outside, as round 2 accepted.

**The departure, `pump_mode.write_mode`.** The designer is right and round 2 was wrong. The write goes to the row's own mode slot. At main the unload ends at 0.11 s and "Heating" lands at 0.50 s, with nothing after it. On revision 3 "Heating" lands at 0.50 s and the handed-back "heat_dhw" at 0.51 s. The block belongs there; its key is drc-12.

**The new closing test in `async_restore`** does not stop the hand-back: the 300 s timer, a removal and the next setup all pass the reason "unload". No restorer goes through `switch_supply` or `heat_curve.publish`, so the new check refuses no restore.

## Readings

| write_probe arm | main | prototype | revision 3 |
|---|---|---|---|
| disinfect, left on | 1 | 1 | 0 |
| disinfect_null | 0 | 0 | 0 |
| handler, supply_on, mqtt: sent after the unload | 1, 1, 1 | 1, 1, 1 | 0, 0, 0 |
| mode, restore: landed after the unload | 1, 1 | 1, 1 | 0, 0 |

| finders' own harness | main | revision 3 |
|---|---|---|
| D14-s1 `detect_restore_race.py` (29e929663c): races_detected | 1 | 0 |
| D14-s3 `r12_state_races_replay.py` (c7f13c7dc5): rows overwritten; t0 missing | 1; 1 | 0; 0 |
| same, serial arm: t0 missing (its control) | 0 | 0 |
| `realloop.py`: race_switch_left_off | 1 | 0 |
| `realloop.py`: coordinators alive, instances 1 to 6 | 5 | 0 |
| `realloop.py`: escaped; error_logs | 0; 0 | 0; 0 |

The copies of the two D14 files in the prototype are byte-identical to the finders'. The group's texts at 8b5cf8ff2e7f name no other harness.

**own_reload**, the arm the designer did not run: `own_reload_waits_on_itself` reads 0 at main and 1 on revision 3. On revision 3 the row, space and supply keys stay armed. That is the limit section 2 states, unchanged by the patch.

**The rest of unload_probe on revision 3:** save_held, sync_switch, past_bound, stubborn, reload, circ, seams, offers, ledger, load_save, steady, failed and endless all read as the note's table says. The null arm's output is identical to main's over the 12 setups. unit_probe reads as the table says. `tests/structure.py` reads `module_excess_loc` 21529 against 21513, the 16 the note states; nothing was raised, and part 3 has to pay it.

The long suites were not run on the patch by the designer or by me.

## Mutations on revision 3

| mutation | result |
|---|---|
| the new check always answers yes | caught: handler, supply_on, mqtt read 1 |
| the check without its block | caught: disinfect, mode read 1 |
| the restore without its block | caught: restore reads 1 |
| `async_restore` without its closing test | **not caught** by any write_probe arm (drc-13) |
| the new check without its abandoned test, which the note names as a target | **not caught** by any write_probe arm (drc-14) |

I also tried a handler's restore that passed the closing test before the unload and then waited on a second key's write, as the unload did. On revision 3 the unload waited for it (0 landed late; the prototype reads 1).

## Notes for the fixer

1. drc-12: the mode write's block is keyed "pump_mode", but the restore that writes the same slot waits on the row's key. An unload waits for every key, so it is safe. Turning the optimizer off without an unload is not covered. With a "Heating" write out for 0.5 s and `async_restore(..., "mode_off")` called at 0.1 s, the restore finished first and the slot ended on "Heating", at main, on the prototype and on revision 3. With the block keyed on `pump_arbiter.ROW` it ended on "heat_dhw", and the mode arm still read 0. Use the row's key and add that case as a test. It is on main today and outside this finding's unload claim, so it is no revise point.
Carry: R12-SEAM-cycle-lifecycle (item drc-12)

2. drc-13: write the test that fails without the closing test in `async_restore`: a handler that calls it with "mode_off" after a reload's unload has deferred the row. Only the timer or the next setup may hand that row back.
Carry: R12-SEAM-cycle-lifecycle (item drc-13)

3. drc-14: write the test that fails without the abandoned test in the new check: a task `settled` gave up on that then calls `switch_supply` with on, after the next setup has cleared the closing flag. It goes with drc-6 and drc-11.
Carry: R12-SEAM-cycle-lifecycle (item drc-14)

4. drc-15: conflicts of the patched prototype at today's heads. #4854 dd75ca236c95: `disinfection.py` as well as `coordinator.py`, `heat_curve.py` and `pump_arbiter.py`, plus `tests/entities.py` and `tests/features_actuation.py`. #4872 has moved to 2a3a32cb34ab and still conflicts in `coordinator.py` only. Re-read both merged diffs before starting, and put every write #4854 adds under the one rule.
Carry: R12-SEAM-cycle-lifecycle (item drc-15)

5. drc-16: run the long suites on the merged form, since they were last read before this patch, along with `tests/entities.py` and `tests/doc_claims.py`, which were never run.
Carry: R12-SEAM-cycle-lifecycle (item drc-16)

6. drc-17: the 10 s limit reproduces. With an 11 s turn-on, the switch is left on after the unload and no record of it is kept. The note states this, and round 2 asked for no more than that.
Carry: dismissed: stated limit, withdrawn at the timeout as on main (item drc-17)

drc-2 to drc-11 stand as the note and the round 2 verdict place them.

## Decisions

None open.

Seat token count: not reported by the harness.
