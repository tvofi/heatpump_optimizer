"""y16.py TREE: house 16 with its room-heat plan shifted by a little, the exchange then run as the tree does; what ships."""
import sys
tree = sys.argv[1]
sys.argv = ["x", tree, "/dev/null", "none"]
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/houses.py").read())
q = lambda v: [round(float(np.sum(np.asarray(v, float)[k:k + 12])) / 4, 2) for k in range(0, len(v), 12)]
ss, opt0, keep, how, seen = O.HeatPumpOptimizer._solve_space, O.HeatPumpOptimizer.optimize, {}, [None], []


def solve_space(self, *a, **k):
    x, *rest = ss(self, *a, **k)
    seen.append(np.asarray(x, float).copy())
    if how[0] is not None and np.sum(x) > 1:
        x = how[0](np.asarray(x, float).copy())
    return (x, *rest)


O.HeatPumpOptimizer._solve_space = solve_space
O.HeatPumpOptimizer.optimize = lambda self, *a, **k: keep.__setitem__("r", opt0(self, *a, **k)) or keep["r"]


def moved(step, kwh):
    def f(x):
        t = float(x.sum()); x = x * (1 - 4 * kwh / t); x[step] += 4 * kwh
        return x
    return f


solve(*HOUSES[16])
print("room heat, steps with any:", {int(j): round(float(v), 2) for j, v in enumerate(seen[-1]) if v > 1e-3})
print("as it is", keep["r"].objective_value, q(keep["r"].power_schedule), q(keep["r"].dhw_power_schedule))
for scale in (0.0, 0.5, 0.8, 0.9, 1.0, 1.1, 1.5):
    for shift in (-2, -1, 1, 2):
        def f(x, scale=scale, shift=shift):
            return np.roll(x, shift) * scale
        how[0] = f
        d = solve(*HOUSES[16]); r = keep["r"]
        hot = np.asarray(r.dhw_power_schedule)
        print("scale", scale, "shift", shift, "obj", d["obj"], "cost", d["cost"], "miss", d["miss"], q(r.power_schedule), q(hot), "charging steps", [int(j) for j in np.flatnonzero(hot > 1e-3)][:3])
