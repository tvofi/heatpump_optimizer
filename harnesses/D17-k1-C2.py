"""Own lens-2 harness for D17-k1-C2.
Doc: docs/how-it-works.md:1014-1015 'hot water held only at its away minimum (20 C unless you change it),
while the legionella cycle keeps its usual interval'.
Metric: planned hot-water energy over the published dhw forecast (0.25 h x sum dhw_power) and the count of
charge steps, with away active (person not_home, default away hot-water minimum), legionella cycle done 1 day ago,
over tank start temps {30, 40, 50} and two price shapes (flat 1.0, and a daily swing). Under the promise a tank
above the away minimum needs no charge; the steepest planned idle cooling rate (K/h) is reported to separate
modelled draws from standing loss. Home arm (person home) for scale.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from own_rig import build, CAP, const, cmod, _inl
import asyncio
from unittest import mock
from datetime import datetime, timedelta, timezone
from harness import FakeState
NOW = datetime(2026, 3, 3, 21, 0, tzinfo=timezone.utc)
PR = {"flat": lambda h: 1.0, "swing": lambda h: 0.4 + 0.9 * (((h + 21) % 24) in range(6, 10) or ((h + 21) % 24) in range(16, 21))}

def run(tank, pres, pname):
    hass, e, c = build(NOW, {"sensor.indoor": "17.0", "sensor.outdoor": "2.0", "person.b": pres},
                       data={const.CONF_DHW_TANK_VOLUME: 200.0, const.CONF_DHW_TEMP_ENTITY: "sensor.tank"},
                       options={const.CONF_AWAY_PRESENCE_ENTITY: "person.b"}, price=PR[pname], outdoor=2.0,
                       eid=f"c2{tank}{pres}{pname}")
    hass.states.set("sensor.tank", FakeState(str(tank), attributes={"unit_of_measurement": "°C"}))
    c._legionella.last_cycle = NOW - timedelta(days=1)
    with mock.patch.object(cmod, "_await_optimize", _inl):
        d = asyncio.run(c._async_update_data())
    fc = (d.get("dhw_plan") or {}).get("forecast") or []
    kwh = 0.25 * sum(float(f.get("dhw_power") or 0) for f in fc)
    nchg = sum(1 for f in fc if (f.get("dhw_power") or 0) > 0.05)
    drops = [float(fc[i]["dhw_temp"]) - float(fc[i + 1]["dhw_temp"]) for i in range(len(fc) - 1)
             if (fc[i].get("dhw_power") or 0) < 0.05 and fc[i].get("dhw_temp") is not None and fc[i+1].get("dhw_temp") is not None]
    reasons = sorted({str(f.get("reason")) for f in fc if (f.get("dhw_power") or 0) > 0.05})
    return kwh, nchg, max(drops, default=0.0) * 4, min((float(f["dhw_temp"]) for f in fc if f.get("dhw_temp") is not None), default=0), d["away_active"], reasons, len(fc)

charged = 0; cells = 0
for pname in ("flat", "swing"):
    for tank in (30, 40, 50):
        a = run(tank, "not_home", pname)
        cells += 1; charged += a[0] > 0.05
        print(f"RESULT away prices={pname} tank={tank} away_active={a[4]} dhw_kwh={a[0]:.3f} charge_steps={a[1]}/{a[6]} "
              f"max_idle_cool={a[2]:.2f} K/h min_tank={a[3]:.2f} reasons={','.join(a[5]) or '-'}")
    h = run(40, "home", pname)
    print(f"RESULT home prices={pname} tank=40 dhw_kwh={h[0]:.3f} charge_steps={h[1]} max_idle_cool={h[2]:.2f} K/h")
print(f"RESULT away_cells_with_charge={charged}/{cells}")
