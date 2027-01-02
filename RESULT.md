Fix review: request-changes 38aef962d3ec9cbeb0fd7a74ff1e2c80a746fc0e

# The minute tick's hand-back behind a hung cycle: one blocking finding, a one-line repair measured

Round 1. Measured at 38aef962d3ec against c30f79a4c502. Times are the house's: the fixture plan heats to 06:30, is off
to 09:00, then on and off by the hour. Harness: `rig.py` and `s1.py`, `s2.py`, `s3.py`, `s5.py`, `s6.py`, `s7.py` here, the reviewer's own. State changes
are stamped and heard, the next cycle is due one interval after the last one ended, calls and solves take minutes. The
builder's `hung_cycle.py` was run at both ends too; its fail-at-once arms are identical.

## Blocking: the tick asks a fault latch that nothing moves while the cycle hangs

`_async_hand_back` asks `fault_hold.held`, the latch "as last moved, with no read". With pump duty off, the cycle that
hangs is what moves it. Houses: a fault alarm configured and duty off, with a power switch alone and with every output.

| house (duty off) | base | head | with the line below |
|---|---|---|---|
| alarm on from 07:20, weather request hangs from 07:01 | off | **on at 08:02**, the alarm 42 minutes old | off |
| alarm 06:32 to 08:50, weather request hangs from 07:31 | off | **off to the run's end at 15:01**, 6 h 11 min after the alarm cleared | on at 08:50 |
| control: alarm 06:32 to 07:40, hang from 07:31 | off | on at 08:32 | on at 08:32 |
| control: alarm from 06:32, never cleared, hang from 07:31 | off | off | off |

- Row 1: the tick starts a pump in a fault stop. `docs/configuration.md` says "A stale plan hands nothing back while
  the hold lasts". The unrepaired tree does not start this house.
- Row 2: the claimed fault is still there: one call that never returns, and the pump stays off.
- Under duty Control the arbiter's own minute pass moves the latch: row 1 stays off there.

Repair tried in a scratch tree, in `_async_hand_back`:
`stale and not fault_hold.consult(coord.entry, coord.arbiter_inputs())` for `stale and not fault_hold.held(coord.entry)`.
With it the last column holds, `tests/features_cycle.py` passes 108 of 108, `tests/structure.py` reports no violation,
and every no-fault and fail-at-once arm of `s1.py` is unchanged. It also closes the same gap with no hang: where every
solve fails from 07:31 and the alarm clears at 08:50, the pump stays off on both trees and is on at 09:01 with the line.

Owed with it: a check for row 1 and one for row 2. The next round is that delta alone.

## What held

- **The fault.** Duty off and Control: price, weather, solve: on at 08:02. Saves, MQTT: 08:32 or 08:33. Mode call
  (Control): 10:32. On c30f79a4c502 the pump is off to the end in each.
- **Null.** No fault, and ten calls failing at once (price, weather, solve, all saves, accuracy save, MQTT, mode, valve,
  frequency, switch), duty off and Control: 22 arms, the whole command log identical. Also identical: every solve 30
  minutes long and none failing.
- **Mutants** against `tests/features_cycle.py`: no in-flight test, no hand-back call, no wiring, no tick call, the call
  moved behind the lock: each fails a named check. Two survive: without `not coord._entry_released`, and without the
  `_best_effort_cycle_step` wrapper. Neither changes a command I could find.
- **Two writers.** The call returning at 09:20 (weather, solve, MQTT, save, switch): the plan is followed from there and
  the pump's run is not broken. The mode goes to the baseline's at the hand-back and to the step's at the next cycle.
  A switch that takes 3 minutes, its weather request returning as the plan turns stale: same commands on both trees.
- **Who stays off.** A person's or an automation's switch-off at 07:10 or 07:15 is left alone. Off hands the switch back
  once, and a person's switch-off after it stands. Cooling mode, a full block, a disinfection switch on: a pump the plan
  had off is handed back, as the cycle does on both trees when solves fail. The peak guard never writes the power switch (by reading).
- **Clock.** Back an hour at 07:10: handed back an hour later. On an hour: handed back at once. Age is counted in UTC.
- **Reload.** With a hung weather request the unload ends at once, pump on. With a hung MQTT or switch call it waits, on
  both trees.
- **Controls.** Switch, climate, input boolean: same minute. No power switch: valve, frequency and displace go back. Two
  zones, zone groups, two tanks, one combined store, second heat source: same minutes. The rig's plan is given, so these
  show that the hand-back reads no topology, not that each house's plan was solved.
- Merges cleanly into main. VERSION, manifest version, notes and golden files untouched.

## Notes, none blocks

1. Note: body: a house with no hang is not always unchanged. A solve in flight as the plan passes 90 minutes now gets the
   hand-back. Solves of 30 minutes, the second timing out: on 08:02 to 08:31, one extra start. Two cycles failed at once,
   the next solve 5 minutes long: on 07:32 to 07:42. One solve of 65 minutes: on 08:02 to 08:12. This is the 90-minute
   rule, and each run keeps the 10-minute minimum; the body should say it.
2. Note: minimum pause: a plan step that turns off at 08:00 with the plan stale at 08:02 gives off 08:00, on 08:02: a
   pause of 2 minutes where the supply gate keeps 10. A restore passes that gate by design, once per hang.
   Carry: r13-write-door.
3. Note: the switch's own call hanging: open, as the body says. Three answers change. A switch-off that lands late, at
   09:20, is followed by a switch-on in the same minute (before: 30 minutes off). Off now answers with the pump still off
   (before: no answer). Home Assistant's stop no longer waits its 10 s for the switch, and by reading logs no "Gave up
   switching", since the waiting tick holds the key. Carry: r13-write-door.
4. Note: Comfort with heating and hot water both blocked: open, as the body says. Carry: r13-write-door.
5. Note: no message to the person, `plan_stale` stays false: absent from the body. Carry: r13-message-path.
6. Note: after a crash with the pump off, a first cycle that hangs, or every solve failing with no hang, leaves it off for
   the 8 hours measured, on both trees: a plan never solved has no age. Absent from the body. Carry: r13-write-door.
7. Note: the switch's hand-back ends the minute tick. An output whose restore failed in that minute waits for the cycle's
   end (by reading). Carry: r13-write-door.
8. Note: `off_restore`'s text still says the restores run "from every cycle" and "once per cycle", and `supply_tick`'s
   does not name the hand-back. To be corrected with the repair.
9. Note: the body has no `Carry:` line. The ones above are proposed; none is landed in a group's brief.

Not done: the gate, which the builder runs. No Home Assistant process was used, only the test doubles.
