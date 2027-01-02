# State: trial for R13-NZONE-ACTUATION, 2 January 2027

Done; nothing runs. `RESULT.md` is whole, `numbers.txt` holds every table, each script names in its first lines what it needs.

- From the root of the hold ledger's head, `PYTHONPATH=tests/hastub`: `who.py`, `ledger_rooms.py`, `readers.py`.
- From the power loop's prototype, likewise: `loop.py`. From the timed wish's with the thermostat's `prototype.patch`: `wish.py`.
- Beside `spike.py` and `kernel.c` of `design/r13-per-room-r5`, with a folder of weather files (`wx.py` says which): `shadow.py`, `steps.py`, `writes.py`, `flow.py`; `closed_room.py` without weather. `scene.py` alone.
- The thermostat's patch leaves three hunks of `coordinator.py` out on the timed wish's head; `wish.py` uses none of them.
