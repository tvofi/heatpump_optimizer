# Metric: over every class in custom_components/heatpump_optimizer/*.py, count (a)
#   coord_outside = subclasses of DataUpdateCoordinator (directly or via a package class)
#   defined outside coordinator.py; (b) base_entity_outside = classes deriving DIRECTLY from
#   Entity / CoordinatorEntity / RestoreEntity defined outside entity.py (HA pylint
#   home-assistant-enforce-class-module, named on the common-modules rule page).
#   Key: AST ClassDef bases in production source.
# Command: PYTHONPATH=tests/hastub python3 <this file>   (repo root)
# Expected at 20d2f3a9: coord_outside=0, base_entity_outside=0 (exact)
# Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, glob
def nm(b):
    b = b.value if isinstance(b, ast.Subscript) else b
    return b.attr if isinstance(b, ast.Attribute) else (b.id if isinstance(b, ast.Name) else "")
defs = []
for path in sorted(glob.glob("custom_components/heatpump_optimizer/*.py")):
    for n in ast.walk(ast.parse(open(path).read())):
        if isinstance(n, ast.ClassDef):
            defs.append((path.rsplit("/",1)[1], n.name, {nm(b) for b in n.bases}, n.lineno))
coordish = {"DataUpdateCoordinator"}
ch = True
while ch:
    ch = False
    for f, n, bases, _ in defs:
        if n not in coordish and bases & coordish: coordish.add(n); ch = True
co = [(f, n, l) for f, n, b, l in defs if b & coordish and f != "coordinator.py"]
coord_in = [(f, n, l) for f, n, b, l in defs if b & coordish and f == "coordinator.py"]
DIRECT = {"Entity", "CoordinatorEntity", "RestoreEntity"}
be = [(f, n, l) for f, n, b, l in defs if b & DIRECT and f != "entity.py"]
be_in = [(f, n, l) for f, n, b, l in defs if b & DIRECT and f == "entity.py"]
for x in co: print("COORD_OUTSIDE", x)
for x in be: print("BASE_ENTITY_OUTSIDE", x)
print("coordinators in coordinator.py:", coord_in)
print("direct entity bases in entity.py:", be_in)
print(f"RESULT classes={len(defs)}")
print(f"RESULT coord_outside={len(co)}")
print(f"RESULT base_entity_outside={len(be)}")
