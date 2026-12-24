Probes of R12-MOVE-M5-CARD-SPLIT parts 2 to 4. Evidence, not for the tree.

- `proto/gestures.mjs <base card> <part card> <payload.json> [--shards=2] [--every=N] [--views=a,b]`, run from a checkout of the head (or `HPO_REPO=<checkout>`): the design's gesture check, widened by notes N2 and N3.
- `proto/cells_matrix.mjs <base card> <part card> <payload.json>`, copied to `proto/` of a checkout: the design's render matrix. With `PLANT_CELLS=<output of python3 tests/plant_cells.py>` it draws every install of that census instead.

The payload is what `HPO_PLANDATA=<file> PYTHONPATH=tests/hastub python3 tests/plan_view.py` writes.
