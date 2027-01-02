# How the figures of `design.md` were made

Nothing here merges. In a clean work tree: `bash spike/join.sh` makes the base and prints `9f4c46e632ed...`, the tree of its `custom_components`; `git apply spike/prototype.patch` on a second copy. The finders' files: `seats/D17-s3` and `seats/D8-s1` of refs/heads/handoff-wip/finder-r13-D17-s3 and -D8-s1, put at `dev/audit/rounds/round13/<dimension>/<seat>/`. Run from a tree's root.

| command | answers |
|---|---|
| `PYTHONPATH=tests/hastub python3 matrix.py OUT i/n ARM`, then `--null A B` or `--wish NULL ARM` | the 36 houses; arms null, stored, up, down, same, room |
| the same with `ROOMS=hard` or `ROOMS=soft` | rooms with even and with uneven radiators; the refused shape without floors |
| `BUDGET=4 ONLY=+source ...` | the houses with a second source, at the product's first budget |
| `PYTHONPATH=tests/hastub python3 rules.py` | the rules on the objects alone: the tables of rooms, ends, echo, valve, presses |
| `PYTHONPATH=tests/hastub python3 bound.py OUT i/n 60 [nobound]`, `bound_sum.py NAME=OUT,...` | 60 uneven houses drawn at random, with the bound and without |
| `PYTHONPATH=tests:tests/hastub python3 events.py [name ...]` | a person's events on a whole entry |
| `PYTHONPATH=tests:tests/hastub python3 inherit.py` | a pause and a hot-water wish as rows beside a room's |
| `PYTHONPATH=tests:tests/hastub python3 download.py` | what the store and the diagnostics download hold of a press |
| `PYTHONPATH=tests/hastub python3 update.py write OUT auto,comfort` on v12.0.0, `read IN OUT2` on both | disks of v12.0.0 |
| `PYTHONPATH=tests:tests/hastub python3 golden_same.py OUT`, `--compare A B` | every golden scenario, whole work |
| `PYTHONPATH=tests/hastub python3 cells.py OUT FIRST 6`, `--compare A B` | the D8 finder's houses, FIRST 0 and 3 |
| `... h_findings.py F7 [--perturb]` of the finder | F7 |
| `tests/structure.py`, `tools/audit/archscore/vector.py .`, `score.py --delta` | budgets, score |

Round 3, all on the last form of the prototype: the 36 houses in every arm, `bound.py`, `events.py`, `rules.py`, `inherit.py`, F7, budgets, score. Not run again since round 2 (`5c97037d8dc6`): `golden_same.py`, `cells.py`, `update.py`, `ROOMS=soft`, `BUDGET=4`. Figures marked round 1 are of `46aa9b6b19bf`.
In `measured/matrix.txt` "over" counts each room's hours over its own warmest, and "stop" is the sentence of the answer. In `measured/bound.txt` "0.5 K under steady" and the steady line are the two refused forms, which the patch does not hold.
The card: `python3 payload.py PLAN.json` (PYTHONPATH as for `events.py`), then `node room_row.mjs <the patched card.js> PLAN.json pictures en de`. The plan is a real solve of the rig; the answers in the twelve states are written by hand in the shape of `thermostat.view`.
