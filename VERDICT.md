Design review: revise 7673328bd216ed786e56f41aca54fef47a6314e9

Classes: architecture-unsound, harness, class-open. Read at main 6502411cdb45, plan/r12 07d450e763c2. Line numbers without a file are `design.md`. The prototype is not on origin, so its readings were not checked.

## Revise points

1. **architecture-unsound: cancelling an off call does not stop it, so the critical finding stays open** (l.43, l.73, l.75; `pump_arbiter.py:2006` `switch_supply`).
   `refuse()` cancels everything but saves, the cut-off's off call included. A switch whose `turn_off` is synchronous runs on the executor, and cancelling the awaiting task does not stop that thread. The task then counts as ended inside the bound, so the "past the bound" path is not taken: the restore writes on and disarms, and the off lands afterwards.
   Probe with asyncio only (0.5 s executor write, cancelled after 0.1 s, then a 5 s bounded wait, then "on"): cancelled gives `ended=True, writes=[on, off], last=off`; awaited without a cancel gives `writes=[off, on], last=on`. This models the mechanism; it was not run through the integration.
   The note measures only a call that ignores cancellation (l.73), which is the case that does get noticed.
   Fix wanted: a write already armed is not cancelled. It is awaited, as saves are, and past the bound its key stays armed. Refuse new arms first. Add the synchronous-switch case to section 6 as a failing test: the off runs in an executor job, and the last write to land is on.

2. **architecture-unsound: a second group already owns this seam, and the note does not name it** (l.55-75, l.90).
   `R12-SEAM-actuation-lifecycle` (`wave-r12-groups.json`) carries #4478, "Unload's supply restore races the early cut-off's switch-off; switch left off". That is the actuator half of D1-s1-71 at the same line, `early_cutoff.py:345`. It also carries #4462, the arbiter wiring that keeps an unloaded coordinator alive, which is this note's D14-s1-01 row (l.35).
   Its shape is approved: ADR-R12-008, "Unload restores only after each armed write has landed or failed", and "Unload can take as long as the slowest armed write". Its READY branch `prework/r12/4478` (ee6ccc8fb83a) adds `off_restore.writing` / `in_flight` around 9 arm sites; `prework/r12/4462` (59b679393cc0) clears `held.wiring` in `release`.
   This note's closing flag, cancel and 5 s bound are a second mechanism for the same rule, and they differ from that ADR on both the cancel and the bound.
   Fix wanted: name the group, the ADR and both branches; say which mechanism stands and what the other group loses; give the merge order between the two. See decision A.

3. **architecture-unsound: the next setup waits with no bound** (l.45, l.73).
   `settled(entry)` awaits the tasks that ignored two cancels. A switch call that never returns then holds every later setup of the entry, where today the reload completes. The brief asks for a bounded wait (item 2).
   Fix wanted: give `settled` a bound, say what setup does when it expires (which stores may still be written, and that the armed key is still handed back), and add a test with a task that never ends.

4. **harness: finder harnesses exist on origin and the note does not use them** (l.28-35, l.122).
   - #4478: `harnesses/m1b/realloop.py` on `r12pre/find/D1-k1` (fab576b0cecb). It runs the real unload, reads `race_switch_left_off` = 1 at its baseline and 0 perturbed, and has null controls. It measures the critical finding's actuator half.
   - Register D14-s1-02 (N-restore-race): the text and harness are under origin's D14-s1-**01**, `load_offer_state` overwriting a newer save; `detect_restore_race.py` at 29e929663c, reading 1.
   - Register D14-s3-03 (N-restore-race): the text and harness are under origin's D14-s3-**02**, `room_record.async_note_cycle` loading twice; `r12_state_races_replay.py` at c7f13c7dc5, reading 1, serial 0.
   The register's s1 ids run one ahead of the texts: origin's s1-03 copy-style and s1-04 comment-style are the register's s1-04 and s1-05. So both restore-race sites the note inferred have a readable finding.
   Fix wanted: cite the three harnesses in section 6, and replace "those texts are not designed here" for these two ids.

