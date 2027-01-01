#!/usr/bin/env python3
"""verify-D6-2: the sentence behind each drawn row (units hashed as tools/audit/text_ledger.py hashes them), with the JSON key and the cited code.
Run from the tree root: python3 $HOME/verify-D6-2/draw_text.py [s3|s4|s6]"""
import json, random, re, sys
from pathlib import Path
sys.path.insert(0, "tools/audit"); import text_ledger as tl
H = ["unit", "line", "kind", "command", "result", "verdict", "truth"]; cache = {}
def units(p):
    if p not in cache: cache[p] = {u[0]: u for u in tl.units_of(p, Path(p).read_text(encoding="utf-8"), "D6")}
    return cache[p]
def keys(p, t):
    out = []
    def walk(v, k):
        if isinstance(v, dict): [walk(x, f"{k}.{n}") for n, x in v.items()]
        elif isinstance(v, str) and " ".join(t.split()) in " ".join(v.split()): out.append(k[1:])
    walk(json.loads(Path(p).read_text(encoding="utf-8")), ""); return out[:2]
for s in sys.argv[1:] or ("s3", "s4", "s6"):
    rows = [dict(zip(H, l.rstrip("\n").split("\t"))) for l in open(f"dev/audit/rounds/round13/D6/{s}/LEDGER.tsv", encoding="utf-8")][1:]
    for i, r in enumerate(random.Random(13).sample([r for r in rows if r["verdict"] == "true"], 30), 1):
        p = r["unit"].split("#")[0]; u = units(p); k = r["unit"] if r["unit"] in u else r["unit"].split("#")[1]
        t = str(u.get(k, ("?",) * 4)[-1]) if k in u else "??"; print(f"[{s}-{i}] {t[:420]} || {keys(p, t) if p.endswith('.json') and t != '??' else 'L' + r['line']}")
