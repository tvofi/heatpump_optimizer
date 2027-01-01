INCOMPLETE

Interim state at 9ab077303b3c4a4d65b30f790e700b61d1b0b491.
1. Fault reproduced with the reviewer's own harness: a store written by the v12.0.0 tree (rate 8 times the default, anchor present, count 0) keeps the wrong rate on v12.0.0 and on the merge base, 15 of 15 buffered houses; on the commit 0 of 15, at the first start and again after a save and a second start. Same store with count 1 keeps its rate everywhere.
6. merge-tree clean against main d555c0ea75b and the four sibling heads.
Open: plan null controls, mutants, scoped gate, body.
