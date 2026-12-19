"""Cross-reference check: every en.json UI name (field label, menu entry, step title, select option, entity name)
an en description cites must appear, as the da.json name for the same key, in the da description of the same path.
Usage (from worktree root): python3 xref.py MAP.json  -> prints mismatches, RESULT line."""
import json, sys, re
P = "custom_components/heatpump_optimizer/translations/"
en = json.load(open(P + "en.json")); da = json.load(open(P + "da.json"))
def leaves(d, path=()):
    if isinstance(d, dict):
        for k, v in d.items(): yield from leaves(v, path + (k,))
    elif isinstance(d, str): yield path, d
def get(d, path):
    for k in path:
        if not isinstance(d, dict) or k not in d: return None
        d = d[k]
    return d
names = {}
for path, s in leaves(en):
    tail = path[-2] if len(path) > 1 else ""
    if (tail in ("data", "menu_options", "state", "options") or path[-1] in ("title", "name")) and "{" not in s:
        base = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
        if len(base.split()) >= 2:
            names.setdefault(base, []).append(path)
m = json.load(open(sys.argv[1]))[:int(sys.argv[2]) if len(sys.argv) > 2 else 1628]
seen = set(); bad = 0; total = 0
for x in m:
    p = tuple(x["path"].split("/"))
    if p in seen or p[-2] not in ("data_description",) and p[-1] != "description" and p[0] != "exceptions" and p[1] != "error": continue
    seen.add(p)
    e, d = x["en_leaf"], x["da_leaf"]
    for nm, paths in names.items():
        if len(nm) < 8: continue
        if re.search(r'(?<![\w])' + re.escape(nm) + r'(?![\w])', e, re.I):
            dnames = {re.sub(r'\s*\([^)]*\)\s*$', '', get(da, q)).strip() for q in paths if get(da, q)}
            total += 1
            if not any(dn.lower() in d.lower() for dn in dnames):
                bad += 1
                print(f"{x['path']}\n  EN-name: {nm!r}\n  DA-names: {sorted(dnames)}\n  DA: {d[:400]}")
print(f"RESULT xrefs={total} missing={bad}")
