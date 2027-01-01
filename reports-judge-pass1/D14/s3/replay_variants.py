"""D14-s3 M3/M4: the nightly replay under class-directed variants of its own fixtures.
Metric: per variant, count of published (entity,field) series that differ from the same fixture's base
replay, invariant offenders beyond base, and WARNING records per cycle (loop: count of cycles repeating one template).
Hooks: coordinator:HeatPumpOptimizerCoordinator._async_update_data through tests/replay.py:run_fixture.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s3/replay_variants.py [jobs] [only,...]
Null control: `twin` (base again) must differ in 0 series.
Perturbation: the variant itself (one transform of the recorded states/entry); removing it returns the count to 0.
Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64 4 cores; counts only, no timing claimed."""
import os
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR"): os.environ.setdefault(v + "_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")
import sys, json, copy, pathlib, subprocess, threading, tempfile, time, zlib, pickle
from datetime import datetime, timedelta, timezone
from concurrent.futures import ThreadPoolExecutor
H = pathlib.Path(__file__).resolve().parent; R = H.parents[5]
OUTD = pathlib.Path(os.environ.get("RV_OUT") or H / "rv"); OUTD.mkdir(exist_ok=True)
FX = {"syn": "synthetic-dhw-only", "ins": "install-away"}
UTC = timezone.utc

def rows(fx):  # every (entity, row) pair
    for e, rs in fx["states"].items():
        for r in rs: yield e, r

def shift(fx, days=0, hours=0, window=None):
    """Move every instant in the bundle by one constant UTC delta."""
    d = timedelta(days=days, hours=hours)
    import re
    from zoneinfo import ZoneInfo
    tz = ZoneInfo(fx["time_zone"])
    pat = re.compile(r'"(\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d+)?(?:[+-]\d\d:\d\d|Z))"')
    def one(m):
        t = datetime.fromisoformat(m.group(1).replace("Z", "+00:00"))
        return '"' + (t.astimezone(UTC) + d).astimezone(tz).isoformat() + '"'
    out = json.loads(pat.sub(one, json.dumps(fx)))
    return out

def units(fx):
    return {e: ((next((r[2] for r in rs if r[2]), {}) or {}).get("unit_of_measurement")) for e, rs in fx["states"].items()}

def conv(fx, frm, to, f):
    for e, rs in fx["states"].items():
        if units(fx).get(e) != frm: continue
        for r in rs:
            try: r[1] = repr(f(float(r[1])))
            except ValueError: pass
            if r[2] and r[2].get("unit_of_measurement") == frm: r[2]["unit_of_measurement"] = to
    return fx

def money(fx, scale, cur, unit):
    for e, r in rows(fx):
        a = r[2] or {}
        if "raw_today" in a or "SEK" in str(a.get("unit_of_measurement")):
            r[1] = repr(round(float(r[1]) * scale, 6))
            for k in ("raw_today", "raw_tomorrow"):
                for x in a.get(k) or []:
                    if x.get("value") is not None: x["value"] = round(x["value"] * scale, 6)
        if r[2] is not None and e == "sensor.price":
            a["unit_of_measurement"] = unit
            if cur: a["currency"] = cur
    return fx

def win(fx): return [datetime.fromisoformat(fx["window"][k]) for k in ("start", "end")]
def colder(fx, k):
    """Outdoor sensor and forecast k degrees C lower: the plan must buy more heat (N-wrong-law)."""
    for r in fx["states"]["sensor.outdoor_temp"]: r[1] = repr(float(r[1]) - k)
    for r in fx["states"]["weather.weather"]:
        if r[2] and "temperature" in r[2]: r[2] = dict(r[2], temperature=r[2]["temperature"] - k)
    return fx
def mid(fx, q=0.5):
    s, e = win(fx); return s + (e - s) * q

def stale(fx, only=None):
    """Sources stop reporting at the window's quarter; the last row stays as Home Assistant keeps it."""
    m = mid(fx, .25)
    for e, rs in fx["states"].items():
        if only and e not in only: continue
        keep = [r for r in rs if datetime.fromisoformat(r[0]) <= m] or rs[:1]
        rep = keep[-1][3]
        if rep and datetime.fromisoformat(rep) > m: keep[-1][3] = m.isoformat()
        fx["states"][e] = keep
    return fx

def burst(fx, value):
    a, b = mid(fx, .4), mid(fx, .7)
    for e, r in rows(fx):
        if a <= datetime.fromisoformat(r[0]) < b and e not in ("weather.weather",) : r[1] = value
    return fx

def ctl(fx, **k): fx.setdefault("controls", {}).update(k); return fx
def rev(fx):
    fx["inputs"] = fx["inputs"][::-1]; fx["states"] = dict(reversed(fx["states"].items()))
    fx["entry"]["data"] = dict(reversed(fx["entry"]["data"].items())); return fx

