INCOMPLETE: mutation pins are still being driven; body, title and notes are ready to read.

Joined head measured: 5a84ca0d97c8a9a8ca8dc6d6e253eee7f96f5965 on handoff-wip/r13-repairs-joined (origin/main 33fe6194ce merged in).
Members: tibber-home 156367a436ca, store-save f18e685fe34e, loop-reading c626824436f5, block-floor c4e55564b1c1. Frequency split (#5209) left out.
Three-repair tree (without block-floor), local only and not pushed: superseded by the approved block-floor head.

Ran by this seat:
- structure.py passes, features_freeze.py --check holds at 5a84ca0d.
- features_surface.py (1482) and features_cycle.py (105) pass with the saver block moved.
- Scoped gate on the first four-repair tree (the same tree as 2a48acc7, old block-floor head): entities.py red on the features freeze only, every other script of the run passed; repaired since.
- The full suite at 5a84ca0d was run by the orchestrator, not by this seat.

Open: mutation_table.py --max 0 names 9 unpinned sites at 5a84ca0d (price_model.py, tank_memory.py); --pin-killed is running.
batch_build.py check refuses all four members (verdict ref names carry no sha8); the body's table is written by hand.
Red history of main: not read in this box.
