"""Own lens-2 harness for D17-k1-C1.
Doc: economy 'allow up to 1.5 C below your comfort floor ... never below 15 C' (docs/configuration.md:1830),
window relax 'lowers the coldest temperature the plan accepts by 1 C, never below 15 C' (configuration.md:1573).
Metric: the min_temp the optimizer actually receives (CAP opt.config.min_temp) for economy / window minus auto,
swept over saved away temperatures 5..21 step 1 (the Away page's 5-21 range); count of temps where widening RAISES the floor.
Also total planned kWh from published schedule (economy minus auto) at each temperature.
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from own_rig import build, cycle, CAP, const
import asyncio
from datetime import datetime, timezone
NOW = datetime(2026, 2, 10, 20, 0, tzinfo=timezone.utc)

def run(t, mode, window=False):
    data = {const.CONF_OPEN_WINDOW_RELAX_ENABLED: True} if window else {}
    hass, e, c = build(NOW, {"sensor.indoor": f"{t+0.5:.1f}", "sensor.outdoor": "0.0", "person.a": "not_home"},
                       data=data, options={const.CONF_AWAY_PRESENCE_ENTITY: "person.a", const.CONF_AWAY_TEMPERATURE: t},
                       price=lambda h: 0.5 + (0.8 if 17 <= (h + 20) % 24 <= 20 else 0.0), eid=f"c1{t}{mode}{window}")
    if window:
        c._vent_cusum.tripped = True
    if mode != const.MODE_AUTO:
        asyncio.run(c.async_set_mode(mode, refresh=False))
    d = cycle(c)
    kwh = 0.25 * sum(float(s.get("power") or 0) for s in d["schedule"])
    return CAP["opt"].config.min_temp, kwh, d["away_active"]

raised_e = raised_w = 0
for t in range(5, 22, 2):
    a = run(float(t), const.MODE_AUTO)
    e = run(float(t), const.MODE_ECONOMY)
    w = run(float(t), const.MODE_AUTO, window=True)
    raised_e += e[0] > a[0] + 1e-9
    raised_w += w[0] > a[0] + 1e-9
    print(f"RESULT away={t} away_active={a[2]} floor_auto={a[0]:.2f} floor_econ={e[0]:.2f} floor_window={w[0]:.2f} "
          f"kwh_auto={a[1]:.2f} kwh_econ={e[1]:.2f} kwh_window={w[1]:.2f}")
print(f"RESULT econ_raises_floor_count={raised_e}/9 window_raises_floor_count={raised_w}/9")