V = {
 "base": lambda f: f, "twin": lambda f: f, "hash1": lambda f: f, "hash2": lambda f: f, "reversed": rev,
 "eur": lambda f: money(f, 1.0, "EUR", "EUR/kWh"), "ore": lambda f: money(f, 100.0, "SEK", "öre/kWh"),
 "sekmwh": lambda f: money(f, 1000.0, "SEK", "SEK/MWh"),
 "fahrenheit": lambda f: conv(f, "°C", "°F", lambda c: c * 9 / 5 + 32),
 "watts": lambda f: conv(f, "kW", "W", lambda k: k * 1000),
 "autumn_dst": lambda f: shift(f, days=(datetime(2026,10,25) - datetime(*win(f)[0].timetuple()[:3])).days),
 "spring_dst": lambda f: shift(f, days=(datetime(2026,3,29) - datetime(*win(f)[0].timetuple()[:3])).days),
 "month_end": lambda f: shift(f, days=(datetime(2026,1,31) - datetime(*win(f)[0].timetuple()[:3])).days, hours=18),
 "stale": stale, "stale_price": lambda f: stale(f, {"sensor.price"}), "stale_indoor": lambda f: stale(f, {"sensor.indoor_temp", "sensor.lower_floor_temp"}),
 "unavailable": lambda f: burst(f, "unavailable"), "nan": lambda f: burst(f, "nan"), "huge": lambda f: burst(f, "1e9"),
 "colder": lambda f: colder(f, 8.0),
 "peak_price": lambda f: (f["entry"]["options"].update(peak_tariff_price_per_kw=58.5), f)[1],
 "peak_avg": lambda f: (f["entry"]["options"].update(peak_tariff_peaks_averaged=1.0), f)[1],
 "legionella": lambda f: (f["entry"]["options"].update(dhw_legionella_temperature=65.0, dhw_legionella_interval_days=3.0), f)[1],
 "data_copy": lambda f: (f["entry"]["data"].update({k: v * 1.3 for k, v in f["entry"]["data"].items() if k in f["entry"]["options"] and isinstance(v, float)}), f)[1],
 "no_weather": lambda f: (f["states"].update({"weather.weather": []}), f)[1],
 "cold": lambda f: ctl(f, cold_restarts=[mid(f).isoformat()]),
 "reload": lambda f: ctl(f, reloads=[mid(f).isoformat()]),
}

def quiet():
    """The fixture runner's cost probes off (tracemalloc, setprofile, rulers): no cost figure is read here."""
    import tracemalloc, stress, replay
    tracemalloc.start = lambda *a: None; tracemalloc.stop = lambda: None; tracemalloc.get_traced_memory = lambda: (0, 0)
    sys.setprofile = lambda f: None
    stress.reference_solve = lambda *a, **k: (1.0, 1.0); replay.reference_loop = lambda *a, **k: 1.0

def trim(fx, s):
    a, b = win(fx); b = min(b, a + timedelta(hours={"ins": 2, "syn": 12}[s])); fx["window"]["end"] = b.isoformat(); return fx

def plant(what):
    """One-line re-introductions of a class, in memory (reintroduce.py drives them)."""
    from heatpump_optimizer import const, inputs, log_latch
    if what == "power_scale": [const.POWER_UNIT_TO_KW.__setitem__(k, 1.0) for k in const.POWER_UNIT_TO_KW]
    if what == "price_scale": [const.PRICE_ENERGY_TO_KWH.__setitem__(k, 1.0) for k in const.PRICE_ENERGY_TO_KWH]
    if what == "temp_unit":
        for k in ("°F", "F", "degF"): const.TEMPERATURE_UNIT_TO_C[k] = (0.0, 1.0)
    if what == "log_flood":
        class Never(dict):
            def setdefault(self, k, d): return d
        log_latch._HELD_CONDITIONS = Never()

