Fix review: request-changes e93b801c1f6c0179132ef61c90f14cd5a2c4ff23
Everything asked for was done, and the earlier findings are repaired or rightly refused. Two blocking findings, each with a small repair. Probes: probes/, run as `python3 probes/<name>.py <tree>` with an absolute tree path.

## Blocking
B1, new with this branch: a start that cannot read the learning store takes the stand-down notice away for good.
- House: frequency control, where the watchdog has stood down and its notice is up. One start fails to read the store; the next one reads it.
- Main 4a56951fdb: notice up after both starts. Here: gone after the first and never back, while control stays stood down. Null, store read at both starts: up at both ends (f_unread.py).
- Lines: coordinator.py:3847-3848 hands `settle` the in-memory latches, False by default where nothing was read; issues.py:262-264 then clears. By reading, `cop_degradation` (same store) and `accuracy_drift` (snapshot store) go the same way; I ran only `freq_watchdog`.
- Repair tried: count the latch as standing while its store's `keeps_document()` is true; the notice then stays up in the same run. Needs a test with an unread store.
Carry: R13-SEAM-NOTICES

B2, the same on main, a seventh window in a function this branch edits: the fault hold lets go of a pump whose alarm still stands.
- House: Control, fault alarm on, Fault hold on. The clock is set back 3 h while the hold stands. In whole cycles 30 minutes apart: 9 writes to the pump in the next 2 hours, the notice gone in 4 cycles, and one the person had ignored is shown again. Not set back: 0 writes, notice up, ignored stays ignored. Same figures on main (f_fault.py).
- Asked each minute, the hold is off for 40 minutes after a step of 1 h and 160 after 3 h (f_clock7.py).
- Line: fault_hold.py:96, `utc_elapsed_seconds(now, latch.since) >= FAULT_HOLD_AFTER`. It contradicts the notice's own text ("Until it clears, the optimizer stops changing the pump's mode and set-points") and the title of this change.
- Repair tried: once holding, hold until the alarm clears (`latch.holding or ...`): 0 writes, notice up, ignored mark kept.
- The same kind, in files this branch touches, all the same on main. Repair them here or dismiss each in the body with its figure. Minutes at a step of 0 / 1 / 3 h:
  - pump_arbiter.py:1596, an ignored write sent again: 5 / 65 / 185. The notice promises "every five minutes".
  - coordinator.py:7712, the frequency written again: 5 / 65 / 185 (the line's own test, not a whole cycle).
  - pump_arbiter.py:1398, a hot-water-only stretch ends with the room under plan: 91 / 151 / 271 (f_rest.py).
  - disinfection.py:238, a lost disinfection switch is told: 30 / 90 / 210 (f_lost.py).
  - legionella.py:550 and :742, the 12-hour end of a cycle: by reading only.
Carry: R13-SEAM-NOTICES

## Earlier findings at this head
- N13 repaired: p_adopt5.py and p_restart.py leave none. H2 (six windows) repaired: the peak guard lets go after 1 minute, 61 and 181 on main. H4 repaired. H3 repaired for real payloads, which all carry the mode. H6 repaired at the set-up; my mutant without that line is killed. T2 corrected.
- H1 rightly refused: whole cycles with every solve failing call the plan stale after 120 minutes, and after 150 with the clock set back 1, 3 or 12 h, the same on main (f_plan.py).

## Checked
- Whole at this head: tests/entities.py, 3535 checks, rc 0; tests/doc_claims.py, 493 checks, rc 0.
- Finders' harnesses at both ends: the figures in the body hold, its stated exceptions too. `layering_rank0_glue.py` stops here as the body says; I did not run the score.
- `pump_arbiter.hold`: every caller in production and tests uses the new form; only the frozen round 11 harnesses keep the old. With a normal clock the stamp is unchanged, so a hold lasts as on main.
- Null control, eight other houses, three whole cycles with entities present (f_null.py): writes, events, notices, payload and stored data equal in the seven with hot water, but for the fault log's start time, which is the run's own wall clock. Without hot water only the fields the body names differ.
- Sixteen mutants of mine against features_surface.py: 15 killed. `keep` answering True for a notice this load raised survives; by reading its callers it changes nothing.
- Fewer notices than before: without hot water, after a feature is switched off, and after a removal, all right; B1 is the one that is wrong. The comparison is with main 4a56951fdb (v12.0.1), not a run of v12.0.0. Clock set forward: read, not run.
- Join with r13-batch-0 (d4e0bf7cf6e1): no conflict; the budget, closure and claim files merge by their drivers. On the joined tree structure, harness_headers, doc_claims, env_drift --all and features_surface pass; its entities.py was not run.
- Docs: hot-water fields, notices, README list, fi and sv strings | notice, repair, reload, ignore, dhw_windows, hold hours | none false but the fault notice's own text under B2.

Kind of change: it changes what a home has (notices per installation, kept over a reload; empty hot-water fields without hot water), not a repair only.
Decided in the owner's place: B2 blocks although main has it, because the group's subject is a warning that lasts as long as its cause.
