## Summary

Closes #5805

Home Assistant crashes, or loses power, while the plan holds the pump off. After the start no plan can be made: every
solve fails, the first cycle hangs, or the setup's own read hangs or fails. The pump then stayed off for the 8 hours
measured, in v12.0.0 too. A plan never made has no age, so it was never too old, and the minute tick that hands the
pump back was armed only by a cycle that had finished.

Now a plan that has not landed within the usual limit (three intervals, at least 90 minutes) since one was first asked
for counts as let go, like a stale one. The time is counted from the setup, or from the moment a plan mode is entered,
on a clock that no time change moves. Where the last run left a write owed, the setup arms a minute tick before its
first read. The tick runs the cycle's own hand-back until a cycle has commanded the pump, and then ends; from there the
step tick goes on as before. The pass a stale plan gets runs with it, so a mode select left on hot water only, and the
set-points, come back too.

Only what the program itself switched off is touched: the stored record of owed writes names it. Nothing owed, no tick.

What else changes: after a clean restart with no possible plan, the compressor frequency, the valve and the curve go
back after the same limit. Before, they stayed at the last run's values.

Not closed:

- `ConfigEntryAuthFailed` at the start (a rejected price token): Home Assistant does not try the setup again and the
  tick ends with it, so the pump waits for the new token or a person. By reading, not measured;
- a call to the power switch itself that never returns (ADR-R12-008). After 90 minutes of failed setups the next try
  waits for that call. By reading, not measured;
- Comfort mode with a first cycle that hangs: a fixed mode has no plan that can be overdue.

Carry: R13-SEAM-WRITE-DOOR, the three above.

## Test plan

- `tests/features_actuation.py`, a run that starts on the crashed run's store: with each of the four faults the switch
  is off at 89 minutes and on at 91, in one write. Fails without the change.
- Null controls: a person's off before the crash, or after an unload, stays off for 5 hours and arms no tick; a plan
  solved in time leaves the switch as that plan has it.
- A clock moved three hours either way, and a switch unavailable at the start.
- The count runs on over a setup tried again, and begins again after an unload or on entering a plan mode.
- `tests/structure.py` passes with no raise.

## Release note

If Home Assistant stops without warning while the optimizer holds the heat pump off, and no new plan can be made after
the restart, the heat pump is switched back on after 90 minutes at the default settings. Before, it stayed off.
