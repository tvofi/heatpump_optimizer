"""why.py TREE HOUSE WORK OUT: one house solved in TREE; the whole plan, and each repair round's score, miss, late heat, evaluations, seconds."""
import sys
tree, i, work, outf = sys.argv[1:5]
sys.argv = ["x", tree, "/dev/null", "none"]
exec(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/houses.py").read())
import heatpump_optimizer.dhw_charges as C
SERVE = work == "serve"  # the ordinary arms run only while no plan yet serves the hot water; no other limit
if hasattr(C, "CAP_REPAIR_WORK"):
    C.CAP_REPAIR_WORK = 1e9 if SERVE else float(work)
state = {"served": False}
pick, i = ("cell", i[1:]) if i[0] == "c" else ("house", i)
HOUSES.append((200.0, 0.2, 5.0, "two dips", 12, 21.2, 55.0))  # 31: the reviewer's
ROW = (CELLS if pick == "cell" else HOUSES)[int(i)]
keep, trace = {}, []
N = [0]
lb = O._lbfgsb_run


def run(*a, **k):
    r = lb(*a, **k); N[0] += int(getattr(r, "nfev", 0)); return r


O._lbfgsb_run = run
opt = O.HeatPumpOptimizer.optimize


def optimize(self, *a, **k):
    r = opt(self, *a, **k); keep["r"] = r; keep["o"] = self; return r


O.HeatPumpOptimizer.optimize = optimize


def late(r):
    hot = np.flatnonzero(np.asarray(r.dhw_power_schedule) > 1e-6)
    return round(float(np.sum(np.asarray(r.power_schedule)[hot[-1] + 1:]) / 4), 2) if len(hot) else 0.0


def note(tag, r):
    trace.append([tag, round(float(r.objective_value), 3), round(float(r.dhw_breach_cost), 1), late(r), N[0], round(time.process_time() - T0, 2), r.unpriced_space is not None])


if hasattr(C, "cap_round"):
    cr, rc = C.cap_round, C.repair_caps

    def cap_round(solve, starts, unpriced, better, spent):
        def told(*a, **k):
            r = solve(*a, **k)
            note("serving-arm" if k.get("serve_from") is not None else "ordinary-arms", r)
            return r
        stop = (lambda: state["served"] or spent()) if SERVE else spent
        r = cr(told, starts, unpriced, better, stop)
        state["served"] |= r.dhw_breach_cost <= 0.0
        note("round", r)
        return r

    def repair_caps(result, *a, **k):
        note("solve", result); state["served"] = result.dhw_breach_cost <= 0.0; r = rc(result, *a, **k); note("ships", r); return r
    C.cap_round = cap_round
    C.repair_caps = repair_caps
    if hasattr(O, "repair_caps"):
        O.repair_caps = repair_caps
T0 = time.process_time()
row = {"tree": tree.rsplit("/", 1)[-1], "set": pick, "house": int(i), "work": work, "what": ROW, **solve(*ROW), "evals": N[0], "trace": trace}
r = keep["r"]
for f in vars(r):
    v = getattr(r, f)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        row["r_" + f] = float(v)
    elif isinstance(v, (list, np.ndarray)) and len(v) and isinstance(np.asarray(v).flat[0], (float, np.floating)):
        row["a_" + f] = np.round(np.asarray(v, float), 3).tolist()
if getattr(keep["o"], "_dhw_requirement", None) is not None:
    row["req"] = np.round(np.asarray(keep["o"]._dhw_requirement, float), 2).tolist()
# The settled cost: the bill plus what brings every store back to one fixed end, 55 C in the tank, 27 C in the slab, 22 C in the house, at the
# plan's own refill price (the horizon's 25th-percentile price) and, per degree of the tank, the pump's own COP there. One yardstick for every plan.
m, p = keep["o"].model, keep["o"].model.params
price, out = float(np.percentile(row["a_prices"], 25)), ROW[2]
end = row["a_buffer_temp_trajectory"][-1]
cop = m.compute_cop(out)
grid = np.linspace(min(end, 55.0), max(end, 55.0), 101)
span = float(np.mean([1.0 / m.marginal_cop(out, "buffer", store_temp=float(x)) for x in grid]))
row["store_kwh"] = round(p.buffer_tank_thermal_mass * (end - 55.0), 2)
row["settled_tank"] = round(row["cost"] - price * row["store_kwh"] * span, 3)
row["settled"] = round(row["settled_tank"] + price * (p.slab_thermal_mass * (27.0 - row["a_slab_temp_trajectory"][-1]) + p.room_thermal_mass * (22.0 - row["a_room_temp_trajectory"][-1])) / cop, 3)
open(outf, "a").write(json.dumps(row) + "\n")
