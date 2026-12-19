# Metric: subscription calls (async_track_*, bus.async_listen*, async_dispatcher_connect,
#   *.async_add_listener / add_listener / async_listen) made inside a method of a class defined in
#   custom_components/heatpump_optimizer/*.py, classified by enclosing method and whether the
#   returned unsubscribe is handed to async_on_remove (key: AST call site in production source).
# Command: PYTHONPATH=tests/hastub python3 <this file>   (from repo root)
# Expected at 20d2f3a9: entity_subs_outside_added=0, entity_subs_unwrapped=0 (exact counts)
# Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast, glob, sys
PKG = "custom_components/heatpump_optimizer"
SUBS = ("async_track_", "async_listen", "async_dispatcher_connect", "add_listener", "async_add_listener", "async_listen_once", "async_call_later")
def name_of(f):
    if isinstance(f, ast.Attribute): return f.attr
    if isinstance(f, ast.Name): return f.id
    return ""
def is_sub(call):
    n = name_of(call.func)
    return any(n.startswith(s) for s in SUBS)
ENTITY_BASES = {"HeatPumpOptimizerEntity","SensorEntity","BinarySensorEntity","ButtonEntity","ClimateEntity",
                "SwitchEntity","DateTimeEntity","CoordinatorEntity","Entity","RestoreEntity","RestoreSensor"}
def base_names(cls): return {name_of(b.value if isinstance(b, ast.Subscript) else b) for b in cls.bases}
# entity classes: transitive closure over bases defined in the package
classes = {}
for path in sorted(glob.glob(f"{PKG}/*.py")):
    tree = ast.parse(open(path).read(), path)
    for node in ast.walk(tree):
        if isinstance(node, ast.ClassDef):
            classes.setdefault(node.name, []).append((path, node))
entityish = set(ENTITY_BASES)
changed = True
while changed:
    changed = False
    for n, lst in classes.items():
        if n not in entityish and any(base_names(c) & entityish for _, c in lst):
            entityish.add(n); changed = True
universe = outside = unwrapped = 0
for n, lst in classes.items():
    if n not in entityish: continue
    for path, cls in lst:
        for meth in cls.body:
            if not isinstance(meth, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
            parents = {}
            for p in ast.walk(meth):
                for c in ast.iter_child_nodes(p): parents[c] = p
            for call in ast.walk(meth):
                if isinstance(call, ast.Call) and is_sub(call):
                    universe += 1
                    par = parents.get(call)
                    wrapped = isinstance(par, ast.Call) and name_of(par.func) in ("async_on_remove", "async_on_unload")
                    ok_meth = meth.name == "async_added_to_hass"
                    tag = "OK" if (ok_meth and wrapped) else "BAD"
                    if not ok_meth: outside += 1
                    if not wrapped: unwrapped += 1
                    print(f"{tag} {path}:{call.lineno} {n}.{meth.name} {name_of(call.func)} wrapped={wrapped}")
print(f"RESULT entity_classes={sum(len(classes[n]) for n in entityish if n in classes)}")
print(f"RESULT entity_sub_sites={universe}")
print(f"RESULT entity_subs_outside_added={outside}")
print(f"RESULT entity_subs_unwrapped={unwrapped}")
