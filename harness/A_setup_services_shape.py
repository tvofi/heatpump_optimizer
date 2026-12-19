# Metric: shape_violations = number of the action-setup page's four shape requirements for the
#   registration function that services.py fails: (1) a module-level function named
#   async_setup_services exists in services.py and is the one making the
#   hass.services.async_register / async_register_admin_service calls; (2) it is synchronous;
#   (3) it is decorated with @callback; (4) its only parameter is hass. (HA pylint
#   home-assistant-invalid-setup-services.) Key: AST of production services.py, applied to the
#   function that actually holds the registration calls.
# Command: PYTHONPATH=tests/hastub python3 <this file>   (repo root)
# Expected at 20d2f3a9: shape_violations=2 (name, @callback) (exact)
# Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux sandbox.
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import ast
tree = ast.parse(open("custom_components/heatpump_optimizer/services.py").read())
holders = []
for fn in tree.body:
    if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
        n = sum(1 for c in ast.walk(fn) if isinstance(c, ast.Call) and ast.unparse(c.func) in (
            "hass.services.async_register", "async_register_admin_service"))
        if n: holders.append((fn, n))
assert len(holders) == 1, holders
fn, n = holders[0]
viol = []
if fn.name != "async_setup_services": viol.append(f"name={fn.name}")
if isinstance(fn, ast.AsyncFunctionDef): viol.append("async")
if not any(ast.unparse(d) == "callback" for d in fn.decorator_list): viol.append("no @callback")
if [a.arg for a in fn.args.args] != ["hass"]: viol.append(f"params={[a.arg for a in fn.args.args]}")
print(f"holder {fn.name} at services.py:{fn.lineno} with {n} registration calls; violations: {viol}")
print(f"RESULT registration_calls={n}")
print(f"RESULT shape_violations={len(viol)}")
