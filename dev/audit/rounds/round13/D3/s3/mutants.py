#!/usr/bin/env python3
"""Write the seat's mutant table: one row per `enumerate.py d3-sites` line in the cells of D3-s3.

Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D3/s3/mutants.py <files.txt> <out.json>
`probe` is the line a LINE event must report for the site to count as reached: the site's own
line when it starts one, else the nearest earlier line of the innermost function that does.
`fn` false = module or class level, which an in-memory swap cannot reach.
"""
import json, sys, types
from pathlib import Path
sys.path.insert(0, "tests")
import mutation_table as mt
files = set(open(sys.argv[1]).read().split())
b = mt.load_budgets(); kb, tr = b.get("killed_by", {}), b.get("survivor_triage", {})
def walk(co, d=0):
    yield co, d
    for c in co.co_consts:
        if isinstance(c, types.CodeType):
            yield from walk(c, d + 1)
info = {}
for f in files:
    p = Path(f)
    if p.is_file() and f.endswith(".py"):
        info[f] = list(walk(compile(p.read_text(), f, "exec")))
rows = []
for s in mt.inventory():
    if s["file"] not in files: continue
    ln, best = s["line"], None
    for co, d in info[s["file"]]:
        ls = sorted({x[2] for x in co.co_lines() if x[2]})
        if ls and co.co_firstlineno <= ln <= max(ls) and co.co_flags & 1 and (best is None or d > best[0]):
            best = (d, ls, co)
    k = kb.get(s["anchor"]) if mt.disposition_matches(kb.get(s["anchor"]), s) else None
    t = tr.get(s["anchor"]) if mt.disposition_matches(tr.get(s["anchor"]), s) else None
    probe = ln
    if best and ln not in best[1]:
        e = [x for x in best[1] if x <= ln]; probe = e[-1] if e else best[1][0]
    rows.append(dict(id=f"m{len(rows)}", file=s["file"], line=ln, kind=s["kind"], old=s["old"], new=s["new"], anchor=s["anchor"],
                     fn=bool(best), scope=best[2].co_qualname if best else "<module>", probe=probe,
                     killer=k and k["killed_by"], triage=t and {x: t.get(x) for x in ("verdict", "owner", "reason")}))
json.dump(rows, open(sys.argv[2], "w"))
print(f"RESULT mutants={len(rows)} module_level={sum(not r['fn'] for r in rows)} killed_rows={sum(bool(r['killer']) for r in rows)} triaged={sum(bool(r['triage']) for r in rows)}")
