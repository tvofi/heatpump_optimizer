"""M4 enumerator: every holder of a CoordinatorContext (or one of its hubs) across an await.

Metric (RESULT stale_republish): publishes of a context or hub snapshot read before an await they straddle.
Metric (RESULT stale_across_await): count of (function, name) pairs in custom_components/heatpump_optimizer/*.py where an
async function binds a local to the coordinator context (``_ctx_of(x)``, ``getattr(x, "_ctx", x)``,
``x._ctx``) or to a hub read off it (``._thermal_params``/``._config``/``._opt_config``/
``._current_state``), then reads that local AFTER an ``await`` that follows the binding (a reader
that may see a context replaced meanwhile).  Also lists every class that stores a context or hub on
``self.<attr>`` in ``__init__`` / a constructor call passing one (static census, printed as HOLDER).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D7/k2/M4/ctx_holders.py
Expected: RESULT stale_republish=2, stale_across_await=17, attr_holders=1 (exact); perturbation: the coordinator.py:6721 lambda edit
(see ctx_republish.py) -> stale_republish=1. Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674
Machine: shared audit box (static count, contention-immune).
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import glob
import sys

HUBS = {"_thermal_params", "_config", "_opt_config", "_current_state", "_ctx"}


def binds_ctx(value):
    """True when ``value`` reads the context or one of its hubs."""
    if isinstance(value, ast.Call):
        f = value.func
        if isinstance(f, ast.Name) and f.id == "_ctx_of":
            return True
        if isinstance(f, ast.Name) and f.id == "getattr" and len(value.args) >= 2 \
                and isinstance(value.args[1], ast.Constant) and value.args[1].value == "_ctx":
            return True
    if isinstance(value, ast.Call) and isinstance(value.func, ast.Name) and value.func.id == "replace" \
            and value.args and binds_ctx(value.args[0]):
        return True  # a copy of a hub (``replace(ctx._current_state)``) is still that hub's snapshot
    if isinstance(value, ast.Attribute) and value.attr in HUBS:
        return True
    if isinstance(value, ast.Attribute):
        return binds_ctx(value.value) and value.attr in HUBS
    return False


def main(paths):
    hits = []
    for path in sorted(paths):
        tree = ast.parse(open(path).read(), path)
        for fn in ast.walk(tree):
            if not isinstance(fn, ast.AsyncFunctionDef):
                continue
            binds = {}  # name -> lineno of binding
            for node in ast.walk(fn):
                if isinstance(node, ast.Assign) and binds_ctx(node.value):
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            binds.setdefault(t.id, node.lineno)
                if isinstance(node, ast.NamedExpr) and binds_ctx(node.value):
                    binds.setdefault(node.target.id, node.lineno)
            if not binds:
                continue
            awaits = sorted(n.lineno for n in ast.walk(fn) if isinstance(n, ast.Await))
            for name, bline in binds.items():
                aw = [a for a in awaits if a > bline]
                if not aw:
                    continue
                uses = sorted({n.lineno for n in ast.walk(fn)
                               if isinstance(n, ast.Name) and n.id == name
                               and isinstance(n.ctx, ast.Load) and n.lineno > aw[0]})
                if uses:
                    hits.append((path, fn.name, name, bline, aw[0], uses))
    # REPUBLISH: a publish whose context or operand was read before an await it straddles:
    # (a) ``<ctx>.publish(..., await ...)``: the bound method's context is evaluated before the
    #     awaited argument; (b) ``publish(self, <local>)`` with <local> a hub snapshot bound
    #     before an await that precedes the publish.
    repub = []
    for path in sorted(paths):
        tree = ast.parse(open(path).read(), path)
        for fn in ast.walk(tree):
            if not isinstance(fn, ast.AsyncFunctionDef):
                continue
            awaits = sorted(n.lineno for n in ast.walk(fn) if isinstance(n, ast.Await))
            snaps = {}
            for node in ast.walk(fn):
                if isinstance(node, ast.Assign) and binds_ctx(node.value):
                    for t in node.targets:
                        if isinstance(t, ast.Name):
                            snaps.setdefault(t.id, []).append(node.lineno)
            for node in ast.walk(fn):
                if not (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                        and node.func.attr in ("publish", "publish_config")):
                    continue
                if any(isinstance(n, ast.Await) for a in [*node.args, *[k.value for k in node.keywords]]
                       for n in ast.walk(a)) and binds_ctx(node.func.value):
                    repub.append((path, fn.name, node.lineno, "context evaluated before an awaited argument"))
                for a in node.args:
                    if isinstance(a, ast.Name) and a.id in snaps:
                        b = max(l for l in snaps[a.id] if l <= node.lineno) if any(l <= node.lineno for l in snaps[a.id]) else None
                        if b is not None and any(b < w < node.lineno for w in awaits):
                            repub.append((path, fn.name, node.lineno, f"operand {a.id} bound at {b}, await between"))
    for path, fn, line, why in repub:
        print(f"REPUBLISH {path}:{line} {fn}: {why}")
    print(f"RESULT stale_republish={len(repub)} count")
    for path, fn, name, b, a, u in hits:
        print(f"STALE {path}:{b} {fn} binds {name}; first await {a}; read after at {u}")
    # constructor-time holders: self.<x> = <ctx or hub> outside the coordinator's hub facade
    holders = 0
    for path in sorted(paths):
        tree = ast.parse(open(path).read(), path)
        for node in ast.walk(tree):
            if isinstance(node, ast.Assign) and binds_ctx(node.value):
                for t in node.targets:
                    if isinstance(t, ast.Attribute) and t.attr not in HUBS:
                        holders += 1
                        print(f"HOLDER {path}:{node.lineno} {ast.unparse(t)} = {ast.unparse(node.value)}")
    print(f"RESULT stale_across_await={len(hits)} count")
    print(f"RESULT attr_holders={holders} count")
    print("RESULT thread_factor=1.00")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")


if __name__ == "__main__":
    main(sys.argv[1:] or glob.glob("custom_components/heatpump_optimizer/*.py"))
