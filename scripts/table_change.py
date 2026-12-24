"""table_change.py OLD_TABLE.json FINAL_TABLE.json: what S3's final table changed against its first reading."""
import json, sys
a, b = (json.load(open(f)) for f in sys.argv[1:3]); print("top level", {k: v for k, v in b.items() if k != "arms"}); x, y = a["arms"], b["arms"]
for k in sorted(set(x) | set(y)):
    if x.get(k) != y.get(k): print(k, x.get(k), "->", y.get(k))
