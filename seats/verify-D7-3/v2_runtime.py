"""V2 (own) runtime probes for D7-s3-02, 04, 06, 08, 09, 75, 77, 78, 79, 80 and the golden count of 03.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-3/v2_runtime.py   (~1 min)"""
import os
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import sys, math, json, pathlib, time, inspect, random, importlib, traceback
sys.path[:0] = [".", "tests", "custom_components"]
import numpy as np
M = lambda m: importlib.import_module("custom_components.heatpump_optimizer." + m)
def sec(f):
    print("==", f.__name__, "--", f.__doc__)
    try: f()
    except Exception: traceback.print_exc(limit=4, file=sys.stdout)
@sec
def f02():
    """weights 0.1..20 by 0.1 whose ZERO-evidence effective_weight differs from the configured one, learner driven directly"""
    L = M("comfort_learning"); import harness as H
    C = M("coordinator").HeatPumpOptimizerCoordinator
    def eff(w, on=True):
        c = C(H.FakeHass({}), H.FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home","comfort_weight":w,"comfort_learning_enabled":on}))
        return float(c._comfort_weight())
    g = [round(0.1*i,1) for i in range(1,201)]
    bad = [w for w in g[::1] if abs(eff(w)-w) > 1e-9] if len(g) < 500 else []
    print("RESULT weights_replaced=%d of %d, range %s" % (len(bad), len(g), (bad[0], bad[-1]) if bad else None)); print("off arm", sum(abs(eff(w,False)-w)>1e-9 for w in g[:12]), "of 12; default 5.0 ->", eff(5.0), "; bounds", L.COMFORT_WEIGHT_MIN, L.COMFORT_WEIGHT_MAX)
@sec
def f04():
    """share of readings 0.01..1.5 kW by 0.01 where kw>=meter_on_kw and running_kw>0 differ, default parameters, no learned idle"""
    D, T = M("draw_range"), M("thermal_model")
    cls = [c for n, c in vars(T).items() if inspect.isclass(c) and "min_electrical_power" in getattr(c, "__dataclass_fields__", {})][0]
    for mp in (0.5, 1.0, 1.5, 2.0):
        p = cls(min_electrical_power=mp); th = D.meter_on_kw(None, p)
        g = [i/100 for i in range(1,151)]; d = [k for k in g if (k >= th) != (D.running_kw(None, k) > 0)]
        print("min_power", mp, "meter_on threshold", th, "running floor 0.25; differ", len(d), "of 150", (d[0], d[-1]) if d else "")
@sec
def f06():
    """factor() against my own four-corner blend: (a) 5000 random points after one learned bucket, (b) after a simulated winter's observations"""
    D = M("defrost"); E, HE = D.TEMP_EDGES, D.HUMIDITY_EDGES; r = random.Random(7)
    print(inspect.signature(D.DefrostDerate._decide))
    def blend(o, t, h):
        ti, tu = D._interp_position(t, D.TEMP_CENTERS); hi, hu = D._interp_position(h, D.HUMIDITY_CENTERS)
        t2, h2 = min(ti+1, len(D.TEMP_CENTERS)-1), min(hi+1, len(D.HUMIDITY_CENTERS)-1)
        v = lambda a, b: o._decide(a, b)[1]
        return v(ti,hi)*(1-tu)*(1-hu)+v(t2,hi)*tu*(1-hu)+v(ti,h2)*(1-tu)*hu+v(t2,h2)*tu*hu
    o = D.DefrostDerate()
    for _ in range(61): o.observe(2.0-0.01, 85.0, 0.75)
    pts = [(r.uniform(-20,15), r.uniform(40,100)) for _ in range(5000)]
    bad = [(abs(o.factor(t,h)-blend(o,t,h)), t, h) for t, h in pts]; n = sum(b[0] > 1e-9 for b in bad)
    print("RESULT one_bucket wrong=%d of 5000 worst=%s factor(2,85)=%.4f blend=%.4f" % (n, max(bad), o.factor(2.0,85.0), blend(o,2.0,85.0)))
    for name, mean, spread, hum in (("mild maritime",3,3,88),("continental",-4,5,80),("always humid near 0",1,1.2,92)):
        o = D.DefrostDerate()
        for day in range(90):
            base = r.gauss(mean, spread)
            for k in range(24):
                t = base+2.5*math.sin(k/24*6.283); h = min(100, max(40, r.gauss(hum, 7)))
                wet = -5 < t < 5 and h > 70
                o.observe(t, h, (0.8 if wet else 1.0)+r.gauss(0,0.02))
            if day+1 in (7, 30, 90):
                w = [(r.gauss(mean, spread), min(100,max(40,r.gauss(hum,7)))) for _ in range(2000)]
                e = [o.factor(t,h)-blend(o,t,h) for t,h in w]; print("  climate", name, "day", day+1, "wrong %.1f%%" % (100*sum(abs(x)>1e-9 for x in e)/2000), "max overstated %.3f" % max(e), "mean %.4f" % (sum(e)/2000))
@sec
def f09():
    """recommend_target over 4,000 random inputs: distinct target-comfort_max"""
    V = M("mixing_valve"); r = random.Random(3); S = set(); R = set()
    for _ in range(4000):
        lo = r.uniform(15,24); hi = lo+r.choice([0,.3,.99,1,1.5,4]); q = r.choice([None,0,.1,.89,.9,.91,1,2])
        x = V.recommend_target(comfort_min=lo, comfort_max=hi, price_ratio=q); S.add(round(x.target-hi,9)); R.add(x.reason[:40])
    print("RESULT distinct_targets=%d reasons=%d" % (len(S), len(R)))
@sec
def f77_78_79_80():
    """own probes on the named functions; what reaches them"""
    import types
    B, P, c = M("boost"), M("pump_slots"), M("const")
    for v in (True, False, float("-inf"), float("nan"), 10**400, "1e400", "bad", None, 5):
        try: a = B._due_inside_horizon(types.SimpleNamespace(data={"dhw_legionella_due_in_hours": v, "horizon_hours": 24.0}))
        except Exception as e: a = type(e).__name__
        print("  due", str(v)[:8], a, "| finite_float", c.finite_float(v))
    for raw in ("True", "on", "3", "nan", "inf", "1e400", "unavailable"):  # a Home Assistant state is always a string
        ob = []
        for slot in P.NIGHT_KEYS:
            h = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda e: types.SimpleNamespace(state=raw)))
            import unittest.mock as mock
            with mock.patch.object(P, "slot_entity", lambda *a: "number.x"): ob.append(P.observed(h, None, slot))
        print("  observed state string", raw, ob)
    BT, DS, DF = M("battery"), M("dhw_schedule"), M("defrost"); n = float("nan")
    print("  nan: derate", DF.derate_from_duty(n), "overlap", DS.overlap_fraction(n, n+1, [(1,2)]), DS.overlap_fraction(0., 1., [(n, n)]))
    EN, ST = M("entity"), M("store")
    for v in (1.0, None, "text", n, float("inf"), 1e300, "NaN", np.float32(n), np.float64(n), np.float32(1.5)):
        print("  leaf", repr(v), EN._finite(v), ST._sanitize(v))
    src = {p.name: p.read_text() for p in pathlib.Path("custom_components/heatpump_optimizer").rglob("*.py")}
    print("  float32 mentions in package", {k: s.count("float32") for k, s in src.items() if "float32" in s})
    dr = [json.dumps(x) for x in (float("nan"),)]
@sec
def f03():
    """planned steps with 0.05 < space+dhw kW <= 0.1 over every golden plan on disk"""
    keys = {}; 
    for p in sorted(pathlib.Path("tests/golden").glob("*.json")):
        if p.name.startswith("._"): continue
        def walk(x, path=""):
            if isinstance(x, dict):
                for k, v in x.items(): walk(v, k)
            elif isinstance(x, list):
                if x and all(isinstance(i, (int, float)) and not isinstance(i, bool) for i in x) and any(w in path for w in ("power","_kw","schedule")):
                    a = keys.setdefault(path, [0, 0]); a[0] += sum(0.05 < i <= 0.1 for i in x); a[1] += len(x)
                else:
                    for i in x: walk(i, path)
        try: walk(json.loads(p.read_text()))
        except Exception as e: print(p.name, e)
    for k, v in keys.items():
        if v[0]: print("  ", k, v)
    print("RESULT series_names=%d files=%d" % (len(keys), len(list(pathlib.Path("tests/golden").glob("*.json")))))
print("RESULT load1=%s thread_factor=%.3f" % (os.getloadavg()[0], time.process_time()/max(time.thread_time(),1e-9)))
