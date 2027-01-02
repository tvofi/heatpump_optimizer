INCOMPLETE: delta review of R13-SEAM-WRITE-DOOR, 8f403f067946 to 96c6c4320ebd, running; two blocking points stand

## Blocking
1. **Finding 1 is repaired for a signed-in person only; a switch turned by its own button is still overridden.** The cycle repeats a command the switch already shows. Where that repeat raises, `write_door.call` (`already`) answers OWED, no change of state follows to settle it, and the next minute sends it over a change that names no user. `harness/d1.py`, `d2.py`: boost at 59, ON raises and arrives 59 and 61, button off at 62: base off 62 to 91, head **on again at 62, no pause**.
   Carry: R13-SEAM-WRITE-DOOR
2. **New in this delta: a power switch call still under way counts as owed, so the tick sends it again each minute, without a bound** (`off_restore.tell_switch` sets `asked` ahead of the call, `ArbiterState.supply_owed` reads it). `harness/d3.py`, 5 hours, every call hangs from 30: 94 calls, base and 8f403f0679 3; from a boost at 45: 112 to 6. Calls that take 3 minutes, boost at 45, person off at 49: base off 49 to 61, head **on throughout**, a late copy lands over the change.
   Carry: R13-SEAM-WRITE-DOOR
