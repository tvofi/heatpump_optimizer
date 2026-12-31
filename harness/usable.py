"""usable.py [N]: over the last N merges on main: how often a script is in scope (its measured closure is touched), and what the merge changed of it:
only the script's own text, or also a file it reads (production, harness, stub), where a recording of the parent says nothing for sure."""
import json, subprocess as sp, sys, fnmatch, collections
g = lambda *a: sp.run(["git", *a], capture_output=True, text=True, check=True).stdout
N = sys.argv[1] if len(sys.argv) > 1 else "150"
ms = g("log", "--first-parent", "--merges", "--format=%H", "-n", N, "origin/main").split()
c = json.loads(g("show", "origin/main:tests/closures.json"))
def files(s):
    out = []
    def walk(o):
        if isinstance(o, str): out.append(o)
        elif isinstance(o, dict): [walk(v) for v in o.values()] or None
        elif isinstance(o, list): [walk(v) for v in o]
    e = c.get(s) or c.get("closures", {}).get(s) or c.get("scripts", {}).get(s); walk(e); return set(out)
print("top keys", list(c)[:6])
diff = {m: set(g("diff", "--name-only", m + "^1", m).split()) for m in ms}
for s in ("tests/features_plan.py", "tests/features.py", "tests/features_cycle.py", "tests/features_actuation.py", "tests/features_model.py", "tests/features_surface.py"):
    cl = files(s); r = collections.Counter(); only = []
    for m in ms:
        d = {f for f in diff[m] if f == s or f in cl}
        if not d: r["not in scope"] += 1
        elif d == {s}: r["only its text"] += 1; only.append(m[:10])
        elif s in d: r["its text and what it reads"] += 1
        else: r["only what it reads"] += 1
    print(s, len(cl), "closure entries", dict(r), only[:12])
