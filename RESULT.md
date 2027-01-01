INCOMPLETE

Interim state at 9ab077303b3c4a4d65b30f790e700b61d1b0b491.
1. Fault reproduced with the reviewer's own harness (a store written by the v12.0.0 tree): 15 of 15 buffered houses wrong on the merge base, 0 of 15 on the commit, at the first start and after a save and a second start; count 1 keeps its rate.
3. Plans: houses the fault never touched differ by 0 in every plan array (one and two zones, one and two stores, combi, with and without the valve); a repaired house plans exactly as one that never had the fault.
5. Every mutant of the new tests red, the eight pinned sites included. structure.py passes. Golden drift none.
6. merge-tree clean against main d555c0ea75b and the four sibling heads.
Open: the rest of the scoped gate.
