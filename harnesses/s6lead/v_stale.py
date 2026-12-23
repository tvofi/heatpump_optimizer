"""D6-s6-02, verifier's own measurement, through whole coordinator cycles.
Metric: heat-curve outputs whose last value sent before the plan went stale is non-neutral and gets no later write, after whole
_async_update_data cycles with a failing solver carry the clock past the stale limit. Neutral: 0 (offset, ECL110), the captured baseline (persistent).
Null control: the same clock with a working solver (plan never stale, writes keep coming); and mode Off, which must restore.
Run from a tree root: PYTHONPATH=tests/hastub:tests:custom_components python3 v_stale.py [--fix]
--fix registers both heat-curve consumers stale=True in memory: the count must go to 0. Baseline 3b7bae2f. Exact.
"""
import os, sys
for v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v,"1")
import asyncio, logging
from datetime import datetime, timedelta, timezone
from unittest import mock
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dt_util
from heatpump_optimizer import heat_curve, off_restore, coordinator as M
C = M.HeatPumpOptimizerCoordinator
if "--fix" in sys.argv:
    for k in (heat_curve.CONSUMER, heat_curve.MQTT_CONSUMER): off_restore._STALE[k] = True
logging.disable(logging.CRITICAL)
T0 = datetime(2026, 2, 3, 5, 0, tzinfo=timezone.utc); clock = [T0]
KINDS = {"offset": ({"heat_curve_displace_entity":"number.curve"}, 0.0),
         "persistent": ({"heat_curve_displace_entity":"number.curve","heat_curve_target_kind":"persistent"}, 20.0),
         "ecl110": ({"ecl110_displace_set_topic":"ecl/set"}, 0.0)}
def run(kind, arm):
    cfg, neutral = KINDS[kind]; clock[0] = T0
    h = FakeHass()
    for e, v, u in (("sensor.i",20.5,"°C"),("sensor.o",-5.0,"°C"),("sensor.p",0.0,"kW")): h.states.set(e, FakeState(str(v), unit=u))
    st = FakeState(str(neutral), unit="°C"); st.attributes.update(min=-20, max=60, step=0.5) if hasattr(st,"attributes") else None
    h.states.set("number.curve", st)
    en = FakeEntry(data={"tibber_token":"x","weather_entity":"weather.home","indoor_temp_entity":"sensor.i","outdoor_temp_entity":"sensor.o","heat_pump_power_entity":"sensor.p", **cfg})
    c = C(h, en); en.runtime_data = c
    c._prices = [{"total": 0.2 if (k-26) < 4 else 3.0,"level":"NORMAL","starts_at":(T0+timedelta(hours=k-26)).isoformat()} for k in range(74)]
    c._weather_forecast = [{"datetime":(T0+timedelta(hours=k)).isoformat(),"temperature":-5.0,"wind_speed":2.0,"precipitation":0.0,"humidity":80.0} for k in range(48)]
    async def none(): return None
    c._fetch_tibber_prices = c._fetch_weather_forecast = c._fetch_solar_forecast = none
    def sent():
        out = []
        for call in h.services.calls:
            s = str(call)
            if "number.curve" in s or "ecl/set" in s: out.append(call)
        return out
    async def go():
        log = []
        async def cyc():
            n = len(sent())
            try: c.data = await c._async_update_data()
            except Exception as e: log.append(("raised", type(e).__name__))
            new = sent()[n:]
            for x in new:
                d = x[2] if isinstance(x, tuple) and len(x) > 2 else getattr(x, "data", x)
                val = float(d.get("value", d.get("payload"))); log.append((round((clock[0]-T0).total_seconds()/60), "write", val))
                if "value" in d:
                    s2 = FakeState(str(val), unit="°C"); s2.attributes.update(st.attributes); h.states.set("number.curve", s2)
        await cyc()
        if arm == "stale":
            async def boom(*a, **k): raise RuntimeError('solver down')
            M._await_optimize = boom
        if arm == "off": c._mode = "off"
        for _ in range(8):
            clock[0] += timedelta(minutes=30); await cyc()
        return log, c._plan_is_stale(), c._plan_age_minutes()
    log, stale, age = asyncio.run(go())
    w = [x for x in log if x[1] == "write"]
    return w, stale, age, neutral, [x for x in log if x[0]=="raised"][:2]
if "--cell" in sys.argv:   # one cell per process: the stub's store outlives a FakeHass
    arm, k = sys.argv[sys.argv.index("--cell")+1:][:2]
    with mock.patch.object(dt_util,"now",lambda *a,**k:clock[0]), mock.patch.object(dt_util,"utcnow",lambda *a,**k:clock[0]):
        w, stale, age, neutral, r = run(k, arm)
    last = w[-1][2] if w else None; dis = last is not None and abs(last-neutral) > .01
    print(f"{int(dis)} {arm:6}{k:11} writes {[(x[0], x[2]) for x in w]} | stale {stale} age {age} | last {last} neutral {neutral} {r}")
else:
    import subprocess
    from concurrent.futures import ThreadPoolExecutor
    cells = [(a, k) for a in ("stale","fresh","off") for k in KINDS]
    def one(c): 
        r = subprocess.run([sys.executable, __file__, "--cell", *c, *[x for x in sys.argv[1:] if x == "--fix"]], capture_output=True, text=True)
        return c[0], (r.stdout.strip() or "X " + r.stderr[-300:])
    left = {}
    with ThreadPoolExecutor(3) as ex:
        for a, o in ex.map(one, cells): print(o[2:]); left.setdefault(a, []).append(o[0])
    for a, v in left.items(): print(f"RESULT displaced_at_end_{a}={v.count('1')} of 3 (errors {v.count('X')})")
    print("RESULT load1", os.getloadavg()[0])
