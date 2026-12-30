"""Hold rows.py to a tree: python3 verify.py <tree>. Every payload key is in payload.py, every function is in its module."""
import ast, collections, pathlib, sys
from rows import ROWS, S
root = pathlib.Path(sys.argv[1]) / "custom_components/heatpump_optimizer"
types = {n.name: [a.target.id for a in n.body if isinstance(a, ast.AnnAssign)] for n in ast.parse((root / "payload.py").read_text()).body if isinstance(n, ast.ClassDef)}
known = {k for v in types.values() for k in v}
def names(m):
    return {n.name for n in ast.parse((root / f"{m}.py").read_text()).body if hasattr(n, "name")}
bad, new = [], collections.Counter()
for r in ROWS:
    assert len(r) == 8, r[0]
    if set(r[1]) - set(S): bad.append((r[0], "symptom"))
    for x in r[3]:
        kind, ref = x.split(":", 1)
        if kind == "N": new[ref] += 1
        elif kind == "D" and [p for p in ref.split(".") if p not in known]: bad.append((r[0], x))
        elif kind == "F" and ref.split(".")[1] not in names(ref.split(".")[0]): bad.append((r[0], x))
ids = [r[0] for r in ROWS]; assert len(ids) == len(set(ids))
texts = [t.lstrip("=") for r in ROWS for t in (r[2], *r[4:]) if t]
print("checks", len(ROWS), "of which with a value today", sum(any(x[0] != "N" for x in r[3]) for r in ROWS), "only new", [r[0] for r in ROWS if all(x[0] == "N" for x in r[3])])
print("texts", len(texts) + len(S), "bytes", sum(len(t.encode()) for t in texts), "new evidence used by", dict(new))
print("judged", sum(not r[4].startswith("=") for r in ROWS), "shown only", sum(r[4].startswith("=") for r in ROWS))
print("per symptom", {k: sum(k in r[1] for r in ROWS) for k in S})
print("BAD" if bad else "ok: every value read exists", bad); sys.exit(bool(bad))
