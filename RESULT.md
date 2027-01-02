INCOMPLETE: delta review of R13-SEAM-WRITE-DOOR, 8f403f067946 to 96c6c4320ebd, running; one blocking point stands

## Blocking
1. **Finding 1 is repaired for a signed-in person only; a switch turned by its own button is still overridden.** The cycle repeats a command the switch already shows. Where that repeat raises, `write_door.call` (`already`) answers OWED, no change of state follows to settle it, and the next minute sends it over a change that names no user. `harness/d1.py`, `d2.py`: boost at 59, ON raises and arrives 59 and 61, button off at 62: base off 62 to 91, head **on again at 62, no pause**.
   Repair tried: `off_restore.tell_switch`: `if await write is not Sent.OWED or switch_reads(hass, entity_id) is on:`.
   Carry: R13-SEAM-WRITE-DOOR
