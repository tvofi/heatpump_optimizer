"""Compare two files of spike/null.py: every entity of every house, and what the cycle hands the pump.

command: python3 spike/nullcmp.py BASE.json HEAD.json   -> cells compared, cells that differ, entities added and removed, each difference once
"""
import json
import sys

base, head = json.load(open(sys.argv[1])), json.load(open(sys.argv[2]))
added, gone, moved, same, raised = {}, {}, {}, 0, 0


def walk(cell, where, a, b):
    """Every leaf that differs, by its path; a key on one side only is an addition or a loss."""
    if isinstance(a, dict) and isinstance(b, dict):
        for k in a.keys() | b.keys():
            if k not in a:
                added.setdefault(f"{where}/{k}", set()).add(cell)
            elif k not in b:
                gone.setdefault(f"{where}/{k}", set()).add(cell)
            else:
                walk(cell, f"{where}/{k}", a[k], b[k])
    elif isinstance(a, list) and isinstance(b, list) and len(a) == len(b):
        for i, (x, y) in enumerate(zip(a, b)):
            walk(cell, where if where.count("/") < 2 else f"{where}[{i}]", x, y)
    elif a != b:
        moved.setdefault(where, {})[cell] = (str(a)[:60], str(b)[:60])


cells = sorted(base.keys() & head.keys())
for cell in cells:
    n = len(moved), sum(len(v) for v in moved.values())
    raised += isinstance(base[cell], str)
    walk(cell, "", base[cell], head[cell])
    same += n == (len(moved), sum(len(v) for v in moved.values()))
print(f"cells compared {len(cells)}, without one moved value {same}, raising on both {raised}")
print("added:", {k: len(v) for k, v in added.items()})
print("gone:", {k: len(v) for k, v in gone.items()})
for where, hits in list(moved.items())[:20]:
    print("moved", where, len(hits), list(hits.items())[:2])
