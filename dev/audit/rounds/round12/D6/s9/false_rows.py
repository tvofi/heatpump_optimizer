#!/usr/bin/env python3
"""Group LEDGER.tsv's false and stale rows by the fact they get wrong; writes FALSE_ROWS.tsv.
Command (export root): python3 dev/audit/rounds/round12/D6/s9/false_rows.py"""
import collections, sys
from pathlib import Path
H = Path(__file__).parent; sys.path[:0] = ["tools/audit", str(H)]
import chunks
key = {u: p for p, _, _, us in chunks.rows() for u, _ in us}
g = collections.OrderedDict()
for l in (H / "LEDGER.tsv").read_text(encoding="utf-8").splitlines()[1:]:
    u, _, _, _, res, v, truth = l.split("\t")
    if v in ("false", "stale"): g.setdefault((u.split("#")[0].rsplit("/", 1)[-1], v, truth, res.split(" ")[0]), []).append(key.get(u, u))
with open(H / "FALSE_ROWS.tsv", "w", encoding="utf-8") as f:
    f.write("file\tverdict\tunits\tfirst place\tdeciding code\ttruth\n")
    for (p, v, t, at), us in g.items(): f.write("\t".join([p, v, str(len(us)), us[0], at, t]) + "\n")
for p in ("da.json", "index.html"):
    print(f"RESULT {p}_wrong_facts={sum(k[0] == p for k in g)} count\nRESULT {p}_wrong_units={sum(len(v) for k, v in g.items() if k[0] == p)} count")
