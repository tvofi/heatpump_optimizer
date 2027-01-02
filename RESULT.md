INCOMPLETE: one reading (one judgement of missed hot water) is out. Design note: 441ad5b35802e3cb24d5309aab86d9a4771bbdcf on design/r13-seam-objective

Measured on 7638c5c4005 (R13-SEAM-SOLVE-RECORD's work in progress) against the prototype in the note's harness folder. Rows: rows/. Finders' harnesses at both ends: finders/ (none = before, the other name = the prototype's part).

What the note decides, by the live review's points:
- The replanned loop has a null: each house from starts 0.005 K apart. It refuses peak smoothing (+4.6 +- 1.0 SEK a day dearer) and shows no gain for the second descent (+0.3 +- 0.3, +0.6 +- 1.4), so both are out of the design.
- The pinned day (112.82 to 115.54): cause read (the moved starts take the work meter's descents from the start that led there) and solved in the prototype (112.42); the change itself is dropped with the second descent.
- F1 one rule for the descents: measured, 61 better and 73 worse, refused. F4, F9 fall with it and with smoothing. F3a, F6: commits 4 and 3. F5: one guess and one money reference, because one walk for both moved 38 plans, 20 of them worse. F8: #4932 stays open.
- Money review: REFERENCE_BASIS 7 to 8 with commit 4, one step a release.
- tvofi's yes on day warmth: commit 2, null and every kind of day and group read.

Decided in the owner's place, by the standing rulings:
- #5086, #5088, #5328, #5329, #5331 and #5332 stay open with their measurement: no gain that can be told from noise, or some kind of house worse off.
- The day temperature pulls at weekends and for each zone group's own day temperature too; night, away and holiday keep today's pull.
- The reference house obeys its pump's own limit alone, as today. Limits from outside are R13-CAPS-AND-FLOORS'.
- On a day of hourly prices a house run by the reference can read up to 6.03 SEK from 0 (5.65 before), three kinds further than before; on a flat day it is exact. Accepted: the rest is the hour the heat was bought in.

Not run here, the fixer's: tests/structure.py and tools/audit/archscore/ at both ends, the full suite, tests/work_budgets.json on the built code.
