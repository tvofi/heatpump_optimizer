"""A house whose sensors all live: 36 h of changing readings, then a steady run of 12 h. What the coordinator makes of them. Arg: the tree."""
import asyncio, logging, os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(v, "1")
repo = sys.argv[1]
sys.path[:0] = [f"{repo}/{d}" for d in ("tests", "tests/hastub", "custom_components")]
logging.disable(logging.CRITICAL)
from datetime import timedelta
from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import const as c, notifier, running_signal

BASE = {c.CONF_POWER_ENTITY: "sensor.hp", c.CONF_HOUSE_POWER_ENTITY: "sensor.house", c.CONF_COMPRESSOR_FREQ_SENSOR: "sensor.hz"}


async def house(steady_kw, step_w):
    hass, _e, coord = make("live_house", dict(BASE))
    last = {}

    def put(eid, value, unit, now, always=False):
        if always or last.get(eid) != value:
            hass.states.set(eid, FakeState(value, unit=unit, last_updated=now, last_reported=now))
            last[eid] = value
    rows, events = [], set()
    for m in range(0, 48 * 60 + 1, 10):
        now = NOW + timedelta(minutes=m)
        dt_util.freeze(now)
        running = m >= 36 * 60
        hz = 30 if running else 45 + (m // 10) * 7 % 25
        kw = steady_kw if running else 1.6 + 0.04 * (hz - 45)
        w = round(kw * 1000 / step_w) * step_w
        put("sensor.hz", str(hz), "Hz", now)
        put("sensor.hp", str(w), "W", now)
        put("sensor.house", str(int(w + 700 + (m // 10) * 37 % 200)), "W", now)
        put("sensor.indoor", f"{21 + (m // 10) % 3 / 10:.1f}", "°C", now)
        put("sensor.outdoor", f"{-3 + (m // 10) % 5 / 10:.1f}", "°C", now)
        if m % 30 == 0:
            await coord._update_current_state()
            data = {"input_problems": coord._input_health.details()}
            found = notifier._inputs(data)
            events |= {(m, k) for k in found if not any(k == e[1] for e in events)}
            rows.append((m, coord._measured_power, round(float(coord._baseline_house_load(1)[0]), 2),
                         running_signal.running_now(running_signal.signal_for(coord)), sorted(p["input"] for p in data["input_problems"])))
    return rows, events

rows, events = asyncio.run(house(1.2, 100))
steady = [r for r in rows if r[0] >= 36 * 60]
for r in steady[::2]:
    print(f"  {(r[0] - 36 * 60) / 60:4.1f} h into the steady run: pump draw {r[1]} kW, other load {r[2]} kW, problems {r[4]}")
bad = [r for r in steady if r[4]]
print(f"RESULT steady_hours_called_dead={len(bad) * 0.5:.1f} h, other load max {max(r[2] for r in steady)} kW (true at most 0.9), notices sent {sorted(k for _m, k in events)}")