5. **class-open: restore-race seams left without a disposition** (l.128).
   `n_restore_race.py` reads 17 at main, reproduced here. The note takes it to 15 and explains six coordinator loads. The other nine are not mentioned: `store_of`, `_away_store`, boost's `_store`, `_hybrid_store` and `_room_source_store`, debugger's `_store`, off_restore's `_store`, `SlabKeep.store` (each a store built per call), and the save inside `_async_load_manual_plan`.
   Fix wanted: one line that covers them, or names why each is out of scope and which group holds it. boost's `_store` matters most, because section 1 moves its writer.

## Decisions routed

- **A, `decision: orchestrator`**: which of R12-SEAM-cycle-lifecycle and R12-SEAM-actuation-lifecycle owns "unload waits for armed writes" (#4478) and the wiring leak (#4462), and in what order they merge. Suggested: the registry, the refusal of new work and the unload order stay here; the per-key in-flight wait comes from `prework/r12/4478`, in whichever group lands first.
- **B, `decision: orchestrator`**: confirm the id shift in point 4. D14-s1-01 (N-registry-leak) and D14-s1-03 (N-unbudgeted-background) have no readable text under any id in the two D14 handoffs. The group's brief says not to guess such an id. The wiring leak can rest on #4462. The change to `async_diagnose_interval` (l.82) rests only on the class enumerator, so it should stay an unbuilt carry until this is ruled.
- **C, `decision: owner`**, only if a fixed bound is kept over ADR-R12-008's wait for the slowest armed write: that changes an approved decision.

## Checked and sound

- 8 spawns on `hass` outside the coordinator: the same 8 found here. The two `_tick` functions in `pump_arbiter.py` are the only async trackers on the cycle's side that reach an actuator; `_due` in `off_restore.py` is the intended hand-back.
- Moving the flushes after `async_shutdown` loses nothing: the room, room-source, slab and fault-log flushes do not read the released latch. The restore writers do not read it either, so one restore after the latch can still write.
- The first refresh of a setup takes the light path and was not found to arm anything, so a closing flag cleared in `off_restore.async_setup` does not block it.
- `_await_off_loop` lacks the `worker_stopping` test that `_await_optimize` has; `reference_days` is outside the handling; the send holds `_PROCESS_LOCK` with no deadline. The fixes fit.
- `n_order_coupling.py` reads 5 at main, as the note says.
- The other open R12 design notes with overlapping files do not touch the unload order. `design/r12-seam-actuation-release-r2` leaves unload against an armed write to R12-SEAM-actuation-lifecycle (point 2) and cites `forget_held(self.hass)` in `async_shutdown`, which part 2 moves.
- The three-part cut is reviewable, with the critical finding first.

## Notes for the fixer

- Carry: R12-SEAM-cycle-lifecycle (item drc-1): if the diagnose change is ruled in, an overtaken press must not answer a bare None. `coordinator.py:10389` logs "No settled interval to diagnose yet" for None and `services.py:1534` returns it as the report. The slot is also shared with the what-if, so say which one a press may displace.
- Carry: R12-SEAM-cycle-lifecycle (item drc-2): `tests/plants.py:652-659` repeats the two-restore unload by hand; move it to the one-restore order.
- Carry: R12-SEAM-cycle-lifecycle (item drc-3): the new modules (registry, and part 3's pipe module) need a measured closure, or `tests/entities.py` fails.
- Carry: R12-SEAM-cycle-lifecycle (item drc-4): `off_loop_timeout:<function>` latches on `hass` name neither an entry nor an entity. Under l.84 they stay while another entry is loaded; pin that in the D1-s1-73 test.
- Carry: R12-SEAM-cycle-lifecycle (item drc-5): clear the closing flag on every path back to a loaded entry, including a retry after a failed setup.

`brief_lint.mjs` accepts only JSON, so it cannot lint this note; the note's file citations were checked by hand and resolve.
