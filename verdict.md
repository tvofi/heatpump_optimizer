Fix review: merge 5fb7274c056762f4f5d487efa63cbc50039c9732
pending-ci: gate

Delta review of two commits on 7915e45cc8f6 (merge: `probe/pre-batch-outside-C-7915e45c-local`). They add nine files under tests/mutation_ledger and change nothing else.

## The equivalent row for the shortcut guard of `planned_tank`

The row is right, and so is its reason. With the guard off:

- The guard returns the plan walk's tank only without the part-load derate, so only that case can change.
- A shared tank is then walked again by the same joint walk with `dhw_alone` set. That flag is read in one place, where it picks the compressor's level for the hot water.
- A tank of its own is walked alone, from the same start, plan, draws and air.
- Every reading of the level as a price is behind the derate.

That is reading, and the pin box ended undecided, so I ran it: `planned_tank` as it stands against itself with this guard off, given the plan's published walk, on 606 random plants without the derate (`ev/guardoff.py`). 0 differ, to the bit, in 522 tanks of their own and 84 shared. The same shape and type come back, the start state is not touched, and the tank is a new array each time, so the guard really was off. The plants vary the COP map, outlet limit, charging offset, coil, combi store, second source, room heat and missing humidity.

The guard does save work: without it each published plan is walked once more. That is a cost and not a result, and only the counted calls of tests/stress.py could see it.

## The eight `killed_by` rows

Each names a line that stands in its file at this head, and a script that exists. The kills are the pin runner's and were not repeated.

## Findings

None.

## Still owed before the merge

- tests/stress.py on a cloud box. If it goes red with this guard off, the row becomes a `killed_by` row; the code does not change.
  Carry: dismissed: a condition of the merge, not of the code

## Not run

The mutants behind the eight rows, the mutation table (420 against 420 is the author's count), tests/stress.py, tests/entities.py and the rest of the gate.
