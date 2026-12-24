Fix review: merge 7c4039cbaa55c91e9ffc2e07dc8c07d55fd95667

pending-ci: gate

Delta review of 1d8f7cf7..7c4039cb, the mutation pins of #4871. The verdict at 1d8f7cf7 (`probe/pre-4871-1d8f7cf7-local`) stands for everything unchanged.

**Not to be signed at this head.** Two things are owed first, and both move the head: the crossed starts below, and the merge with #4908's line.

## The delta

- One commit, eleven new files under `tests/mutation_ledger/killed_by/optimizer.py/`, nothing else (`ev/delta.txt`).
- Each row's line occurs once in `optimizer.py`, in the function the row names, and hashes to the row's anchor (`ev/rows.txt`, 11 of 11).
- The eleven rows cover twelve sites: the batch comfort breach line holds two clamps under one anchor, and its row says each was killed.
- The seat measured all twelve killed, no survivor. I did not re-run a mutant; the rows and the seat's log are what I read.

## The control of the changed plans

Real objective, one BLAS thread, measured by the seat, not by me. A is main 9f4fa043, B is 1d8f7cf7:

| Scenario | Kernel | A's plan | B's plan |
|---|---|---|---|
| capacity_tariff | SkylakeX | 72.976330 | 72.637198 |
| valve_storage_small_tank | SkylakeX | 77.910251 | 78.002736 |
| capacity_tariff | Haswell | 72.976330 | 72.976330 |
| valve_storage_small_tank | Haswell | 78.010759 | 78.010759 |

The first half holds: B's dearer small-tank plan is still 0.008023 under what either tree ships under Haswell. That margin is narrow, so the second half decides: started from A's plan, B's solver must stay at the cheaper plan. That run is not in yet. If B leaves the cheaper plan from there, this goes back to the fixer.

## Not run

- Every suite and every mutant at this head. pending-ci: gate

## Findings

- Note: the crossed-start result is owed before a signature. Carry: #4871
- Note: this head conflicts with main 29be5a78, 0437a8e4 and 1a9285d3 in `optimizer.py`; its seat merges after the crossed starts, and I read that merge. Carry: #4871
