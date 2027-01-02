"""The differing leaves of two life runs, by kind of place.

    python3 kinds.py RUN_A RUN_B [SKIP_PREFIX]
"""
import collections
import json
import re
import sys

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from life import walk  # noqa: E402

skip = sys.argv[3] if len(sys.argv) > 3 else None
kinds, first = collections.Counter(), {}
was, now = open(sys.argv[1]).read().splitlines(), open(sys.argv[2]).read().splitlines()
for x, y in zip(was, now):
    if x == y:
        continue
    row = json.loads(x)
    for path, a, b in walk(row, json.loads(y)):
        if skip and path.startswith(skip):
            continue
        kind = re.sub(r"/\d+", "/#", path)
        kinds[kind] += 1
        first.setdefault(kind, (row.get("i", "end"), str(a)[:70], str(b)[:70]))
for kind, n in kinds.most_common(40):
    print(n, kind[:120], "| first", *first[kind])
print("kinds", len(kinds), "leaves", sum(kinds.values()), "lines", len(was), len(now))
