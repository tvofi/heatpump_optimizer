"""trace.py TREE ROW...: every pair of plans a solve ranks (_better_objective), each with its price, bill and missed hot water, and every round of the flux exchange. Runs on main and on the head."""
import json, os, sys
import numpy as np
J = os.path.dirname(os.path.abspath(__file__)) + "/"
tree, want = sys.argv[1], sys.argv[2:]
sys.argv = ["solve.py", "run", tree, "x", "x"]
src = open(J + "solve.py").read()
exec(src[:src.index('\nif what == "rows":')].replace("os.path.dirname(os.path.abspath(__file__))", repr(J)))
warnings.simplefilter("ignore")
if os.environ.get("DRY"):  # wiring only, no descent
    O.HeatPumpOptimizer._solve_space = lambda self, dhw, *a, **k: (np.zeros(len(dhw)), "optimal", 0.0)
real = O._better_objective
names = {}


def tell(plan):
    if plan is None:
        return "none"
    space = getattr(plan, "space", None) if getattr(plan, "space", None) is not None else plan.power_schedule
    hot = getattr(plan, "dhw", None) if getattr(plan, "dhw", None) is not None else plan.dhw_power_schedule
    space, hot = np.asarray(space, dtype=float), np.asarray(hot, dtype=float)
    bill = float(np.dot(PRICES[-1][:len(space)], space + hot)) / 4 if PRICES else 0.0
    return f"{plan.objective_value:.2f}+{getattr(plan, 'dhw_breach_cost', 0):.2f} bill {bill:.2f} heat {space.sum() / 4:.2f} hot {hot.sum() / 4:.2f} {plan.status[:12]}"


def better(left, right):
    out = real(left, right)
    print("  ", tell(left), "| against |", tell(right), "| takes", "right" if out is right else "left", flush=True)
    return out


PRICES = []
O._better_objective = better
flux, build = O._combi_flux_exchange, O._dhw_build


def exchange(opt, h, planner, space, dhw, *a, **k):
    PRICES.append(np.asarray(h.prices, dtype=float))
    print(f"     exchange beside heat {np.sum(space) / 4:.2f}, enters with hot {np.sum(dhw) / 4:.2f}", flush=True)
    out = flux(opt, h, planner, space, dhw, *a, **k)
    print(f"     exchange leaves with hot {np.sum(out) / 4:.2f}, fraction {opt._combi_dhw_fraction}", flush=True)
    return out


def built(planner, h, *a, **k):
    out = build(planner, h, *a, **k)
    PRICES[:] = [np.asarray(h.prices, dtype=float)]
    s, need = np.asarray(out[0].schedule), np.asarray(out[1])
    print(f"        build: hot {s.sum() / 4:.3f} kWh, {np.count_nonzero(s > 1e-6)} steps, cost {float(PRICES[-1][:len(s)] @ s) / 4:.2f}, asks at most {need.max():.2f}", flush=True)
    return out


O._combi_flux_exchange, O._dhw_build = exchange, built
for kind, name, w in json.load(open(J + "rows.json")):
    key = f"{'h' if name.startswith('house') else 'c'}{name.split(' ')[1]}" if kind == "table" else name if kind == "matrix" else name.split(" ")[0]
    if key in want:
        print("==", key, flush=True)
        d = solve(kind, w, 0)
        print("ships", {q: d[q] for q in ("bill", "cpu", "status") if q in d}, flush=True)
