# Unfinished: round 3 of design/r13-per-room, stopped by the orchestrator (slot needed for round 12)

This is a snapshot, not a handoff. `design/r13-per-room` is still at eb8931858bf1509b6c889594a3b5fe62d284e74c. Delete this file and `loop-direct-partial.txt` before the handoff.

**Done:** C13 (one physics) and C14 (command shift) in `design.md`; part 1 Shape 1, 3, 5, 7, sibling sites and evidence; part 2 Shape 11 and 12 and evidence; `spike.py` with both changes and the tables `day` and `edge`; `day.txt` complete (42 cells).

**Left:**
1. `python3 spike.py loop direct`, `loop valve`, `edge`: about 65 minutes on 4 cores, not finished. `edge` (limited command scale, pump on its own curve, some rooms controlled) has never run in full.
2. `main`, `plants`, `flow`, `blocks` again with this spike: their tables here are still round 2's, and so is `loop.txt`.
3. In `design.md`, "What the spike shows" still has round 2's table and text, its "never worse than today in any of the 42 cells" included. The rules table's block and band sources point at the old tables.
4. `answers.md` holds the marker `@@RESULT@@` for the measured result.
5. `brief_lint.mjs` has not been run on the note.

**Two-day loop without a tank, as far as it ran**

32 of 42 rows, 128 cells. Worse by more than 1 than the first plan or than today's code:

| row | plant | J first | rule - first | rule - today's code | Kh under |
|---|---|---|---|---|---|
| one room wanted at 17  direct at wanted heat | leaky light | 420.7 | -76.1 | +18.8 | -2.3 |
| one room wanted at 17  direct at wanted water | leaky light | 327.7 | +21.0 | -447.2 | +7.3 |
