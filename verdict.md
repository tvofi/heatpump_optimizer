Fix review: merge 51500314436bbc109db1f87041488f0e8bdfe013
pending-ci: gate

The change from b938b862 (verdict: `probe/pre-batch-tools-b938b862-local`) to this head: one commit, three lines in three files. The earlier verdicts stand for the rest. The head merges with main 659aa761 without a conflict.

## The entry in ROUND_RECORDS

`tools/audit/seat/roster_lib.py` now lists `("tools/ci/shards.py", "READERS")`. It is a record in the check's own sense, not a fault passed by.

- What the check is for: a default that names a round, so that a tool reads that round forever. `READERS` chooses nothing. Only the census in the same file's self-test reads it, and "round4" stands there because the file `governance_cost.py` lies in round 4's directory.
- It cannot go stale unseen. The census compares the table with the tree both ways: with the path changed to one that does not exist, it is red and names both the missing file and the dead entry.
- The list already holds the same kind: `("tools/policy/agreement_py.py", "SEARCH")`, paths of round 4's and 6's libraries.
- A derived value would not do. The census already derives the file list from the tree; the table is the typed answer it is compared with, a kind for each file. Derived paths would leave nothing to compare.
- Its reach: the entry lets every path in `READERS` name a round, not this one alone. The census holds each of them to a file that exists and names the fast job.
- It is needed and it is enough: without it the check refuses `shards.py:86` alone; with it nothing in `tools/` is refused.

## The other two lines

- `batch_build.py:550`: `--no-renames`. The rename check in `tests/closure.py` refused this one line before and refuses none now. The command lists files in conflict, and the flag does not change which.
- `selftest_wiring.py`: the check that closes the note of the last verdict. With `hands_over()` skipping every word, it alone goes red. 51 checks pass at the head.

## What the reviewer ran at this head

`batch_build_selftest.py` whole, 141 checks, 0 failed: no box had run it, so that point is closed. `roster_lib.py --self-test`, 135, 0 failed. `shards.py --self-test`, 28, 0 failed. `selftest_wiring.py --self-test`, 51, 0 failed.

## Findings

None.

## Still owed before the merge

- CodeQL at this head, with the alert on `selftest_wiring.py` gone. The pull request still stood at ac80e01d.
- The self-test steps the last two commits reach, listed in `ev/owed-steps.txt`. The governance run at this head selects them by the same tool.
- Two steps no box has run: "Refuse a self-test read set the committed table misses" and "Refuse a detached self-test whose status no step read". `r12_refusal_reach.py` in full as root on Linux.
- The closures recording. The 11092 inert reads from 99585f95 stay open until it is green.
  Carry: R12-CLASS-CLOSE-GOV

## Owner approval

The three policy changes the body lists, and the code-owned workflow and `tools/ci/` files, need the owner's approving review at this head.
Carry: dismissed: a condition of the merge, not of the code
