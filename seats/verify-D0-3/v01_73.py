"""D0-s3-01 and D0-s3-73, independent, one run (they share the executed production loop).
Cells: every price x weather at single-zone/dhw/plain, 24 h horizon. Executed day = own closed loop over 24 h.
73 metric: regret_R = executed bill at re-plan interval R (0.5 h = the shipped default, 2 h = the finder's) - the cheapest schedule own
  pairwise descent finds from the executed plan or from a global
  jump to the cheapest steps, whole or blended (energy moved from a dear step to a cheaper one, hot water fixed) that is no worse on the 17/23 C bounds,
  on every end store, AND on production's own 24 h objective. SEK/day.
01 metric A (open loop): surplus_open = money saved by deleting single hot-water steps from the shipped 24 h plan while the tank's
  window minimum stays >= min(own, 45) - 0.05 C, less the lost end heat at the refill (P25) price / COP 2.5. SEK/day.
01 metric B (closed loop): surplus_loop = executed bill - executed bill with such steps taken back inside ship_charges (planner's own
  requirement, not worse at any step), both re-planned each 0.5 h, end heat valued as above. SEK/day; window minimum of both arms.
Null: the flat cells. Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D0-3/v01_73.py [cell substring]
Hooks HeatPumpOptimizer.optimize, _solve_objectives, dhw_planner:ship_charges."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import *
from unittest import mock
from concurrent.futures import ProcessPoolExecutor, as_completed
from heatpump_optimizer import dhw_planner as dp
from heatpump_optimizer.dhw_schedule import hour_in_windows, parse_windows
SHIP = dp.ship_charges
def ship_pruned(planner, plan, store, limits, *a, **k):
    out = np.array(SHIP(planner, plan, store, limits, *a, **k), float); ctx = store[0]
    need = np.minimum(np.asarray(limits[0], float), np.asarray(limits[1], float))
    gap = lambda x: np.maximum(0.0, need - planner._ctx_temps(ctx, *store[1:], x)[1:])
    allow = np.maximum(gap(out), 0.05) + 1e-9
    while True:
        ok = [(ctx.prices[i] * out[i], i) for i in np.flatnonzero(out > 1e-6) if np.all(gap(np.where(np.arange(out.size) == i, 0.0, out)) <= allow)]
        if not ok or max(ok)[0] <= 0: return out
        out[max(ok)[1]] = 0.0
def sim(c, sp, d):
    return c.model.simulate_trajectory_with_dhw(initial_state=c.s0, space_power_schedule=sp, dhw_power_schedule=d, weather=c.wx(0, len(sp)),
        step_hours=(np.arange(len(sp)) * DT) % 24.0, dt_hours=DT)
def grab(c):
    got = []
    class Stop(Exception): pass
    f0 = om.HeatPumpOptimizer._solve_objectives
    def f(self, h): got.append(f0(self, h)[1]); raise Stop
    with mock.patch.object(om.HeatPumpOptimizer, "_solve_objectives", f):
        try: c.opt.optimize(inputs=c.inputs(c.s0, 0))
        except Stop: pass
    return got[0]
def descent(c, sp, d, obj):
    pr = c.price[:96]; pmax = c.model.params.max_electrical_power
    def sc(x):
        r = sim(c, x, d); room = np.asarray(r[0][1:])
        return DT * (np.maximum(0, 17 - room).sum() + np.maximum(0, room - 23).sum()), np.array([float(t[-1]) for t in r[:5]])
    v0, e0 = sc(sp); o0 = float(obj(sp, d)); n = 0
    def fits(y):
        v, e = sc(y); return v <= v0 + 1e-6 and np.all(e >= e0 - 1e-6) and float(obj(y, d)) <= o0 + 1e-9
    def fill(order, kwh):
        y = np.zeros(96)
        for i in order:
            y[i] = min(pmax - d[i], kwh); kwh -= y[i]
            if kwh <= 1e-9: break
        return y
    # global jumps: all the energy into the cheapest steps (earliest or latest first among equals), whole or blended in
    k = np.arange(96); cands = [sp.copy()]
    for g in (fill(np.lexsort((k, pr)), sp.sum()), fill(np.lexsort((-k, pr)), sp.sum())):
        cands += [y for lam in (1.0, 0.75, 0.5, 0.25, 0.1) if fits(y := (1 - lam) * sp + lam * g)]
    x = min(cands, key=c.bill).copy()
    for size in (6.0, 3.0, 1.5, 0.5):
        moved = True
        while moved and n < 6000:
            moved = False
            for i in np.argsort(-pr, kind="stable"):
                if x[i] <= 1e-6: continue
                for j in np.argsort(pr, kind="stable"):
                    if pr[j] >= pr[i] - 1e-9: break
                    m = min(size, x[i], pmax - d[j] - x[j])
                    if m <= 1e-6: continue
                    y = x.copy(); y[i] -= m; y[j] += m; n += 1
                    v, e = sc(y)
                    if v <= v0 + 1e-6 and np.all(e >= e0 - 1e-6) and float(obj(y, d)) <= o0 + 1e-9:
                        x, moved = y, True; break
                    if n >= 6000: break
                if n >= 6000: break
    return c.bill(sp) - c.bill(x), o0 - float(obj(x, d)), n
def run(job):
    price, wx = job; w0, t0 = time.process_time(), time.thread_time(); c = Cell(price, wx, dhw=True, days=1)
    win = parse_windows(c.cfg["dhw_windows"]); inw = np.array([hour_in_windows(((i + 1) * DT) % 24.0, win) for i in range(96)])
    cap = c.model.params.dhw_store.capacity_kwh_per_c; refill = float(np.percentile(c.price[:96], 25))
    o = dict(cell=f"{price}/{wx}")
    r = c.opt.optimize(inputs=c.inputs(c.s0, 0)); d = np.array(r.dhw_power_schedule, float); sp = np.array(r.power_schedule, float)
    tank = lambda x: np.asarray(sim(c, sp, x)[4], float)
    T0 = tank(d); floor = min(T0[1:][inw].min(), 45.0) - 0.05; x = d.copy(); cut = []
    for i in sorted(np.flatnonzero(d > 1e-6), key=lambda i: -c.price[i]):
        y = x.copy(); y[i] = 0.0; T = tank(y)
        if T[1:][inw].min() >= floor and not (T0.max() >= 59 > T.max()): x = y; cut.append(int(i))
    lost = cap * (T0[-1] - tank(x)[-1]) / 2.5 * refill
    o.update(open=c.bill(d) - c.bill(x) - lost, open_gross=c.bill(d) - c.bill(x), dhwbill=c.bill(d), cut=cut)
    obj = grab(c); ex = {}
    for name, R, ship in (("prod", 0.5, SHIP), ("prune", 0.5, ship_pruned), ("slow", 2.0, SHIP)):
        with mock.patch.object(dp, "ship_charges", ship): s, dd, st = c.loop(R)
        tk = np.array([z.dhw_temperature for z in st[1:]]); e = st[-1]; p = c.model.params
        heat = (cap * e.dhw_temperature / 2.5 + (p.room_thermal_mass * e.room_temperature + p.slab_thermal_mass * e.slab_temperature) / 3.0) * refill
        ex[name] = (c.bill(s) + c.bill(dd), heat, float(tk[inw].min()), s, dd)
        if name != "prune":
            g = descent(c, s, dd, obj); o["regret_" + name] = g[0]; o["dobj_" + name] = g[1]
    a, b = ex["prod"], ex["prune"]
    o.update(loop=a[0] - b[0] - (a[1] - b[1]), loop_gross=a[0] - b[0], bill=a[0], bill_slow=ex["slow"][0], win=(round(a[2], 2), round(b[2], 2)))
    o["tf"] = (time.process_time()-w0)/max(1e-9, time.thread_time()-t0); o["cpu"] = round(time.process_time()-w0, 1)
    return o
if __name__ == "__main__":
    f = sys.argv[1] if len(sys.argv) > 1 else ""
    PR = ("winter_typical","winter_extreme","winter_narrow","winter_moderate","summer_typical","summer_negative","shoulder","flat"); WX = ("winter_cold","winter_mild","shoulder","summer_warm","summer_cool")
    jobs = [(p, w) for p in PR for w in WX if f in f"{p}/{w}"]; R = []
    part = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "v01_73.cells")  # finished cells; delete it to start over
    if not f and os.path.exists(part): R = [json.loads(l[5:]) for l in open(part)]
    have = {o["cell"] for o in R}; jobs = [j for j in jobs if "/".join(j) not in have]
    with ProcessPoolExecutor(2) as ex:
        for fu in as_completed([ex.submit(run, j) for j in jobs]):
            R.append(fu.result()); l = "CELL " + json.dumps(R[-1]); print(l, flush=True)
            if not f: open(part, "a").write(l + "\n")
    for arm, sel in (("", [o for o in R if not o["cell"].startswith("flat")]), ("_flat", [o for o in R if o["cell"].startswith("flat")])):
        if not sel: continue
        for k in ("open", "open_gross", "loop", "loop_gross", "regret_prod", "regret_slow"):
            g = sorted(o[k] for o in sel)
            print(f"RESULT {k}{arm}_mean={np.mean(g):.4f} SEK/day over {len(g)} cells max={g[-1]:.4f} min={g[0]:.4f} drop_best_mean={np.mean(g[:-1]) if len(g)>1 else 0:.4f}")
        print(f"RESULT bill{arm}_mean={np.mean([o['bill'] for o in sel]):.3f} SEK/day")
    Meter().report(max(o["tf"] for o in R))
