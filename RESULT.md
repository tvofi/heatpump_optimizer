Design done: f3cdc32374f99de5e9fc6bd52cca5776fa173add
# R13-SAFE-STOP, the design

The note is on `refs/heads/design/r13-safe-stop`. It rests on a prototype over the hold ledger at `b0f0e2cc516a`, run minute by minute through simulated days.

**What it gives.** A house enters after how many minutes its switch comes on by itself. From then on the off is sent again in time, and the pump's own mode and set-points are put back before each off. If Home Assistant dies in a pause, the pump is on and set to heat again after that time at the latest: after each of the day's 660 paused minutes, where today a house steered by mode and set-point gets none, even with such a relay. Without the entry every order of the day stays as it was, in all twelve kinds of house.

**The live review** wrote ten findings, all taken, the first only for houses that enter the time. Only one half of F7 (the switch's late reading at a switch-on) is in the prototype and measured. Designed and not run: the orderly stop, a relay that refuses the off, the two nights when the clock changes, a mode select that hangs, an on that raises, Off after a failed give-back, when the settings check may say "fits", the early end of a start the switch made by itself, and the line for the disinfection switch.

**Decided in the owner's place**
1. The worked example of #4243 is not printed, with or without a name, until its author answers. The order said "without a name until its author agrees"; the owner's own comment there of 1 January says nothing is printed before the answer. The stricter word holds. *Pending owner confirmation.* No answer at 01:34Z.
2. An orderly stop today switches the pump on but leaves its mode and set-point as the plan had them. It gives those back too only where the time is entered, because a house that does not use the feature shall stay as it is. The others read it in the settings check. Giving them back in every house is the owner's to widen; it costs two or three writes at each restart.
3. The off is checked every minute but sent every quarter of its time: 22 orders a day at 120 min, as many as today, not 660.
4. The time is 30 to 240 min, 120 suggested: the accepted card says "within 2 hours".
5. The switch must be seen to come on once, and to stay off when told again, before we say "fits". The first long pause is that test and costs one start of the pump (10 min; an hour at 60 min under a two-hour cycle); after 60 days it is repeated.
6. "Not covered" is a line in the settings check, never a warning. Only a switch that did not come back as entered raises a repair.
7. Ten more writes a day to the pump in a house that enters the time. Without them the pump comes on and does not heat the rooms.
8. A switched heating circulation pump is off in most mild pauses and stays off. We say "not covered" and give a recipe; we do not keep it running through every pause.

**Not measured:** a real relay or pump; the repository's own actuation suite on the prototype (the base alone did not finish it in 20 min). The field's form and the texts are designed, not built.

**To carry, without an owner:** in a house without a timed switch a hung solver leaves the pump off for good, because the stale exit runs from the cycle only. Somebody has to own it; this group does not build it.

**Structure budgets:** the prototype is over in three rows, by one each: `class_excess_loc` (the new field's line in `EntryConfig`), `dead_top_level_symbols` (`came_back`, which gets its reader in commit 3) and `functions_cc_over_15` (one function to split, not yet named). `module_excess_loc` falls by 37. The fixer pays all three; no raise is asked for.

**Weakest point.** We see the switch come on, not the house grow warm. And for a Shelly the maker does not say whether a repeated off starts a running time anew; only the second long pause at home shows it.
