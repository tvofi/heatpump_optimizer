# STATE

Not finished. Stopped at the clean point the lead asked for (02:00Z). Code: `refs/heads/handoff-wip/r13-seam-lifecycle-wip`. `handoff-wip/r13-seam-lifecycle` is not pushed yet.
Base: `handoff-wip/r13-repairs-joined` c30f79a4c5, with `handoff-wip/r13-replay-home` 01f8bb21cd merged in (84e9033049). Both stood there, and main at 33fe6194ce, at 01:39Z. Nothing was re-measured for a moved base, as it has not moved.

## Done
- Every repair of the group, its checks ("R13-SEAM-LIFECYCLE: ..." at the end of `tests/features_surface.py`), and both blocking notes of the live reviewer (L1 failed setup wrote the outage heartbeat; L2 cut interval of a house with a second source counted unpriced).
- Finders' harnesses, base to head: h1 stale_step 2 to 0, wrong_supply 2 to 0; h2 refreshes in the constructor 1 to 0; m4 seams 4 to 0; room race 2 to 0; failed_setup_coord_alive 1 to 0, left_done 2 to 0, legionella_post_unload 1 to 0; double_load 1 to 0; pool gaps 3 to 0; old_ctx clobber 1 to 0; registry torn_alive 5 to 0. Unchanged and not findings of this group: early_cutoff leaks 1, fault_log_due 1, clobbered_savers 2.
- Structure passes; five rows recorded lower (coordinator_attrs 100, multiassigned 69, max_class_loc 5391, module_excess 16612, seam_cut 304). no-copies, doc_claims and the typing census ran without a FAIL.
- Null control, 32 kinds of house by 2 cycles: all plans identical; only `snapshots/count` and `last_taken` differ, since loads never run in that harness.
- `dev/audit/harnesses/r13_outdoor_replan.py`: `hour` 24 cells, 0 colder. `ended` 20 cells, 3 colder (turned cold and stays, no thermometer: one zone 8.07 K·h against 0, two zones 1.16 against 0; turned mild and passes, thermometer, one zone 1.43 against 0). Null 0 differences.
- Mutants planted by hand (`mutants/`): killed, but for the next-room prediction and the snapshot wait, which only `features_model` and `features` cover and which were not run against them; m1 number 23 fell to a NameError, so the late read of the settings has no honest proof yet.

## Open runs at the stop
- The suite on commit 13d027b189: see "Round" below.
- `features_actuation` and `features_surface` changed after that commit: see "Round" below.

## Next, in this order
0. The two red classes at the end of this file.
1. Read or repeat what "Round" names as unread (`tools/runall.sh <out> <jobs> <scripts>` runs on a snapshot; never edit a tree under test).
2. `python3 tests/mutation_table.py --scope changed --pin-killed` (long, detached), then `--scope changed --max 0`. Before it: about 48 added sites unpinned; 33 stale pins already deleted.
3. A real check for the late read of the settings in `_async_rewrite_entry`.
4. `ci_predict` arms under-scoped, class-ratchet and inert-siblings (timed out, unrun). Class counters fell: registry leak 1 to 0, silent zero 52 to 44, swallowed 52 against 53 held; record them if the ratchet asks.
5. The scoped gate, then `prepr.sh` scoped.
6. `python3 tools/audit/archscore/score.py --diff 84e9033049` (over 110 s, detached). Last reading, dS -5.4356 WORSENS, is from before the last fixes: shared_inplace_writes went back to 0 since, coord_footprint rose 2070 to 2091 and needs a payment or a stated reason.
7. Rebuild the history: everything else first, `coordinator.py` with `tests/seam_map.json` in one last commit. Push to both branches (the twin needs a lease).
8. BODY.md, TITLE.txt, RESULT.md with `Fix done:`.

Issues the body closes: 5144 5197 5308 5309 5314 5316 5318 5322 5377 5487 5493 5499 5500 5501.

## Carries
Built: log precision, next-room prediction, the options save lost in a rewrite, fan flag age, silent handlers, the handover's bound and mark (backend only; the card's text belongs to the card groups), the proof with four damaged ledger files. Closed by number: 51 (held hour); `_heated`'s negative leg was already refused, check added; 178 to 180 re-measured.
Not built, to be named in the body: the interval drawn at a mean price (1.7 % mean, at most 4.3 %; money basis, outside these files); tomorrow's holiday (needs a calendar query in `away.py`; 0.36 K); a meter that never repeats (needs a design); grid fee shown against planned (owner's choice, #4487 against P07) and its reader rebuilt per use; 3744, 3784 and 4767 are class collections; R12-CLASS-CLOSE-PRODUCT 15, 17, 18, 20, 21, 22 stand in the plan's entry and no longer in the roster's.

## Ruled out
- Last saves from the stop event: too late against the store's own final write; they are a shutdown job.
- Last saves registered before the first refresh: a failed setup then writes the outage heartbeat (L1).
- Counting the cut interval of a house with a second source without its share (L2): replayed, or left unbooked.
- Changing the live handover in the class: raises shared_inplace_writes; it lives in `_republish_handover_ages`.
- Running tests in the edited tree: false failures.

## Round
Two fixes of test code came out of the round on 13d027b189, both committed: `features.py` stopped at a store double that kept the function a saver hands over, and the learner census in `entities.py` did not name `_book_open_interval` and `TankMemory._persist`.

| script | commit | read |
|---|---|---|
| features_surface, features_actuation | fc872feaf2 | rc 0 |
| features_inputs, debug_collect, finite_boundary, guard_pins, features_cycle, features_dhw | 13d027b189 | rc 0 |
| entities | 13d027b189 | 3 of 3554 failed, all three the learner census, fixed after; the repeat on 0213cd81b1 was still running |
| features | f8aa68b9a4 | past the old stop at line 54927, 4911 ok, no FAIL so far, not finished |
| features_plan | 13d027b189 | no FAIL, cut at 1500 s under load: needs a longer limit |
| block_duty | 13d027b189 | rc 1 after 20 s, cause not looked at; its base reading is not taken: `FAIL _heat_block_panel runs  [TypeError: _panel_coord.<locals>.<lambda>() got an unexpected keyword argument 'eager_start']` |
| class_ratchet | 13d027b189 | rc 1, two classes, see below |
| boost_drift_replay, replay | 13d027b189 | not read to an end |

### The two red classes: first thing to repair
- P11, 73 flagged against 19 held (18 at the base): `python3 tools/audit/classes/p11_write_record.py`. Nearly all new lines are functions this branch does not touch (`assistant.py`, `config_flow.py`, `away.py`), so one new call makes the enumerator read many plain functions as writers. Unproven guess: the callable `EntryTasks.at_end` holds and `_last_save` awaits, by the rule "an awaited callable nothing names counts as a write". Renaming the nested `book` changed nothing. Of the new lines, `_book_open_interval`, `EntryTasks.at_end`, `EntryTasks.end` and `FuseWatch.review` are this branch's own.
- N-staleness, 16 flagged against 14 held (14 at the base): `CONF_LOWER_FAN_ENTITY` and `CONF_UPPER_FAN_ENTITY`, limit inf, quiet unknown, from the fan flags' age carry (`PYTHONPATH=tests/hastub:custom_components python3 tools/audit/classes/n_staleness.py`). Either the flag gets a stated quiet rule the enumerator reads, or the carry is not built in this form.
