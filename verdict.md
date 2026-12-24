Fix review: merge 274e7467c4f6aadbfc99977efcae0aebb680da4c

pending-ci: gate

Part P2 of R12-MOVE-M2-SOLVE-PIPELINE (D3-s1-02), read against the design approved at 4c03bf2c1a4d. Tests only: against its base, the stack 740a5e5f5e57, the head adds three checks to `tests/features_cycle.py` and two mutation pins, and no other byte. The merge that brought the stack in was resolved by hand, and every resolution is the stack's own text, which that comparison shows.

## The pins

The guard is applied at one place in the package, `_solve_record` in `coordinator.py`; every other use of the fuse is a sensor or the monthly advice. `tests/features_cycle.py`, run by me on the head and on two mutants of my own:

| | house 8 kW | house 2 kW | guard off, 8 kW |
|---|---|---|---|
| head, 17 of 17 pass | 0.0 | 3.06 | none |
| the clamp taken off | **-2.94, red** | 3.06 | none |
| the guard's switch ignored | 0.0 | 3.06 | **0.0, red** |

A guard taken out altogether gives no ceiling, which the first two checks refuse (read). The third row of the design's table, the house load dropped, is the body's reading; the 3.06 check is the one that holds it.

The checks drive the real `_solve_record` of a coordinator built by the shared fixture, and repeat no production formula.

## Merging

The head was built on fb6a588c058e and then took 740a5e5f5e57 in. It merges without a conflict with main 5d92b1e54c, with batch A (324ee832aae8) and with batch B (f563ce82d077); on batch B, which already holds that stack, it adds its three files and nothing else, and both pinned lines stand there unchanged.

## Notes

- Note: P3 moves the ceiling out of `_solve_record`, and the two pins and the checks move with it. Carry: dismissed: a condition the design verdict sets on P3 (item 7)
- Note: the body says the sentence behind its `tests/doc_claims.py` red stands on main. Main has a shorter form of it; the long one came with #4909's old head ab8f1d38, which this head holds. #4909's later head 30cde02f shortens it, and both batches hold that. Carry: dismissed: paperwork, gone once the batch is under this branch
- Note: not run by me: every other suite, the mutation table and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
