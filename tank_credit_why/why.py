"""why.py TREE HOUSE WORK OUT: one house solved in TREE; the whole plan, and each repair round's score, miss, late heat, evaluations, seconds."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
tree, i, work, outf = sys.argv[1:5]
nudge = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0  # the prices times (1 + nudge)
sys.argv = ["x", tree, "/dev/null", "none"]
exec(open(HERE + "/houses.py").read())
import heatpump_optimizer.dhw_charges as C
if hasattr(C, "CAP_REPAIR_WORK"):
    C.CAP_REPAIR_WORK = float(work)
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

    def cap_round(*a, **k):
        r = cr(*a, **k); note("round", r); return r

    def repair_caps(result, *a, **k):
        note("solve", result); r = rc(result, *a, **k); note("ships", r); return r
    C.cap_round = cap_round
    C.repair_caps = repair_caps
    if hasattr(O, "repair_caps"):
        O.repair_caps = repair_caps
T0 = time.process_time()
row = {"tree": tree.rsplit("/", 1)[-1], "house": int(i), "work": work, "nudge": nudge, "what": HOUSES[int(i)], **solve(*HOUSES[int(i)], prices=day(HOUSES[int(i)][3], HOUSES[int(i)][4] * 4) * (1.0 + nudge)), "evals": N[0], "trace": trace}
r = keep["r"]
for f in vars(r):
    v = getattr(r, f)
    if isinstance(v, (int, float)) and not isinstance(v, bool):
        row["r_" + f] = float(v)
    elif isinstance(v, (list, np.ndarray)) and len(v) and isinstance(np.asarray(v).flat[0], (float, np.floating)):
        row["a_" + f] = np.round(np.asarray(v, float), 3).tolist()
if getattr(keep["o"], "_dhw_requirement", None) is not None:
    row["req"] = np.round(np.asarray(keep["o"]._dhw_requirement, float), 2).tolist()
open(outf, "a").write(json.dumps(row) + "\n")
