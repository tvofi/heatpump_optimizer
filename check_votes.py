"""check_judge.py REPORT.json FINDINGS.json: every finding has one verdict in the shape judge.md and fold_ledger.py ask for."""
import json, os, sys
r, f = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])); bad = []
V = r.get("verdicts"); V = V if isinstance(V, list) else []
if not V: bad.append("REPORT.json holds no list `verdicts`")
ids = [x["id"] for x in f]; by = {}
for v in V: by.setdefault(v.get("id"), []).append(v)
L = os.path.expanduser("~/audit-r13-baseline/dev/audit/config/bugclasses.json"); known = set()
if os.path.exists(L):
    d = json.load(open(L)); c = d.get("classes", d); known = {x.get("id") for x in c} if isinstance(c, list) else set(c)
for i in ids:
    n = by.get(i, [])
    if len(n) != 1: bad.append(f"{i}: {len(n)} verdicts, 1 is owed"); continue
    v = n[0]; k = v.get("verdict")
    if k not in ("verified", "weakened", "refuted", "unreproduced", "merged"): bad.append(f"{i}: verdict is {k!r}"); continue
    if k == "merged":
        t = by.get(v.get("into"), [{}])[0].get("verdict")
        if t is None or t == "merged": bad.append(f"{i}: merged into {v.get('into')!r}, which has no verdict of its own")
        if not v.get("value"): bad.append(f"{i}: merged without the number that shows it")
        continue
    for q in ("severity", "value", "votes", "note"):
        if v.get(q) in (None, "", [], {}): bad.append(f"{i}: `{q}` is empty")
    if v.get("measured") not in ("row", "hand"): bad.append(f"{i}: `measured` is {v.get('measured')!r}")
    if k in ("verified", "weakened"):
        if v.get("stop_rule_class") not in ("bug", "hygiene"): bad.append(f"{i}: stop_rule_class is {v.get('stop_rule_class')!r}")
        c = v.get("class")
        if not c or c == "new": bad.append(f"{i}: no class")
        elif known and c not in known and not (v.get("nearest") in known and v.get("differs")): bad.append(f"{i}: class {c} is not in bugclasses.json and carries no known `nearest` with `differs`")
for i in by:
    if i not in ids and not str(i).startswith("D11-s3-"): bad.append(f"{i}: a verdict on no finding of this pass")
print("\n".join(bad[:60]) or f"OK {len(ids)} findings, {len(V)} verdicts"); sys.exit(bool(bad))
