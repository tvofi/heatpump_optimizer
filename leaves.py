"""The differing leaves of two life runs at chosen cycles, whole, with what was fed in there.

    python3 leaves.py RUN_A RUN_B CYCLE [CYCLE ...]
"""
import difflib
import json
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from life import walk  # noqa: E402

was, now = open(sys.argv[1]).read().splitlines(), open(sys.argv[2]).read().splitlines()
for i in map(int, sys.argv[3:]):
    a, b = json.loads(was[i]), json.loads(now[i])
    print(f"##### cycle {i}")
    for path, x, y in walk(a, b):
        if path in ("/state", "/params"):
            one, two = re.split(r", (?=\w+=)", x), re.split(r", (?=\w+=)", y)
            for o, t in zip(one, two):
                if o != t:
                    print("  ", path, o[:400], "->", t[:400])
        elif not path.startswith("/fed"):
            print("  ", path, str(x)[:120], "->", str(y)[:120])
    rows_a, rows_b = (a.get("fed") or [0, []])[1], (b.get("fed") or [0, []])[1]
    for k in range(3):
        print("   row", k, {n: v for n, v in rows_a[k].items() if n != "datetime"}, "=>", {n: v for n, v in rows_b[k].items() if n != "datetime"})
