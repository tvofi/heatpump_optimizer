"""The first cycle of a life.py run in which a huge number shows, and where.

    python3 huge.py RUN.txt [LIMIT]
"""
import json
import re
import sys

limit = float(sys.argv[2]) if len(sys.argv) > 2 else 1e6
seen = {}


def walk(v, path):
    if isinstance(v, dict):
        for k, x in v.items():
            yield from walk(x, f"{path}/{k}")
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from walk(x, f"{path}/#")
    elif isinstance(v, (int, float)) and not isinstance(v, bool) and abs(v) > limit and not 1.6e9 < abs(v) < 1.9e9:
        yield path, v


for line in open(sys.argv[1]):
    row = json.loads(line)
    i = row.get("i", "end")
    for path, v in walk({k: v for k, v in row.items() if k in ("data", "disk")}, ""):
        seen.setdefault(path, (i, v))
    for m in re.finditer(r"(\w+)=(-?\d[\d.]*e\+?\d+)", str(row.get("state", "")) + str(row.get("params", ""))):
        if abs(float(m.group(2))) > limit:
            seen.setdefault(f"state/{m.group(1)}", (i, float(m.group(2))))
for path, (i, v) in sorted(seen.items(), key=lambda kv: str(kv[1][0]).zfill(5))[:25]:
    print(i, path, v)
print("paths with a number over", limit, ":", len(seen))
