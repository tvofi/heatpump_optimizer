# State of R13-SEAM-ENTITIES, 2 January 01:50Z

Head e745b7323d28d1654268227d57e6256147fc204b, two commits on main 33fe6194ce, the coordinator's alone and last. Nothing in main moved since; no measurement needs a repeat for it.

Done: all nine findings; the live review's eleven notes; harnesses at the head; null control; architecture score dS +0.0000 NULL; size limits, four lower, none raised; mutation proof, eleven breaks, all caught.

Left: the pins of 56 new sites. `PYTHONPATH=tests python3 tests/mutation_table.py --scope changed --pin-killed --jobs 4`, then the same with `--max 0`. Under this machine's load the run takes more than an hour; it writes nothing until its end.

Replay's `cycle_cost` was over its limit for two fixtures, with four jobs beside it. Main was over the same limit for synthetic-dhw-only in the same minutes (cpu 3.02, limit 2.708). Read it once on a quiet machine.