def child(path, out):
    import logging
    sys.path[:0] = [str(R / "tests"), str(R / "custom_components"), str(R)]
    os.chdir(R)
    import stress, replay  # noqa: F401  (thread pin first)
    quiet()
    from heatpump_optimizer import coordinator as cm
    plant(os.environ.get("RV_PLANT", ""))
    rec, sizes, warn, cyc = [], [], [], [0]
    class W(logging.Handler):
        def emit(self, r): warn.append((cyc[0], r.name, r.levelname, str(r.msg)[:160], r.getMessage()[:260]))
    logging.getLogger().addHandler(W(level=logging.WARNING))
    real_sweep = replay.sweep
    def sweep(entities, action, errors, t):
        r = real_sweep(entities, action, errors, t)
        rec.append((t.isoformat(), {x["entity_id"]: (x["available"], x["state"], x["unit"], x["attributes"]) for x in r}))
        cyc[0] += 1
        return r
    replay.sweep = sweep
    def size(o, seen, depth=0):
        n = {}
        if depth > 3 or id(o) in seen: return n
        seen.add(id(o))
        for k, v in (getattr(o, "__dict__", {}) or {}).items():
            if k in ("hass", "config_entry", "data"): continue
            if isinstance(v, (list, dict, set, tuple)) or type(v).__name__ == "deque": n[f"{type(o).__name__}.{k}"] = len(v)
            elif type(v).__module__.startswith("heatpump_optimizer"): n.update(size(v, seen, depth + 1))
        return n
    real = cm.HeatPumpOptimizerCoordinator._async_update_data
    async def upd(self):
        r = await real(self); sizes.append(size(self, set())); return r
    cm.HeatPumpOptimizerCoordinator._async_update_data = upd
    res = replay.run_fixture(pathlib.Path(path), None)
    pickle.dump(json.loads(json.dumps(dict(rec=rec, sizes=sizes, warn=warn, counts=res["counts"], results=res["results"], cycles=res["cycles"]), default=str)), open(out, "wb"))

def leaves(prefix, v):
    if isinstance(v, dict):
        for k, x in v.items(): yield from leaves(f"{prefix}.{k}", x)
    elif isinstance(v, list): yield prefix, json.dumps(v, sort_keys=True)
    else: yield prefix, v
VOL = ("solve_time_ms", "duration", "elapsed", "last_updated", "timing", "solve_seconds", "cpu")
def series(d):
    out = {}
    for i, (t, ents) in enumerate(d["rec"]):
        for e, (av, st, un, at) in ents.items():
            for k, v in [(e, st), (e + "#unit", un), (e + "#avail", av), *leaves(e + "@", at)]:
                if not any(x in k for x in VOL): out.setdefault(k, {})[i] = v
    return out
def near(a, b):
    try: return abs(float(a) - float(b)) <= 1e-6 * max(1, abs(float(a)))
    except (TypeError, ValueError): return a == b
def diff(b, d):
    B, D = series(b), series(d)
    return sorted(k for k in B.keys() | D.keys() if any(not near(B.get(k, {}).get(i), D.get(k, {}).get(i)) for i in B.get(k, {}).keys() | D.get(k, {}).keys()))

def run(name):
    out = OUTD / f"{name}.pkl"
    if out.exists(): return
    s, v = name.split(":")[0], name.split(":")[1]
    fx = V[v](trim(json.loads((R / "tests/replay" / (FX[s] + ".json")).read_text()), s))
    tmp = tempfile.mkdtemp(prefix="rv-"); p = pathlib.Path(tmp) / (FX[s] + ".json"); p.write_text(json.dumps(fx))
    e = dict(os.environ, PYTHONPATH=str(R / "tests/hastub"), HASTUB_TZ=fx["time_zone"], HPO_PLANDATA=tmp, PYTHONHASHSEED={"hash1": "1", "hash2": "2"}.get(v, "0"))
    q = subprocess.run([sys.executable, __file__, "--child", str(p), str(out)], env=e, cwd=R, capture_output=True, text=True)
    print(f"RESULT {name}_rc={q.returncode} exit", (q.stderr.strip().splitlines() or [""])[-1][:300] if q.returncode else "", flush=True)

def report():
    P = {}
    for p in sorted(OUTD.glob("*.pkl")): P[p.stem] = pickle.load(open(p, "rb"))
    for n, d in P.items():
        b = P.get(n.split(":")[0] + ":base")
        if not b: continue
        df = diff(b, d); off = {k: v for k, v in d["counts"].items() if v != b["counts"].get(k)}
        loops = {}
        for c, name, lvl, msg, full in d["warn"]: loops.setdefault((name.split(".")[-1], msg[:90]), set()).add(c)
        loops = {f"{k[0]}|{k[1]}": len(v) for k, v in loops.items() if len(v) > 2}
        print(f"RESULT {n}_series_diff={len(df)} series cycles={d['cycles']} counts={d['counts']} offenders_vs_base={off} repeated_warnings={loops}")
        if 0 < len(df) <= 25: print("   ", df)
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")

if __name__ == "__main__":
    if sys.argv[1:2] == ["--child"]: child(*sys.argv[2:4])
    elif sys.argv[1:2] == ["--report"]: report()
    else:
        jobs = int(sys.argv[1]) if len(sys.argv) > 1 else 3
        names = sys.argv[2].split(",") if len(sys.argv) > 2 else [f"{s}:{v}" for v in V for s in ("ins", "syn")]
        with ThreadPoolExecutor(jobs) as ex: list(ex.map(run, names))
        report()
