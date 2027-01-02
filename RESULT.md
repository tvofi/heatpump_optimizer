Fix review: request-changes a7838d05138e012526f7f80f4865cf921c6f77d2
R13-SEAM-HOLD-LEDGER over 8f403f067946, round 1 of the frozen head. `harness/` is the reviewer's own but for `rig.py` (the finder's) and `p4_upgrade.py` (the live reviewer's).

## Blocking
1. **After an update from v12.0.0, a renamed entity stays on the plan's value** (`hold_migration.py` async_migrated, `off_restore.py` `_renamed`). A hold taken over from v12.0.0 has neither a registry id nor a value last written, so it is not followed to the new name until the plan moves that entity once.
   House: updates in the middle of a hold, renames, picks the new name in the options, then Off, disable or removal. In 180 exits 222 entities stay: mode Heating for Heating + DHW, tank 40 for 50, silent switch on for off. With two plan steps in between, still 96. v12.0.0: 0 of 180. A hold this release made itself: 0 of 180. `mine.py old.v12.json rename`. It also makes `docs/configuration.md` false ("one you only renamed keeps the value it is to go back to").
   Repair tried: the migration stores the registry id, and `_renamed` takes a hold with no value last written as renamed where the registry does not answer: 0 in all 720 exits. No suite was run on it.
   Carry: R13-SEAM-HOLD-LEDGER
2. **Back to v12.0.0 in the middle of a hold, and Off gives nothing back.** v12.0.0 drops the new record (a mode in words, keys it has no writer for, no `night_before`).
   House: Off right after going back: 228 entities stay in 120 exits (mode, tank, silent switch, night hours); after seven more plan steps 80, all night hours (5 and 8 for 21 and 5), for good. From a store of v12.0.0 itself: 0. With Off before going back: 0. `mine.py old.head.json down`.
   Smallest repair: one sentence in the body and in `docs/configuration.md`: turn the optimizer Off before going back. v12.0.0's notes did the same for the combi tank. The body names no such limit.
   Carry: R13-SEAM-HOLD-LEDGER
3. **On the joined tree, Off behind a call that never returns gives back the power switch alone** (`async_restore`, order of HOLDS). The switch now comes first, its hand-back ends the minute tick, and the pass then waits at the hung curve topic for good.
   House: heat-curve topic hangs, person turns Off: frequency 45 for 70, valve 18 for 22, hot-water pump off for on, after two ticks. Write door alone (3789354bfbd2): 70, 22, on after one. Same with its newest head 3e772162f00f. `hung_off.py`.
   Repair tried: go through the keys with no write in flight first (`sorted(order, key=lambda k: k in held.writing)`): 70, 22, on at once; `features_actuation.py` whole on the joined tree, 832 checks.
   Carry: R13-SEAM-HOLD-LEDGER
4. **Four rules the body or the documents state have no check** (mutation-vacuous: unload-no-second-timer, row-off-waits-for-fault, standdown-into-a-fault, everyday-with-disinfection): tried again every five minutes, not once; Off does not wait for a pump fault; no frequency goes back into a fault; Off during a disinfection gives the everyday set-point. Each broken, `features_actuation`, `features_cycle` and `features_surface` pass whole; the other scripts were not run on them. Of 33 own mutants 25 die in the new section and one more in the whole script. Also alive: remove-forgets-left, slot-restored-any-entity, follow-keeps-old-registry-id.
   Carry: R13-SEAM-HOLD-LEDGER

## The join with the write door (3e772162f00f), conflict by conflict
- circulation.py: `told.landed(now)`, then `await off_restore.landed(entry, pump, float(on))`; the door's `watch_switch` stays ahead of the call. off_restore.py: this group's text with the door's "each minute one is in flight". features_actuation.py: both sides.
- coordinator.py `_async_hand_back`: the door's `fault_hold.holding(...)` read first, since it moves the latch `async_cycle` reads; then `async_cycle(..., off, stale)`, then the stand-down under `not faulted`. `async_release_on_off` goes.
- Tests to change: `features_cycle.py` expects the switch off before the tick, and it is on at once now (ask for frequency and valve instead); `features_surface.py` `_ss_learn_duty` sets `night_before`, which is gone. `entities.py` was red on three checks at 3789354bfbd2: two undispositioned float reads of the door, and the worker-tree mutant swap, cause not looked into.

## What holds
- Finders' h1, h2, h4, h8, f71, f74, f75, f76 at both ends: every figure of the body's table. Update from v12.0.0, 4590 runs: 0 of 2694 left. 240 random histories: 0 left. Two entries on one pump: 81 left, v12.0.0 84.
- Null control, 15 other kinds of house by 4 (thermostat or input boolean as power switch, one output only, nothing written): 0 of 60 moved in 3420 calls. 36 get the same calls in another order on a stale plan. Stores equal to the byte but for the empty `night_before`.
- Closures: `closure.py check --partial` holds on three scripts recorded here; the 34 are exactly those that list `off_restore.py`, which imports the new module on load. `features_actuation.py` whole at this head: 820. `entities.py` and `doc_claims.py`: green as the builder names them, not repeated. Version, claims and goldens untouched, budgets fall, merges with main.
- Earlier readings: their findings are repaired or named, but for the rename after an update (finding 1). Not re-derived: the body's 17 of 20 and its dS.

## Notes
- Note: a plug without a registry entry, found off in place of a deleted one, is switched on at Off; limit 5 says so. Carry: dismissed: named limit, cannot be told apart
- Note: body: the two cases added from the write door's review (a frequency that comes back with another value; a device that never answers) have no answer. Carry: R13-SEAM-STEP-PASS
- Changes what a home does: a new notice after seven days, the register written back at a stand-down, the pump switched on once in cooling. The rest is repair.
- Docs: rename, going back, seven days, five minutes, stand-down | rename, downgrad, go back, set back | the rename sentence of finding 1
- Decided in the owner's place: finding 2 blocks for a sentence, not for a second record format.
