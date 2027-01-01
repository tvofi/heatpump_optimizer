"""D0-s3-71, independent. Metric: bill_gain = executed 48 h bill (production) - same with _refill_price floored at 0, both
re-planned every 30 min at the shipped 24 h horizon, less the end-heat difference valued at the mean price / COP 3 (SEK over 2 days);
plus the share of 24 h windows (every start hour) of each price profile whose refill price is < 0.
Arms: shipped summer_negative, and made-up days with 7/9/12 hours at the profile's own lowest price. Null: flat.
Run: PYTHONPATH=tests/hastub python3 $HOME/verify-D0-3/v71.py   Hooks heatpump_optimizer.optimizer:_refill_price."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from vlib import *
from unittest import mock
from concurrent.futures import ProcessPoolExecutor
RP = om._refill_price
CLAMP = lambda p: max(0.0, float(RP(p)))
def widen(hours):
    def f(pr):
        pr = pr.copy(); n = int(hours / DT); c = int(13 / DT); pr[c - n // 2: c - n // 2 + n] = pr.min() if pr.min() < 0 else -0.12; return pr
    return f
def run(job):
    price, wx, plant, hours = job
    f = widen(hours) if hours else None
    out = {}
    w0, t0 = time.process_time(), time.thread_time()
    for arm in ("prod", "clamp"):
        c = Cell(price, wx, plant, price_fn=f)
        neg = [0, 0]
        def spy(p):
            v = float(RP(p)); neg[0] += v < 0; neg[1] += 1
            return v if arm == "prod" else max(0.0, v)
        with mock.patch.object(om, "_refill_price", spy):
            r = c.opt.optimize(inputs=c.inputs(c.s0, 0)); first = c.bill(np.asarray(r.power_schedule)); sav = float(r.predicted_savings)
            sp, _, st = c.loop(0.5)
        p = c.model.params; e = st[-1]
        heat = p.room_thermal_mass * e.room_temperature + p.slab_thermal_mass * e.slab_temperature + (p.buffer_tank_thermal_mass * e.buffer_tank_temperature if plant != "plain" else 0)
        out[arm] = dict(bill=c.bill(sp), kwh=sp.sum() * DT, heat=heat, neg=neg[0], calls=neg[1], first=first, sav=sav,
                        minr=min(x.room_temperature for x in st), mean=float(np.mean(c.price[:96])))
    a, b = out["prod"], out["clamp"]
    adj = a["bill"] - b["bill"] - (a["heat"] - b["heat"]) / 3.0 * a["mean"]
    return job, a, b, adj, (time.process_time()-w0)/max(1e-9, time.thread_time()-t0)
if __name__ == "__main__":
    for prof in ("winter_typical","winter_extreme","winter_narrow","winter_moderate","summer_typical","summer_negative","shoulder","flat"):
        t = np.tile(np.asarray(prices(prof, START), float)[:96], 3)
        for H in (6, 24):
            v = [RP(t[k*4:k*4+int(H/DT)]) for k in range(24)]
            print(f"WINDOW {prof} {H}h negative refill price at {sum(x<0 for x in v)}/24 start hours, min {min(v):.3f}; negative hours/day {np.sum(t[:96]<0)*DT:.1f}")
    jobs = [("summer_negative", w, pl, h) for h in (0, 7, 9, 12) for w in ("winter_cold", "shoulder") for pl in ("plain", "valve-storage")]
    jobs += [("flat", "winter_cold", "valve-storage", 0)]
    G = []; import ast, re
    part = os.path.join(os.path.dirname(os.path.abspath(__file__)), "results", "v71.loops")  # finished loops; delete it to start over
    for l in (open(part) if os.path.exists(part) else ()):
        m = re.match(r"LOOP (\(.*?\)) .*adj_gain=(\S+)", l); G.append((ast.literal_eval(m[1]), float(m[2])))
    jobs = [j for j in jobs if j not in {g[0] for g in G}]
    with ProcessPoolExecutor(2) as ex:
        for job, a, b, adj, tf in ex.map(run, jobs):
            print(f"LOOP {job} bill {a['bill']:.3f}->{b['bill']:.3f} adj_gain={adj:+.3f} SEK/2d kwh {a['kwh']:.1f}->{b['kwh']:.1f} neg solves-calls {a['neg']}/{a['calls']} min_room {a['minr']:.2f}->{b['minr']:.2f} first-plan bill {a['first']:.3f}->{b['first']:.3f} savings {a['sav']:.3f}->{b['sav']:.3f} tf={tf:.3f}", flush=True)
            G.append((job, adj)); open(part, "a").write(f"LOOP {job} adj_gain={adj:+.6f}\n")
    for h in (0, 7, 9, 12):
        g = sorted(x for j, x in G if j[0] != "flat" and j[3] == h)
        print(f"RESULT gain_neg{h or 'asis'}h_mean={np.mean(g):.4f} SEK/2d\nRESULT gain_neg{h or 'asis'}h_min={g[0]:.4f}\nRESULT gain_neg{h or 'asis'}h_max={g[-1]:.4f}\nRESULT gain_neg{h or 'asis'}h_drop_best={np.mean(g[:-1]):.4f}")
    print(f"RESULT gain_flat={[x for j,x in G if j[0]=='flat'][0]:.6f}")
    Meter().report(tf)
