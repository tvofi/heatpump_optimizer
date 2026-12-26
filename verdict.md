Fix review: merge bf4db539b6a5db7b4ae60ccb850a41a5bce5fd7b
pending-ci: gate

Round 1. Reviewed: `git diff 7d02d97e bf4db539`, six files, tool and test only.

**The faster score gives the same values in everything measured here.** The box run of all 222 cases is still owed: at 04:14 UTC `ciproxy/archtime-7d02d97e-bf4db539` read `VERDICT: INCOMPLETE`. In it `tests/arch_score.py` had passed at this head (rc 0, 988 s); the old and new vectors and their comparison had not run. A difference there voids this verdict.

## What was measured

Instruments are the reviewer's own, not the finder's: the group has no finder harness. They ran on a 4-core Linux box, two processes per side at once.

| check | result |
|---|---|
| every key of `vector.measure`, old against new, 68 measurements over 49 trees (the pin and every fifth planted or red-team case), many in one process | 68 of 68 equal, no error key; 31 distinct vectors, so the cases do differ |
| of these, eight counters switched off in turn (C1, C3, C14, C15, C23, C26, C27, C29) on two trees, in the same process as the rest | equal |
| the pin again as the last measurement of each process | equal |
| shared trees after a whole process, against a fresh parse: dump with positions, and the attributes of every node | 0 of 152 and 0 of 154 changed |
| small trees where a module's text stays and another module's type label changes, or a counter is switched off | new equals old in all six |
| processor time per tree on this box, first / median after it | old 24.3 s / 25.0 s, new 15.9 s / 12.4 s |

- **Mutation proof, re-run.** Each of the body's three mutants fails its named check: path not in the key ("one module in two trees is parsed once ..."), text not in the key ("a tree measured after others ..."), store never starting anew ("and so it does when the store ... is full"). My mutant that reverses lists in the flat children fails three checks. Without a mutant all eight pass.
- **Null control, re-run:** `flat_walk` and `remembered_trees` pass at the head.
- **Soundness, read.** What is remembered is keyed by the id of a node that the store itself keeps alive, and both are emptied together, so an id cannot come to mean another node. Trees are only edited as deep copies or re-parsed text. The clone windows depend on other modules through the import map, and that map is in their key.
- **The skipped scan** (`unloaded_package_imports`) feeds one row of `structure.py` that `structure_rows` does not return. `tests/structure.py` is unchanged and still counts it.
- **Other users.** `tests/ci_ratchet.py` imports `vector` in its own process and so gets the flat children. `ast.walk` was already replaced there; both give the same nodes in the same order.

## tvofi's orders of 25 December

- **Combination matrix, no set-up worse:** not reached. No file under `custom_components/` changes, so no plan, input or screen of any install does.
- **Simple and general:** no branch for one case. One constant is added, `MAX_PARSED = 200`: it bounds memory, and without it the store grows with each case. It changes no value: the check with a store of three modules shows that.
- **No gaming of an instrument:** no expected value, budget, ledger, golden or claim file, `VERSION` or notes file is in the diff. The head merges with main without a conflict.

## Notes

- Note: mutation-gap: three parts of the store's keys have no quick check. The body says the key holds everything else a result depends on. That is true, but removing the import map or the C26 switch from the window key, or the C23 switch from the shape key, leaves `flat_walk`, `remembered_trees` and `counter_switches` green, while my small trees then read wrongly. I did not run the whole script on these mutants. Fix: in `remembered_trees`, add a tree whose `labels.py` alone changes (`from typing import cast as as_`, then a real function `as_`) beside a user of `as_`, and measure one tree with C26 and then C23 switched off. It takes seconds.
  Carry: dismissed: a test gap on correct code; add it when this store is next touched
- Note: figure: the body's memory gain is that of a process with two trees (468 to 222 MB). After 34 trees my processes peaked at 605 and 606 MB on the old side and 572 and 537 MB on the new, because the store fills. The time gain holds; do not plan a smaller runner on the memory figure.
  Carry: dismissed: a figure in the body, no code depends on it
- Note: owed: read the box's comparison of all 222 vectors before the merge.
  Carry: dismissed: merge precondition stated above, no later stage

## Not done

`tests/arch_score.py` and `arch_score_head.py` were not run whole here; the first passed in the box, the second had not run there. No pull request exists, so there are no checks to read, and the red history was not read.
