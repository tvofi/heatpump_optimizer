"""Reviewer-built, on the suite's own night driver (tests/features.py `_z1524_run`, extracted by name).
What a fit adopts when it is armed on the learned free-heat profile (the press) and on the configured
constant (what the restored fit carries, see gains_seed). Null: a house with no extra free heat.
usage: PYTHONPATH=tests:tests/hastub python3 gains_effect.py   (from the tree's root)"""
import ast, builtins, symtable, sys
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
src = open("tests/features.py").read(); tree = ast.parse(src)
defs = {}
for n in tree.body:
    names = []
    if isinstance(n, (ast.FunctionDef, ast.ClassDef)): names = [n.name]
    elif isinstance(n, ast.Assign): names = [t.id for t in n.targets if isinstance(t, ast.Name)]
    elif isinstance(n, (ast.Import, ast.ImportFrom)): names = [(a.asname or a.name.split(".")[0]) for a in n.names]
    for x in names:
        if n.lineno < 73800: defs[x] = n  # the binding in force where the driver runs
ns, done = {"__name__": "x"}, set()
def need(name):
    if name in done or name not in defs: return
    done.add(name); n = defs[name]
    def globs(t):
        for y in t.get_symbols():
            if y.is_referenced() and (y.is_global() or t.get_type() == "module"): yield y.get_name()
        for c in t.get_children(): yield from globs(c)
    for x in sorted(set(globs(symtable.symtable(ast.unparse(n), "f", "exec")))):
        if x != name and not hasattr(builtins, x): need(x)
    exec(compile(ast.Module([n], []), "features.py", "exec"), ns)
need("_z1524_run"); need("_z1524_bar")
run, bar = ns["_z1524_run"], ns["_z1524_bar"]
print(f"RESULT adoption bar +/-{bar:.3f}")
for extra in map(float, sys.argv[1:] or ("0", "0.3", "0.6")):
    for zone in (False, True):
        for name in ns["_b942"]:
            out = []
            for learned in (True, False):
                d, _p, _w = run(name, zone, true_gains=extra, learned=learned)
                out.append(f"{'press' if learned else 'restored'}: " + (f"ADOPTED scale {d.scale:.3f}" + (" OVER BAR" if abs(d.scale-1) > bar else "") if d.admit else f"refused ({d.reason[:60]})"))
            print(f"RESULT free heat +{extra} kW, {name}, two_zone={zone}: " + "; ".join(out), flush=True)
