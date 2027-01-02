INCOMPLETE
# Trial for R13-NZONE-ACTUATION: what the builder can start from (so far)

Heads: design `r13-per-room-r5` 50a1936267; door e36625c888; hold ledger 01e5fb1701; timed wish bccde33e90; thermostat 112e855c47.

- C5/C6 as written do not fit the door. Turned back at the wheel to the value found: C6 writes over it for 599 min, the door's record 0. A window rule's half hour is a person's change for 600 min under C6, 30 under the door. `who.py`.
- Neither knows a thermostat's rounding or its own limit: 16 h a day taken for a person's. One rule ends it (`door+R1`).
- The hold ledger has no place for a key made at run time: a stale plan and cooling give back 0 of 20 rooms, a deleted room stays at ours. One row for the family gives back all. `ledger_rooms.py`.
- A lift sent at once meets a scene: 3 to 11 of 20 persons' changes are written over; 0 when it waits 10 s after the last change. `scene.py`.

Running: commands a day, seven of ten days, one wish a room.
