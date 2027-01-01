Join done: c30f79a4c5020cd7af2eb1f7c7b33f1435351133

Final head: c30f79a4c5020cd7af2eb1f7c7b33f1435351133 on handoff-wip/r13-repairs-joined (origin/main 33fe6194ce merged in). It is 5a84ca0d97c8a9a8ca8dc6d6e253eee7f96f5965 plus one commit of nine mutation ledger rows.
Members: tibber-home 156367a436ca, store-save f18e685fe34e, loop-reading c626824436f5, block-floor c4e55564b1c1. Frequency split (#5209) left out.
No four-less tree is published: the three-repair tree was superseded when block-floor was approved.

Ran by this seat:
- At the final head: mutation_table.py --scope changed --base origin/main --max 0 passes, 0 unpinned.
- At 5a84ca0d: structure.py passes, features_freeze.py --check holds.
- features_surface.py (1482) and features_cycle.py (105) pass with the saver block moved.
- Scoped gate on the first four-repair tree (the tree of 2a48acc7, old block-floor head): entities.py red on the features freeze only, every other script of the run passed; repaired since.
- The full suite at 5a84ca0d was run by the orchestrator, not by this seat.

Not run here: the scoped gate and closure check on the final tree; closures.json was changed only by the members' merges and main.
batch_build.py check refuses all four members (their verdict ref names carry no sha8); the body's member table is written by hand.
Red history of main: not read in this box.
Before the last push the five builder branches' heads were fetched: the four members had not moved.
