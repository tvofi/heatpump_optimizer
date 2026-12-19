# Metric: over every action handler of the integration -- each handler registered in
#   services.py:async_register_services (resolved through partial(...)) plus every entity action
#   method (async_press / async_turn_on / async_turn_off / async_set_* / async_set_value) of an
#   entity class in the platform modules -- count (a) log_and_raise: a _LOGGER.warning/error/
#   exception/critical statement earlier in the same statement block as a `raise` (HA pylint
#   home-assistant-log-and-raise, named on the action-exceptions rule page); (b) swallowed: an
#   `except` handler in the handler body that neither raises nor returns an error (pylint
#   home-assistant-action-swallowed-exception); (c) bare_raise: a `raise X(...)` whose X is not
#   ServiceValidationError/HomeAssistantError/a local helper returning one.
#   Key: AST statement sites in production source.
# Command: PYTHONPATH=tests/hastub python3 <this file>   (repo root)
# Expected at 20d2f3a9: log_and_raise=2 (exact), swallowed=0, bare_raise=0
# Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast
PKG = "custom_components/heatpump_optimizer"
PLATFORMS = ["sensor","binary_sensor","button","climate","switch","datetime"]
OK_EXC = {"ServiceValidationError","HomeAssistantError","_windows_refused","_simulate_refused","Unauthorized"}
ACTION_METHODS = {"async_press","async_turn_on","async_turn_off","async_set_value","async_set_hvac_mode",
                  "async_set_temperature","async_set_preset_mode","async_toggle"}
LOG = {"warning","error","exception","critical"}
def nm(f):
    return f.attr if isinstance(f, ast.Attribute) else (f.id if isinstance(f, ast.Name) else "")
def is_log(stmt):
    return (isinstance(stmt, ast.Expr) and isinstance(stmt.value, ast.Call)
            and isinstance(stmt.value.func, ast.Attribute) and stmt.value.func.attr in LOG
            and "LOGGER" in ast.unparse(stmt.value.func.value).upper())
def blocks(fn):
    for node in ast.walk(fn):
        for field in ("body","orelse","finalbody","handlers"):
            b = getattr(node, field, None)
            if isinstance(b, list) and b and isinstance(b[0], ast.stmt):
                yield b
handlers = []
svc = ast.parse(open(f"{PKG}/services.py").read())
funcs = {n.name: n for n in svc.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))}
reg = funcs["async_register_services"]
for call in ast.walk(reg):
    if isinstance(call, ast.Call) and nm(call.func) == "partial" and call.args:
        h = nm(call.args[0])
        if h in funcs: handlers.append(("services.py", funcs[h]))
n_services = len(handlers)
for p in PLATFORMS:
    tree = ast.parse(open(f"{PKG}/{p}.py").read())
    for cls in [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]:
        for m in cls.body:
            if isinstance(m, ast.AsyncFunctionDef) and (m.name in ACTION_METHODS or m.name.startswith("async_set_")):
                handlers.append((f"{p}.py", m))
lar = sw = bare = 0
for path, fn in handlers:
    for b in blocks(fn):
        seen_log = None
        for st in b:
            if is_log(st): seen_log = st
            if isinstance(st, ast.Raise) and seen_log is not None:
                lar += 1; print(f"LOG_AND_RAISE {path}:{seen_log.lineno}->{st.lineno} {fn.name}")
    for node in ast.walk(fn):
        if isinstance(node, ast.ExceptHandler):
            if not any(isinstance(x, (ast.Raise, ast.Return)) for x in ast.walk(node)) and not any(
                isinstance(x, ast.Assign) or isinstance(x, ast.AugAssign) or (isinstance(x, ast.Expr) and isinstance(x.value, ast.Call) and not is_log(x)) for x in node.body):
                sw += 1; print(f"SWALLOWED {path}:{node.lineno} {fn.name}")
        if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) and nm(node.exc.func) not in OK_EXC:
            bare += 1; print(f"BARE_RAISE {path}:{node.lineno} {fn.name} {nm(node.exc.func)}")
print(f"RESULT service_handlers={n_services}")
print(f"RESULT action_handlers_total={len(handlers)}")
print(f"RESULT log_and_raise={lar}")
print(f"RESULT swallowed={sw}")
print(f"RESULT bare_raise={bare}")
