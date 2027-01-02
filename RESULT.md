INCOMPLETE

Live review of R13-DAY-RECORD, job fix-r13-day-record, design 0fb1b3e8d2, up to d7448ece2bfc45ef5ea595ede5098ce618c60e7e. No `Fix done` stood at 01:39Z, so this is no verdict.
Findings as they were sent: FOUND.tsv. The scripts beside it run from the root of a checkout of the head named, with `PYTHONPATH=tests:tests/hastub:<folder of these files> python3 <script>`
(p4_days.py with HASTUB_TZ=Europe/Stockholm; `python3 mutate.py <checkout> <work folder> [name ...]`).

Findings
- 1, blocking, settled at 49bf37f574: a start or stop still under its 30 s debounce at the cycle's step left the interval's run time out of the record. p1_pending.txt is before, p1_pending_49bf37.txt after: 0 of 1,336 quarters wrong in all 12 cases. Correction to my message of 00:38Z, which said two of three quarters had no run cell: at 30 min 668 of 1,336 had none and 334 a wrong one, at 120 min 1,162 had none and 83 a wrong one. Carry: R13-DAY-RECORD
- 2, two points sent to the lead alone by message, settled at d7448ece2b by my own runs. Carry: R13-DAY-RECORD
- 3, blocking (tests only; the code does right), open, NOT sent to the fixer yet: each of these five one-line changes at d7448ece2b leaves the record's part of tests/features_surface.py green (mutate_d7448e.txt; the unchanged tree is green too). Carry: R13-DAY-RECORD
  - __init__.py:444 without "day_record": no save at an unload, so a reload loses up to six hours; the restart checks call async_flush themselves ("not saved at an unload").
  - day_record.py:83 with `!= NONE` for the lap's comparison: a row of an earlier lap counts as this quarter's; no check drives the ring past its 1,344 quarters ("the lap not looked at").
  - day_record.py:88 with `+ 1`: the oldest row is dropped ("one row too few").
  - day_record.py:269 taken out: the check compares stored(loaded(doc)), and `stored` trims by itself ("old rows read back").
  - day_record.py:343 as `>= SAVE_EVERY` alone: after a clock set back nothing is saved until the clock is six hours past the old save ("a clock set back never saves").

Checked and right at d7448ece2b
- Days of 23 and 25 hours, a restart at midnight of a new month, a restart each third hour, twelve hours missing (stopped, or asleep in one process), cycles of 10, 30, 60 and 120 minutes: p4_days.txt. A killed process costs what came after the last save, six hours at most, as designed.
- Runs: p8_edges.txt, 12,672 quarters of chance changes (on, off, unavailable), none differs from the signal's own edges.
- Fahrenheit, readings 30 hours old, unavailable sensors, and an unloaded coordinator freed with its record: p9_units.txt.
- Mutants: 17 of my 69 run, 9 seen, 8 not. Five of the 8 are finding 3; the other three ("one old row too many", "a closed row written over", "a late read writes over") I read as equivalent or only a guard, for the fixer's table to triage.

Checked at 3ee691acdd only
- Cycles with real solves, no rooms and 32 rooms: kWh and cost in the rows equal the ledger's, run time differs only by finding 1 (p7_cycles.txt).
- Cost, no rooms and 32 rooms (p3_cost.py; figures from my log, the output file was written over by the rerun that did not finish): file 70 to 74 KB, 60 writes in 15 days, 86 to 87 KB in memory, 0.13 to 0.38 ms of CPU a cycle.

Docs: README.md and docs/architecture.md agree with the code at d7448ece2b; nothing owed found.

Left: finding 3; at d7448ece2b the cost in disk, memory and seconds (p3_cost.py did not finish in 150 s there; a save now also copies the ring) and the cycles with real solves (the house with two floors finished at no head); 52 of my 69 mutants; the scoped gate, the fixer's mutation table, pins and closures; all of the above again at the frozen head; not followed: a meter house where an element's partial report counts as a run, and rows written after a clock that ran ahead and then a restart.
