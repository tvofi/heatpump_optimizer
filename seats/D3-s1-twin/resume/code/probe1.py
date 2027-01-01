"""What one optimize call changes of the optimizer (run from a tree, PYTHONPATH=tests/hastub:custom_components:tests)."""
import pickle, sys, copy
sys.path.insert(0, "tests"); sys.path.insert(0, "custom_components")
import heatpump_optimizer.optimizer as O
import heatpump_optimizer.valve_store as V
a = {k: id(v) for k, v in vars(V).items()}
real = O.HeatPumpOptimizer.optimize
def walk(x, y, path, depth=0):
    if pickle.dumps(x, 5) == pickle.dumps(y, 5) or depth > 6:
        return
    dx, dy = getattr(x, "__dict__", x if isinstance(x, dict) else None), getattr(y, "__dict__", y if isinstance(y, dict) else None)
    if dx is None:
        print("  differs", path, repr(x)[:80], "->", repr(y)[:80]); return
    for k in sorted(set(dx) | set(dy), key=str):
        if k not in dx or k not in dy:
            print("  only one side", path, k, repr(dx.get(k, dy.get(k)))[:100])
        else:
            walk(dx[k], dy[k], f"{path}.{k}", depth + 1)
    if pickle.dumps(dx, 5) == pickle.dumps(dy, 5): print("  same dict, other bytes", path)
n = [0]
def opt(self, **kw):
    try:
        before = pickle.loads(pickle.dumps(vars(self), 5))
    except Exception as e:
        print("no pickle", e); return real(self, **kw)
    r = real(self, **kw)
    n[0] += 1
    print("call", n[0])
    for k in vars(self):
        if k in before:
            walk(before[k], pickle.loads(pickle.dumps(vars(self)[k], 5)), k)
        else: print("  new attr", k)
    for k, v in vars(V).items():
        if a.get(k) != id(v): print("  valve_store", k, repr(v)[:60])
    if n[0] >= 3: sys.exit()
    return r
O.HeatPumpOptimizer.optimize = opt
import runpy
runpy.run_path("tests/" + sys.argv[1], run_name="__main__")
