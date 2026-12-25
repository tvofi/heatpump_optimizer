# Unfinished: round 4 of design/r13-per-room, stopped by the orchestrator (slot needed for batch F)

A snapshot, not a handoff. `design/r13-per-room` is still at eb8931858bf1509b6c889594a3b5fe62d284e74c. Delete this file, `loop-6h-partial.txt` and the two `*-without-C15.txt` files before the handoff.

**Done**
- C13 (one physics), C14 (command shift) and the edits of parts 1 and 2 stand as round 3 left them. All 29 code names they cite exist at 4a44a6f34277cbe03b5208247b718418bf136c6e.
- `spike.py` rolls out through `kernel.c` (needs `cc`; `python3 spike.py check` compares it with the numpy version, 2.3e-13 at most). The tables that took over an hour now take minutes. Blocks follow the clock, and a running block's command is a lower bound (C4) when planning is more often than 6 hours.
- Current: `main.txt`, `edge.txt`, `plants.txt`, `flow.txt`, `blocks.txt`, `day.txt` (one-day plans: C15 does not enter them), `cycle.txt`.

**Found: both points cured, a third cause appeared**
- Without C15 (`loop-6h-without-C15.txt`, 252 cells; `edge-6h-without-C15.txt`): the leaky room and the small emitter without a tank, all rooms controlled, are never worse than the first plan or than today's code by more than 1. Eight loop cells and some edge cells still lose; all but one have the pump near full power and a plant 15 % off in loss and mass. The largest against the first plan +58.9 (one room at 17, only that room controlled), against today's code +133 (small emitter behind the valve).
- Tried, and dropped: no ceiling above what the plan's own temperatures need. It changed no losing cell. Planning every hour cures some cells, not all.
- **C15, new, to be written into the note:** both plans of a controlled house carry, per room, the heat the last plan was found to lack: (measured minus predicted temperature at the end of the block) x the room's mass / 6 h, added to the figure in force, as heat in the room's air; taken over a whole block so that a sensor's step does not count; 0 at the start and after a restart, for a paused room, and with a right model. No threshold and no new constant. A house without a controlled room never has it. Trial figures are in `cycle.txt`, columns "learned".
- What is left after it is in `cycle.txt`: the leaky room with only the others controlled, tighter plant, still loses to the first plan and is far better than today's code. Say so in the note.

**Left**
1. `edge.txt` with C15 is complete: 28 rows, 112 cells, none worse than today's code; against the first plan three lose, +17.5 (above), +3.8 and +3.6. `loop-6h-partial.txt` is cut after 8 of 63 rows. To run: `python3 spike.py loop > loop.txt` (about 8 minutes on 4 cores), then loop and edge with `EVERY=2` as `loop-2h.txt` and `edge-2h.txt`. If a cell is worse than today's code by more than 1, name the physical condition that keeps control off there, or say it is open. `cycle.txt` says to expect some: the evening fire found 1 K over, tighter plant, +2.8 to +4.9 of about 76; the small emitter behind the valve +11.4 when planned every 6 hours, -33.5 every hour.
2. `design.md`: add C15; "What the spike shows" still has round 2's text and its "never worse in any of the 42 cells"; the rules table needs a C15 row and its block and band sources checked against the new tables; "Alternatives that lost": the dropped rule above; the matrix row for a wrong model.
3. **C14 counts the closed room twice on a flow setpoint.** `_flow_target` anchors its floor on the measured inlet (`_floor_on_c`), which rises by itself when a room closes. Write it as: command = today's map at (measured inlet minus shift) + shift. At level fraction f that adds f x shift to today's figure once the water has risen, never more; a curve offset reads no inlet and gets the whole shift. Part 2 Shape 11 and its mutations need the same line, and `tests/room_plant.py` a pump that regulates on the return. Not measured in the spike.
4. Part 1: C15 as a pure function in `room_alloc.py`, sums in memory, evidence and mutations (without it; with it in the candidate only). `diagnosis.py` already has predicted against measured for the whole house: say why it is not enough (one figure per house).
5. `answers.md`: `@@RESULT@@`. Then `brief_lint.mjs`, the path scan, one commit on `design/r13-per-room`.

The four owner decisions stay open.
