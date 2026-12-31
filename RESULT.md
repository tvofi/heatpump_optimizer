Fix review: merge 546a9c46776cf34aba309ae03cecff7aeef4d5cb

# review-r13-ci-time-1b

Round 2, read as its delta: `f67fb75e00` (the repair) and `546a9c4677` (the join). The three blocks are closed and nothing blocks again, so parts 1c and 5 can open together.

## The three blocks

1. **Signals: closed.** `harness/sig.py`, the predecessor's, on a slow driver that has a child of its own. At the head all six cases leave 0 processes and the parent ends. Null control at `d82171779c`: the three stoppable cases leave 2 of 2, and after one SIGINT the parent still waits.
2. **Mutants: closed, 12 of 12 killed.** `harness/mut2.py` is the predecessor's `mut.py`. Its two mutants of removed lines (group kill, new session) became "drop descendant kill" and "drop own kill"; the unmodified control passes. The two former survivors, the main-process test and `stopped` as a kill, now go red.
3. **`stop=True`: closed.** Deleting either one in `main()` turns the new check red, the first through the null control, the second through the mutant.

## The new kill, attacked

`harness/kill.py` (mine), a failing driver run with the stop:

- Killed at once, nothing left: a child, a grandchild, a child in a session of its own (the old group kill could not reach that one).
- `subprocess.Popen` replaced by a fake, its error swallowed or not, and no `ps` on the path: still reads stopped and killed.
- `harness/probe.py` gives the same 12 lines as at the old head, so the repair adds no false kill.

## Join with main

`git merge-tree` is clean and gives the head's own tree; main is still `718a1296a7`. Join minus main equals the repaired branch's own diff, join minus branch equals main's. Workflow and `prepr.sh` changes are as reviewed before. Four files; no version, production, golden, claim, budget or closure file.

## The body

It says that the median does not move, with the figure and its source, and names the head measured here. The body lint reports 0 errors; the red history was not read here.

## Notes, none blocking

- Note: harness: a process whose parent has already exited is no longer found. The stopped run then waits for it to let go of the pipes (26 s for a 25 s orphan) and still reads killed; past the time limit it would read inconclusive, by the code, never a false kill. My search of the admitted drivers' process starts showed no such orphan.
  Carry: dismissed: no driver does it
- Note: harness: two mutants beyond the twelve live: looking one level deep instead of through all descendants, and dropping the two flushes before the kill. The first can cost time, the second the name of the failing check in the report; neither changes a verdict.
  Carry: dismissed: no verdict changes

## Not done

- `tests/entities.py` whole, the gate and `prepr.sh`: 3501 of 3501 is the builder's figure. The checks above ran cut out of that file.
- The whole-against-stopped pairs, the 4 % and the replay were not run again; the repair does not touch what they measure.
- `slow.py` was not on the predecessor's ref, so I wrote it.
- `tests.yml` still needs @tvofi's review.
