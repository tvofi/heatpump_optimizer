"""meter.py TREE LOOP SOLVE ROWS BUDGET [EVERY]: which share of a solve's processor time the meter does not see. Charged: descents, tank steps, linprog.
Uncharged and timed here: the store program of the hot-water commit (dhw_charges._StoreProgram.plan)."""
import sys; A = sys.argv; B = A[5]; sys.argv = ["c", *A[1:5], "/dev/null", "0/1", "alone", "6", "1", "nothing"]; import os; HERE = os.path.dirname(os.path.abspath(__file__))
exec(open(HERE + "/cycles.py").read())
from heatpump_optimizer import dhw_charges as C, dhw_planner as D
SPENT = collections.Counter() if "collections" in globals() else __import__("collections").Counter()
def timed(ns, name, key):
    real = getattr(ns, name)
    def f(*a, **k):
        t = time.process_time()
        try: return real(*a, **k)
        finally: SPENT[key] += time.process_time() - t; SPENT[key + " n"] += 1
    setattr(ns, name, f)
timed(D, "linprog", "linprog"); timed(C._StoreProgram, "plan", "program")
for kind, name, w in [r for r in json.load(open(ROWS)) if isinstance(r[2], dict)][::int(A[6])]:
    p, cfg, st0, px, ot, wi, ra, so = problem(kind, w); SPENT.clear(); s = House(w["config"], p, 1, 50.0); opt = O.HeatPumpOptimizer(TM.ThermalModel(p), cfg); opt.work_budget = None if B == "none" else float(B)
    t = time.process_time(); opt.optimize(inputs=solve_inputs(initial_state=measured(s, ot[0]), prices=px, outdoor_temps=ot, wind_speeds=wi, precipitation=ra, solar_radiation=so, start_time=START)); t = time.process_time() - t
    print(json.dumps(dict(row=f"{kind} {name}"[:60], cpu=round(t, 2), units=round(opt.work.spent), speed=round(opt.work.spent / t), linprog=round(SPENT["linprog"] / t, 3), n=SPENT["linprog n"], ms=round(1000 * SPENT["linprog"] / max(1, SPENT["linprog n"]), 2), program=round(SPENT["program"] / t, 3), programs=SPENT["program n"])), flush=True)
