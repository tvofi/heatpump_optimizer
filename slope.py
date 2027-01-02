"""The pull to the target by the product's own function: what a tenth of a degree is worth, before and after one degree more is asked.

  REPO=<tree> STUDY=<study/> python3 slope.py      (no solve)"""
from day import *

name = next(h for h in HOUSES if h.startswith("A "))
HOUSES[name]["price"], HOUSES[name]["wx"] = DAYS["cs"]
LAW.update(law="now", by=0.0)
O, _ = start(name, 0.0)


def pull(target, room, floor=19.0, counted_from=None):
    """SEK a day for a room held at ``room`` through all 96 steps."""
    n = 96
    t, lo, hi = np.full(n, target), np.full(n, floor), np.full(n, 23.0)
    band = np.maximum((t if counted_from is None else np.full(n, counted_from)) - lo, 1.0)
    air = np.full((1, n + 1), room)
    parts = TERMS(O, air, air, air, t, lo, hi, band)
    return float(np.asarray(parts[1]).ravel()[0])


print("what 0.1 K more is worth, SEK a day")
print("room   target 21 | target 22, band from the target (today) | target 22, band from 21")
for room in (19.0, 19.25, 19.5, 19.75, 20.0, 20.25, 20.5, 20.9):
    a = pull(21.0, room) - pull(21.0, room + 0.1)
    b = pull(22.0, room) - pull(22.0, room + 0.1)
    c = pull(22.0, room, counted_from=21.0) - pull(22.0, room + 0.1, counted_from=21.0)
    print(f"{room:5.2f}  {a:6.3f} | {b:6.3f} {'weaker' if b < a else 'stronger'} | {c:6.3f} {'weaker' if c < a else 'stronger'}")
