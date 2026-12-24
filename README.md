# Seat S2, convergence and the objective: stage 1 (method and controls)

Scripts in `scripts/`, their printed results in `out/`. Run: `python3 scripts/<x>.py EVIDENCE_DIR PIN_TREE`, evidence at `a8b005fd`. The held-out rows were not sought or read.

- `predict.py`: does an arm at a round opening predict fixes in that round beyond size and earlier change. Null: arm shuffled inside size deciles.
- `cleaned.py`: were cleaned places better later than changed places that were not cleaned. Null: label shuffled.
- `process.py`: red runs, conflicts, review rounds and follow-on fixes of merges by the arms they touch. Null: exposure shuffled.
- Still to come: forms, replay of rounds 10 to 12, the table.
