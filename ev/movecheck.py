import ast, sys, builtins
sys.path.insert(0, sys.argv[1] + "/dev/audit/harnesses")
base = ast.parse(open(sys.argv[2]).read())
head_src = open(sys.argv[1] + "/tests/features.py").read()
head = ast.parse(head_src)
plants = ast.parse(open(sys.argv[1] + "/tests/plants.py").read())
import features_freeze as ff
imp = lambda n: isinstance(n, (ast.Import, ast.ImportFrom))
base_dumps = {}
for n in base.body:
    base_dumps.setdefault(ast.dump(n), []).append(n.lineno)
moved = set(); bad = []
for n in plants.body:
    if imp(n): continue
    if ast.dump(n) not in base_dumps: bad.append((n.lineno, ff._binds(n)))
    moved |= ff._binds(n)
print("plants non-import stmts not byte-identical (ast) to a base stmt:", bad)
print("moved names:", len(moved))
# names imported from plants in head
fromplants = {}
for n in ast.walk(head):
    if isinstance(n, ast.ImportFrom) and n.module == "plants":
        for a in n.names: fromplants.setdefault(a.asname or a.name, []).append(n.lineno)
print("moved but not imported by features.py:", sorted(moved - set(fromplants)))
print("imported from plants but not moved:", sorted(set(fromplants) - moved))
# other top-level bindings of moved names in head
for n in head.body:
    if isinstance(n, ast.ImportFrom) and n.module == "plants": continue
    hit = ff._binds(n) & moved
    if hit: print("head rebinds", hit, "at", n.lineno, type(n).__name__)
# global statements / any Store of moved names anywhere (not top-level)
for n in ast.walk(head):
    if isinstance(n, ast.Global) and set(n.names) & moved: print("global stmt", n.lineno, n.names)
# base: bindings of moved names in base, more than one?
cnt = {}
for n in base.body:
    for b in ff._binds(n) & moved: cnt.setdefault(b, []).append(n.lineno)
print("names bound >1 in base:", {k: v for k, v in cnt.items() if len(v) > 1})
# globals read by moved stmts: check plants binds them, and head features.py binding of same name is same origin
pb = set(); porig = {}
for n in plants.body:
    for b in ff._binds(n):
        pb.add(b)
        if imp(n): porig.setdefault(b, set()).add(ff._import_origin(n, b))
hb = {}
for n in head.body:
    for b in ff._binds(n):
        hb.setdefault(b, []).append(n)
for n in plants.body:
    if imp(n): continue
    for g in sorted(ff._global_reads(n) - ff._binds(n)):
        if g in pb or hasattr(builtins, g) or g == "__import__": 
            pass
        else:
            print("UNBOUND in plants:", g, "read by", ff._binds(n)); continue
        if g in moved: continue
        for h in hb.get(g, []):
            if imp(h):
                o = ff._import_origin(h, g)
                if o not in porig.get(g, set()): print("DIFF import of", g, "head line", h.lineno, o, "plants", porig.get(g))
            else:
                print("head features.py non-import binding of global", g, "read by", ff._binds(n), "at line", h.lineno)
