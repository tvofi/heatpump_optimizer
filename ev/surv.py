import json, subprocess
sh = lambda *a: subprocess.check_output(a, text=True)
r = lambda ref: json.loads(sh("git", "show", f"{ref}:tests/mutation_survivors.json"))
H = "25e21cba8e36db9b252c6994eee083f595340870"; p1, p2 = H + "^1", H + "^2"; mb = sh("git", "merge-base", p1, p2).strip()
docs = {n: r(x) for n, x in dict(base=mb, main="5b44b10d9568", p1=p1, member=p2, joined=H).items()}
print("merge base", mb[:10], {n: (type(d).__name__, list(d)[:6] if isinstance(d, dict) else len(d)) for n, d in docs.items()})
key = next((k for k, v in docs["joined"].items() if isinstance(v, (list, dict)) and len(v) > 50), None) if isinstance(docs["joined"], dict) else None
rows = {}
for n, d in docs.items():
    x = d[key] if key else d
    x = {k: v for k, v in x.items()} if isinstance(x, dict) else {e if isinstance(e, str) else json.dumps({q: e[q] for q in e if q in ("anchor", "id", "key", "file", "line", "op", "site")}, sort_keys=True): e for e in x}
    rows[n] = x; print(n, len(x), "listed", len(d[key] if key else d))
if key:
    for k in docs["joined"]:
        if k != key: print("header", k, {n: str(d.get(k))[:60] for n, d in docs.items()})
B, M, P, J = rows["base"], rows["p1"], rows["member"], rows["joined"]
want = {}; both = []
for k in {**B, **M, **P}:
    b, m, p = B.get(k), M.get(k), P.get(k)
    v = p if m == b else m
    if m != b and p != b and m != p: both.append(k)
    if v is not None: want[k] = v
print("changed on both", len(both)); print("extra", [k for k in J if k not in want]); miss = [k for k in want if k not in J]
print("missing", miss); print("different", [k for k in want if k in J and J[k] != want[k]])
print("main equals p1", rows["main"] == rows["p1"])
import pathlib
idx = {}
for f in pathlib.Path("tests/mutation_ledger").rglob("*.json"):
    try: d = json.loads(f.read_text())
    except Exception: continue
    if isinstance(d, dict) and "anchor" in d: idx.setdefault(d["anchor"], []).append(str(f))
print("ledger anchors", len(idx)); print("sample", list(J)[:2], list(idx)[:2])
for k in miss: print("retired", k, want[k] if not isinstance(want[k], dict) else json.dumps(want[k])[:400], [(f, pathlib.Path(f).read_text()) for a, f0 in idx.items() for f in f0 if a in k or k in a])
print("still listed though in the ledger:", sum(1 for k in J if any(a in k for a in idx)))
