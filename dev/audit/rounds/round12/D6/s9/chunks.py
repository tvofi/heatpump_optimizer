#!/usr/bin/env python3
"""Pair every da.json unit with its key path and English string, and split them into work chunks.
Command (export root): python3 dev/audit/rounds/round12/D6/s9/chunks.py OUTDIR [N]
Uses tools/audit/text_ledger.py's own sentence splitter and id rule, so ids equal `units --dim D6`."""
import json, sys, collections
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger as T
DA = "custom_components/heatpump_optimizer/translations/da.json"

def leaves(n, p=()):
    if isinstance(n, dict):
        for k, v in n.items(): yield from leaves(v, p + (k,))
    elif isinstance(n, str): yield p, n

def rows():
    text = Path(DA).read_text(encoding="utf-8")
    en = dict(leaves(json.loads(Path(DA.replace("da.json", "en.json")).read_text(encoding="utf-8"))))
    units = T.units_of(DA, text, "D6")
    i, out = 0, []
    for p, s in leaves(json.loads(text)):
        n = len(T.json_units(json.dumps({"x": s})))
        out.append(("/".join(p), s, en.get(p, "<MISSING>"), [(u[0], u[3]) for u in units[i:i+n]])); i += n
    assert i == len(units), (i, len(units))
    return out

if __name__ == "__main__":
    out, n = Path(sys.argv[1]), int(sys.argv[2]) if len(sys.argv) > 2 else 8
    out.mkdir(parents=True, exist_ok=True)
    seen, uniq, dup = {}, [], {}
    for path, da, en, us in rows():
        if not us: continue
        if (da, en) in seen:
            for a, b in zip(us, seen[(da, en)]): dup[a[0]] = b[0]
        else: seen[(da, en)] = us; uniq.append((path, da, en, us))
    total = sum(len(d) + len(e) for _, d, e, _ in uniq); k = 0; acc = 0; buf = collections.defaultdict(list)
    for r in uniq:
        buf[min(n - 1, acc * n // total)].append(r); acc += len(r[1]) + len(r[2])
    for k, rs in buf.items():
        with open(out / f"chunk{k+1}.txt", "w", encoding="utf-8") as f:
            for path, da, en, us in rs:
                f.write(f"@ {path}\nEN: {en}\n" + "".join(f"  {u.split('#')[1]} | {t}\n" for u, t in us))
        print(f"RESULT chunk{k+1}_units={sum(len(r[3]) for r in rs)} count  {rs[0][0]} .. {rs[-1][0]}")
    json.dump(dup, open(out / "dup.json", "w")); print(f"RESULT duplicate_units={len(dup)} count")
