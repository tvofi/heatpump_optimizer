"""check_rows.py REPORT.json FINDINGS.json: every finding has one measured row (judge.md steps 1 to 5), no verdict."""
import json, sys
r, f = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])); bad = []
rows = r.get("rows"); rows = rows if isinstance(rows, list) else []
if not rows: bad.append("REPORT.json holds no list `rows`")
ids = [x["id"] for x in f]; seen = [v.get("id") for v in rows]
ONE = {"reproduced": ("yes", "no", "not run"), "perturbation": ("moved", "not-moved", "wrong-direction", "not stated", "not run"), "null": ("holds", "fails", "not stated", "not run"), "how": ("batch", "hand")}
for i in ids:
    n = seen.count(i)
    if n != 1: bad.append(f"{i}: {n} rows, 1 is owed"); continue
    v = rows[seen.index(i)]
    for k, ok in ONE.items():
        if v.get(k) not in ok: bad.append(f"{i}: `{k}` is {v.get(k)!r}, one of {ok}")
    for k in ("expected", "got", "tolerance", "perturbed", "null_value", "leave_one_out", "load1", "thread_factor", "command"):
        if v.get(k) in (None, "", [], {}): bad.append(f"{i}: `{k}` is empty; write the number or why there is none")
    if "not run" in (v.get("reproduced"), v.get("perturbation"), v.get("null")) and not v.get("note"): bad.append(f"{i}: `not run` without a note that says why")
for i in seen:
    if i not in ids: bad.append(f"{i}: a row on no finding of this unit")
print("\n".join(bad) or f"OK {len(ids)} findings, {len(rows)} rows"); sys.exit(bool(bad))
