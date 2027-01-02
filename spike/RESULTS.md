# How the figures of `design.md` were made

Nothing here merges. In a clean work tree: `bash spike/join.sh` makes the base and prints `9f4c46e632ed...`, the tree of its `custom_components`; `git apply spike/prototype.patch` on a second copy. The finders' files: `seats/D17-s3` and `seats/D8-s1` of refs/heads/handoff-wip/finder-r13-D17-s3 and -D8-s1, put at `dev/audit/rounds/round13/<dimension>/<seat>/`. Run from a tree's root.

| command | answers |
|---|---|
| `PYTHONPATH=tests/hastub python3 matrix.py OUT i/n ARM`, then `--null A B` or `--wish NULL ARM` | the 36 houses; arms null, stored, up, down, same, room |
| the same with `ROOMS=hard` or `ROOMS=soft` | rooms with even and with uneven radiators; the refused shape without floors |
| `BUDGET=4 ONLY=+source ...` | the houses with a second source, at the product's first budget |
| `PYTHONPATH=tests/hastub python3 rules.py` | the rules on the objects alone: the tables of rooms, ends, echo, valve, presses |
| `PYTHONPATH=tests:tests/hastub python3 events.py [name ...]` | a person's events on a whole entry |
| `PYTHONPATH=tests:tests/hastub python3 inherit.py` | a pause and a hot-water wish as rows beside a room's |
| `PYTHONPATH=tests:tests/hastub python3 download.py` | what the store and the diagnostics download hold of a press |
| `PYTHONPATH=tests/hastub python3 update.py write OUT auto,comfort` on v12.0.0, `read IN OUT2` on both | disks of v12.0.0 |
| `PYTHONPATH=tests:tests/hastub python3 golden_same.py OUT`, `--compare A B` | every golden scenario, whole work |
| `PYTHONPATH=tests/hastub python3 cells.py OUT FIRST 6`, `--compare A B` | the D8 finder's houses, FIRST 0 and 3 |
| `... h_findings.py F7 [--perturb]` of the finder | F7 |
| `tests/structure.py`, `tools/audit/archscore/vector.py .`, `score.py --delta` | budgets, score |

The 18 houses without a second source were run at the whole work (arms up, down, same, room) on the prototype before its last edit, which moved `turn`, `press` and `view` and changed no figure: the events print the same lines on both, and the null and the second source were run on the last form. Figures marked round 1 are of `46aa9b6b19bf`.
The card: `pictures/` and `room_row.mjs` are round 1's, its hunk is in that commit's `prototype.patch`.
