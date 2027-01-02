## Summary

A pump the plan had switched off stayed off for as long as one call in an update cycle did not return. Home Assistant
sets no time limit on a service call and starts no refresh before the last one ended, and the hand-back of a stale plan
ran from the cycle only. The step tick now runs that same hand-back each minute, only while a cycle is in flight. It
also lands an Off that waits behind a hung call on another output.

The hand-back now reads the fault alarm itself. With pump duty off only the cycle read it, so behind a hung cycle the
tick would have started a pump whose alarm had come on, and left one off whose alarm had cleared.

What changes in a house where nothing hangs: a cycle still running as the plan passes its age limit is handed back by
the tick. With 30-minute solves, the second timing out, the pump gets one extra start, 08:02 to 08:31 on the fixture
house. A single 65-minute solve gives 08:02 to 08:12. Each such run keeps the 10-minute minimum. A pause before it can
be shorter than the 10-minute minimum: a restore passes the supply gate by design. With duty off and solves that fail, a
fault alarm now holds the hand-back, and the alarm's end releases it, where the cycle went by its last answer.

Not closed:

- a call to the power switch itself that never returns: a restore waits for it (ADR-R12-008). Off now answers there with
  the pump still off, and a switch-off that lands late is followed by a switch-on within the minute;
- heating and hot water both blocked in Comfort mode while a cycle hangs;
- a crash with the pump off, followed by a first cycle that hangs or by solves that all fail;
- nothing tells the person that a cycle hangs, and `plan_stale` stays false meanwhile.

Carry: R13-SEAM-WRITE-DOOR, the minimum pause, the switch's own call, the Comfort block, the crash, and an output
whose restore failed in the minute the switch's succeeded.
Carry: R13-MESSAGE-PATH, the message that a call has not returned.

## Test plan

- `tests/features_cycle.py`: a cycle whose reads never return, on a stale plan, is handed back by the next tick (supply
  on, frequency and valve to their readings before the optimizer); an Off behind a hung displace command lands. Both
  fail without the change.
- Null control: with a fresh plan, or with no cycle in flight, the same tick writes neither supply nor frequency.
- Duty off, behind a hung cycle: an alarm on for 42 minutes starts no pump and writes neither number; one on for 5
  minutes does not hold (null control); one that cleared lets all three go back. The frequency owed on an on/off
  compressor waits for the same alarm on a fresh plan. Each fails without the alarm read.
- A hand-back that raises leaves the tick's own step write in place. Fails without the fence.
- `tests/structure.py` passes with no raise.

## Release note

If a weather service, a device or a script behind the integration stops answering, the heat pump is switched back on
when the plan has become too old. Before, it could stay off until Off was pressed or Home Assistant was restarted.
With a fault alarm configured, it is not switched back on while the alarm is on, and it is once the alarm clears.
