# STATE: design of R13-SAFE-STOP (name: safe-stop)

Written 2027-01-02T00:05Z. Nothing is measured yet: reading only.

Bases: hold ledger `2bf75229e69086db37af5686885a1e15836079ac` (built on the write door `9ee7ed67e60b`), plan `c789cdac7bd3`. Newer heads to read: ledger `09b6786556c7`, door `ad56d666dcfd`.

What the code says at that base:
1. Only an orderly stop gives a switched-off pump back (`off_restore.async_let_go`). After a crash, a power cut or a lost network it stays off until Home Assistant runs again.
2. An off order that stands is sent again by the cycle only (30 minutes), never by the minute tick (`pump_arbiter._supply_half`).
3. `off_restore.async_arm` lets an off through to a switch a person turned off ("written, never claimed"). On a timed relay that order would end the person's off.
4. A timed power switch alone does not bring heat back where the mode select or the water set-point is driven too: either may stand at its idle value.

Shape being tried: one option beside the switch (minutes until it turns on by itself), a renewal of a standing off that is ours, at a third of that time, and a check row per driven device.

Next: read the newer ledger head, a prototype with a simulated timed relay, the null control, the makers' documents, the note.
