INCOMPLETE

Live review of R13-HOT-WATER-STEP, in work, at ec1084575a6. Base of the group 939b6b887c7. Findings as they are sent: FOUND.tsv. Probes: probes/.

Findings so far
- F1 blocking, corrected, closed by my own runs: settle left charges the pump no longer starts. 59 of 1,633 plans at f9d019d902f, 0 of 1,633 at ec1084575a6, no cycle lost.
- F2, F3, F4 notes (harness, docs, comments), corrected, closed.

Runs at ec1084575a6 against 939b6b887c7
- Houses without hot water: 12 of 12 plans the same to the last bit.
- #5333, 40 cells: 5.0823 -> 1.6609 SEK a day given away, charging steps the tank holds its need without 91 -> 0, hot-water bill 173.43 -> 160.93, cells with a miss 7 -> 7.
- 40 houses of the grid of 600: the solve's own objective higher in 0, lower in 17; hot-water cost lower in 17, higher in 0.
- Stages, 485 builds, 248 with a cycle due: no stage leaves a charge the pump would not start, none loses a cycle.
- Four mixed combi tanks for a day and a half in closed loop, other taps than planned: short of the tap's need in its windows 5.28 -> 5.33 K h (one house of four more, +0.19), deepest 6.39 -> 6.39 K, nothing over the limit, the same cycles at the same hours, paid 59.81 -> 59.77 SEK.
- The head's checks on the base's code: 19 fail in the four suites that carry the group's rows, as they should.
- Mutation ledger: 157 rows dropped, for 3 of them the line still stands (optimizer.py, _published_walk); of the 2,128 rows kept in the files the group changed none names a line that is gone.
