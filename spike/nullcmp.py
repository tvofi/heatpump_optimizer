"""Compare two files of spike/null.py: every entity of every house, and what the cycle hands the pump.

command: python3 spike/nullcmp.py BASE.json HEAD.json [BASE2.json HEAD2.json ...]
prints the cells compared, the cells without one moved value, entities and keys added and gone, and each moved value once
"""
import json
import sys

added, gone, moved, same, total = {}, {}, {}, 0, 0


def keyed(rows):
    """A list of entity rows by platform and name, so an entity more shifts nobody; any other list as it is."""
    if isinstance(rows, list) and rows and all(isinstance(r, dict) and "platform" in r for r in rows):
        return {f"{r['platform']}.{r.get('unique') or r.get('tkey')}": r for r in rows}
    return rows


def walk(cell, where, a, b):
    a, b = keyed(a), keyed(b)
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
            walk(cell, f"{where}[{i}]", x, y)
    elif a != b:
        moved.setdefault(where, {})[cell] = (str(a)[:70], str(b)[:70])


for base, head in zip(sys.argv[1::2], sys.argv[2::2]):
    base, head = json.load(open(base)), json.load(open(head))
    for cell in sorted(base.keys() & head.keys()):
        n = sum(len(v) for v in moved.values())
        walk(cell, "", base[cell], head[cell])
        total += 1
        same += n == sum(len(v) for v in moved.values())
print(f"cells compared {total}, without one moved value {same}")
print("added:", {k: len(v) for k, v in sorted(added.items())})
print("gone:", {k: len(v) for k, v in sorted(gone.items())})
for where, hits in sorted(moved.items(), key=lambda x: -len(x[1]))[:25]:
    print("moved", where, len(hits), list(hits.items())[:1])
