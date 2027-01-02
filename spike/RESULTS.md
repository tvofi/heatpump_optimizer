# How the figures of `design.md` were made

Nothing here merges. `prototype.patch` applies to `c4e55564b1c1` merged with main `33fe6194ce` (the base of every comparison).

1. Check out the base, apply `prototype.patch`, copy this folder in. A second tree of the base stands beside it.
2. The finders' files: `seats/D17-s3` and `seats/D8-s1` on refs/heads/handoff-wip/finder-r13-D17-s3 and -D8-s1, put at `dev/audit/rounds/round13/<dimension>/<seat>/`.
3. From the tree's root: `PYTHONPATH=tests/hastub:tests python3 <script>`.

| script | answers |
|---|---|
| `kinds.py [pause] [ends] [room] [hot] [away]` | the three later kinds as rows; the pause against Off; an end in a price outage and under a failing solver; why a wish waits; stored and read back; who is told the mode |
| `outage.py` (both trees) | what the pump is left with when no price covers now, nothing pressed |
| `update.py write OUT` on v12.0.0, `read IN OUT2` on each, `compare A B` | wishes and held values of v12.0.0 on the new record: 3 modes by 5 asks by 2 times away |
| `null.py OUT.json [first] [step]` (both trees), `cmpnull.py A B` | 168 houses, no wish |
| `review/p1.py` | 5, 7: one end for Away and a boost; a price outage (its `s3` calls the old `lapse` and stops) |
| `review/p3.py` | 2: Away in three modes under a failing solver |
| `review/p6.py` | 8: two zone groups under a block |
| `review/p7.py` | 6: back to v12.0.0 and forward |
| `review/p8.py`, `p15.py` | 6: ends nobody can read; a clock behind at the start |
| `review/p9.py` | equal ends, a step of the clock, days of 23 and 25 hours |
| `review/p14.py N 0`, `N 1` | 1: a boost the pump's mode blocks |
| `review/p16.py` | boost and block on one duty |
| `cap.py`, `floors.py`, `record.py` | round 1's, the findings they name |

The solver runs on its least budget in `kinds.py` and `null.py`, on both trees alike. `adapter.py` (as `custom_components/heatpump_optimizer/spike_views.py`) with `tests-adapted.patch` on top of the prototype gives the old names back, so today's tests run on it.
