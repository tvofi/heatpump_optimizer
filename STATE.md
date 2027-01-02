# State: design review of R13-HOT-WATER-WISH

Done. Verdict in RESULT.md: revise, `class-open`, six points, one `decision: orchestrator`. Note reviewed: `f43e4d25e1d99346afecd8bea81c20ce85e118b1`.

To run again, from a tree's root with `PYTHONPATH=tests:tests/hastub` and one thread per process (`OMP_NUM_THREADS=1`):

- `rev.py met` (the table), `rev.py null` (base against prototype), `rev.py pin` (point 4).
- `roll.py own200,ext_heat_cold` (point 1, solved every quarter).
- `two.py` (two-zone houses moved by a hair).
- `cyc.py block | full | two | restart | away | nosensor | modes | unmet | limit | null` with `SPIKE=<the note's spike folder>` (points 2, 3, 5 and what a person sees).

Trees: the note's base `869c7fca3aa2` with and without `spike/prototype.patch`; `ec1084575a49` with the patch's planner part.

Next: the designer revises the note; the next review reads the six points and the changed lines only.
