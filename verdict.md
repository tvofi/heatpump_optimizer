Design review: approve f3cdc32374f99de5e9fc6bd52cca5776fa173add


# R13-SAFE-STOP, second reading: S5, S7 and S9

The fixer may start, after the write door and the hold ledger. All three rules can be built as meant, without another shape. S9 needs three lines the note does not name.
Runs: the prototype on `b0f0e2cc516a`, with each rule built from the note's words on top of it (`runs/`, beside `rig.py`). Relay and pump are simulated. "Read" marks a point without a run. Settled parts were not read again.

**S9, an orderly stop.** As written it sends nothing, as the first review said. In a pause nothing is missing: the values were lent before the off, with a prompt or a late reading. What is left cold is the hot-water run: mode "DHW", set-point 25. With `timed_off` let through at a stop, all three houses tried (mode and water; everything; mode only) stand on "Heating + DHW" and 45, in a pause, a heating run and three minutes of hot-water runs. It costs at most two writes at the stop. At the next start, 3 or 40 min later, the plan's values come back, the value before is still 45, and nothing is taken for a person's choice.
**S5, after a refused off.** The clause holds. Refused 5 or 20 min, then taken: without the later lend none of the pause is covered (0 of 535 min, 0 of 510); with it all but the first 30 min, a quarter of N. The mode already stood on "Heating + DHW", because an idle step serves it.
**S7, a switch that came on by itself.** As an owed off it is on for 10 min in all eight pairs of N (30 to 240) and cycle (30, 120), also with a late reading; 13 if the relay reports 3 min late. The prototype without the rule: up to 60.

## Notes for the builder

1. S9 needs: `timed_off` allowed while the ledger is closing (`async_restore` refuses it); a call outside the `_holds(...)` test in `async_let_go`, because in a hot-water run no switch is held and the loop does nothing; the condition "with the field" from `limit()`. Allow it for the stop only: in `_CLOSING_REASONS` it would also hold at a reload, where the mode's hand-back waits (read). Test: a stop in a hot-water run.
   Carry: R13-SAFE-STOP
2. `_row_waits` needs no change for S9: in a pause all is lent before the off. Only a mode still on hot water when a bare off lands is held back by it (read; an early cut-off or a space block). Letting `timed_off` pass there cost one more tank write and lost nothing (run); `_lead_mode` already writes the mode to a switch that reads off.
   Carry: R13-SAFE-STOP
3. S5: until the first renewal after a refused off the pause is not covered, N/4 long. The settings check may not say "back before each off" for it; its rule "only where the last lend landed" has to read the plan's later write too.
   Carry: R13-SAFE-STOP
4. S7: a push on the relay's own button looks the same as its timer. With the owed off such an on ends after 10 min, before only at the next cycle (30 min in the run, up to the interval). Owe the off only where the switch came on between N - 2 and N + 5 min, the test `came_on` already makes; any other on waits for the cycle as today. Test both.
   Carry: R13-SAFE-STOP
5. S7's sentence "one start (10 min on; 60 at N = 60 under a cycle of 120 ...)" gives figures from before the owed off. With it: 10, plus what the relay reports late.
   Carry: R13-SAFE-STOP
6. Commit 5 (the worked example of #4243) is dropped, see below. The issue form for new recipes stays.
   Carry: R13-SAFE-STOP
7. A hung solver in a house without a timed switch leaves the pump off for good. The note hands it to the coordinator; no group owns it yet.
   Carry: dismissed: outside this group, the coordinator names the owner

## Decided in the owner's place (given with the order, not by me)

- An orderly stop gives mode and set-points back only in a house that has entered the time. S9 is within that; the ledger's docstring, which names the switch alone (ruling of 24 December), is changed with it.
- The worked example of #4243 is not printed anywhere.

Not done: a real relay or pump; the actuation suite on the prototype; the remaining rules of S4, S5 (10 s limit) and S8, which the first review left to the builder's red tests.
