Fix review: request-changes b868bcf9760e39277469836d94acd20fa51f7f03
Own runs: `rv/`. The law, the judge and the gate hold; three small faults in the new code block the merge, and ACTUATION and BARE-VALVES wait for them.

**Blocking**
1. A ceiling under what a person wants: `room_alloc.Day._bounds`. Set back (away, no return inside the plan), a room on the house's own comfort figures gets a lowest ceiling of 16.5; at home, or with figures of its own, 21.5. `zone_bands=()` drops the rooms' set-back figures, the house's stay lowered. C3 of the design and the method's own text leave away out, so that a ceiling is right at every later hour. A whole run took 16.5; played on with the person home and the pump at full power, that room stood at 16.7 after six hours, 19.2 without (minimum 19). `rv/bounds_probe.py`, `rv/away_run.py`. Carry: R13-NZONE-ROOM-LAW
2. Stale thermometer: `inputs.read_setpoints` says "answers" for a thermostat whose room temperature is missing, a fault code or three days old. It is then ours and counts for the pump's least flow. C7 asks the opposite for a room without a fresh temperature; the account does not list it. `rv/therm.py`. Carry: R13-NZONE-ROOM-LAW
3. A run that fails every time (a worker that cannot start) takes each cycle's background turn: the price tile got 0 of 48 cycles, against 44 when runs finish, and diagnostics give no reason. `rv/gate_probe.py`. Carry: R13-NZONE-ROOM-LAW

**Answers**
- Nothing is written to a valve, on any path: the plan is read by the next run and by diagnostics only. A room chosen reaches only the background turn (point 3).
- My plant (by the minute, unknown wall mass, lagging heads, COP and losses off; 6 houses, cold spell and sun then frost, figures right and wrong, 24 courses of 4 days): no room spends over 0.9 K h more under its minimum (that one of 395), several far less (137.8 to 5.5). A changed room list reloads the entry, so no old plan is met.
- Null control, rerun: 0 of 50 and 0 of 134 move. Departures in the account: each sound.
- Time: later runs 19 to 61 s here in four houses, in line with the account. With the real worker a live solve asked during a run took 2.3 to 2.5 s against 2.1 warm: it ends the run, the plan is the same.
- Suites at the head: features_plan 762, features_model 1253, physics_metamorphic 50, all pass. Three mutants of mine (half the band off, tomorrow's worth off, no giving way to a live solve) are each caught by a named check or its timeout.
- Docs: a diagnostics key `room_plan` | room_plan, room ceiling, diagnostics | none

**Notes**
- The bound knows neither the floor of the solve nor the dial. With a minimum equal to the target and the 0.8 K forecast margin the solve holds 21.8 and a ceiling may be 21.5; a dial turned to 25 is still ours, at most 23. `Ask` needs a way to say that a person set a room. Carry: R13-NZONE-ACTUATION
- A second pump's small jobs before its solve (away's recovery, the experiment's step) do not end the run: one waited 18 s here, up to the whole run on a Pi. Tiles do the same today. Carry: R13-NZONE-ACTUATION
- 32 rooms stay untimed; a run over the interval ends as `too_slow`, and no plan waits for it. Carry: dismissed: waits for the lead's ruling on a budget row
- Conflicts with main in zone_physics.py, features_model.py and a ledger row; the chain's merge, not judged here. Carry: dismissed: belongs to the solver chain

Not run: a real Pi, cooling, the other whole suites (the account's logs stand), a build of the cures.
