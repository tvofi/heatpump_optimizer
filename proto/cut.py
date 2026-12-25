"""The cut's width: for a set of coordinator functions, the state only they write, what they read of the
rest, and who outside the set reaches in. usage: cut.py ROOT SETFILE"""
import ast, sys, collections
root, names = sys.argv[1], set(open(sys.argv[2]).read().split())
t = ast.parse(open(f"{root}/custom_components/heatpump_optimizer/coordinator.py").read())
F = {}
for n in t.body:
    if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): F[n.name] = n
    if isinstance(n, ast.ClassDef) and n.name == "HeatPumpOptimizerCoordinator":
        for m in n.body:
            if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)): F[m.name] = m
miss = names - set(F)
if miss: print("MISSING", sorted(miss))
def attrs(n):
    r, w = collections.Counter(), collections.Counter()
    for x in ast.walk(n):
        if isinstance(x, ast.Attribute) and isinstance(x.value, ast.Name) and x.value.id in ("self", "coord"):
            (w if isinstance(x.ctx, ast.Store) else r)[x.attr] += 1
    return r, w
A = {k: attrs(v) for k, v in F.items()}
C = {k: {x.func.id for x in ast.walk(v) if isinstance(x, ast.Call) and isinstance(x.func, ast.Name)} & set(F) for k, v in F.items()}
wr = collections.defaultdict(set)
for k, (r, w) in A.items():
    for a in w: wr[a].add(k)
ini = {k for k in F if k.startswith("_init") or k == "__init__"}
owned = {a for a, s in wr.items() if s & names and not (s - ini - names)}
shared = {a: sorted(s - ini - names) for a, s in wr.items() if s & (names - ini) and (s - ini - names)}
print("functions", len(names), "lines", sum(F[k].end_lineno - F[k].lineno + 1 for k in names & set(F)))
print("OWNED", len(owned), sorted(owned)); print("WRITTEN BOTH SIDES", shared)
out = collections.defaultdict(set)
for k in names & set(F):
    for a in A[k][0]:
        if a not in owned and a not in names: out[a].add(k)
print("OUT attrs/methods", len(out))
for a, s in sorted(out.items(), key=lambda z: -len(z[1])): print("   ", a, len(s), sorted(s)[:4])
hc = collections.defaultdict(set)
for k in names & set(F):
    for c in C[k] - names: hc[c].add(k)
print("OUT helpers", len(hc)); [print("   ", a, sorted(s)[:4]) for a, s in sorted(hc.items())]
inn = collections.defaultdict(set)
for k in set(F) - names - ini:
    for a in A[k][0]:
        if a in owned or a in names: inn[a].add(k)
    for c in C[k] & names: inn[c].add(k)
print("IN", len(inn)); [print("   ", a, sorted(s)) for a, s in sorted(inn.items())]
