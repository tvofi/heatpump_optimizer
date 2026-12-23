#!/usr/bin/env python3
"""Fold the per-chunk verdict rows into LEDGER.tsv (header unit line kind command result verdict truth)
and re-execute every claim's anchor: the literal must sit on one line of the named baseline file.
Command (export root): python3 dev/audit/rounds/round12/D6/s9/assemble.py dev/audit/rounds/round12/D6/s9/rows dev/audit/rounds/round12/D6/s9/rows/dup.json dev/audit/rounds/round12/D6/s9/rulings.tsv"""
import csv, json, sys, glob
from pathlib import Path
sys.path.insert(0, "tools/audit"); sys.path.insert(0, str(Path(__file__).parent))
import text_ledger as T
DA = "custom_components/heatpump_optimizer/translations/da.json"
rowdir, dup, over = Path(sys.argv[1]), json.load(open(sys.argv[2])), sys.argv[3]
rows, files = {}, {}
for f in sorted(glob.glob(str(rowdir / "*.tsv"))):
    pre = "docs/index.html" if f.endswith("html.tsv") else DA
    for l in open(f, encoding="utf-8"):
        u, *rest = l.rstrip("\n").split("\t"); rows[f"{pre}#{u}"] = rest
for l in open(over, encoding="utf-8"):          # rulings of the seat over a worker's row
    if l.strip():
        u, *rest = l.rstrip("\n").split("\t"); rows[u] = rest
for a, b in dup.items(): rows.setdefault(a, rows.get(b))
out, stats = [], {"anchors": 0, "anchor_hits": 0}
for path in (DA, "docs/index.html"):
    for uid, line, _, _ in T.units_of(path, Path(path).read_text(encoding="utf-8"), "D6"):
        r = rows.get(uid)
        if not r: print("   unrowed", uid); continue
        kind, f, lit, why, verdict, truth = r
        if kind == "no-claim": out.append([uid, line, kind, "-", "-", "-", "-"]); continue
        if f == "-": out.append([uid, line, kind, "code search", why, verdict, truth]); continue
        body = files.setdefault(f, Path(f).read_text(encoding="utf-8").splitlines())
        n = next((i for i, x in enumerate(body, 1) if lit in x), 0)
        stats["anchors"] += 1; stats["anchor_hits"] += bool(n)
        if not n: print("   anchor lost", uid, f, lit)
        out.append([uid, line, kind, f"grep -nF {json.dumps(lit, ensure_ascii=False)} {f}", f"{f}:{n} {why}", verdict, truth])
with open(Path(__file__).parent / "LEDGER.tsv", "w", encoding="utf-8") as g:
    g.write("\t".join("unit line kind command result verdict truth".split()) + "\n")
    for r in out: g.write("\t".join(str(x) for x in r) + "\n")
for k, v in stats.items(): print(f"RESULT {k}={v} count")
