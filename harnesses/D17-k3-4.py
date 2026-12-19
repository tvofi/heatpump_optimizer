"""V2 own harness for D17-k3-4.
Promise (strings.json services.run_optimization; docs/configuration.md:1815-1818):
'The call fails with an error when the optimization cannot run -- for example
fewer than four electricity price steps are available ... instead of returning
as if a new plan had been computed.'
Own metric: the published price rows the sensor offers, counted by me as the
15-min steps from the frozen clock's current step to the last published row end
(independent of price_known_steps), vs whether the call raised.  Clock frozen
at :50 so one hourly row gives ONE remaining step (the finder used :20 -> 3).
Cases: 0 rows (empty list), 1 row, 2 rows (5 steps), and a quarter-hour
sensor publishing 3 rows (3 steps).
Run from WT:  PYTHONPATH=tests/hastub python3 OUT/D17-k3-4.py
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, tempfile
from datetime import datetime, timedelta
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="v2k34_"))
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integ
from heatpump_optimizer import coordinator as coord_mod
from homeassistant.util import dt as dt_util
coord_mod._run_in_process = lambda fn, args, cancelled=None: fn(*args)
T0 = datetime(2026, 12, 16, 9, 50, tzinfo=dt_util.DEFAULT_TIME_ZONE)

class H(FakeHass):
    def async_create_task(self, coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); self._tasks.append(t); return t

async def settle(hass):
    for _ in range(20): await asyncio.sleep(0)
    p = [t for t in hass._tasks if not t.done()]
    if p: await asyncio.wait(p, timeout=120)

async def case(name, rows, minutes, empty_before_call=False):
    dt_util.freeze(T0)
    hass = H(); hass.bus.async_fire = lambda *a, **k: None
    start = T0.replace(minute=0)
    raw = [{"start": (start + timedelta(minutes=minutes * i)).isoformat(),
            "end": (start + timedelta(minutes=minutes * (i + 1))).isoformat(),
            "value": 0.4 + 0.1 * i} for i in range(rows)]
    hass.states.set("sensor.prices", FakeState("0.4" if rows else "unknown", attributes={"raw_today": raw}))
    hass.states.set("sensor.indoor", FakeState("21.0")); hass.states.set("sensor.outdoor", FakeState("-3.0"))
    entry = FakeEntry(data={"price_source": "entity", "price_entity": "sensor.prices",
                            "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"},
                      entry_id=name)
    await ha_setup_entry(integ, hass, entry); await settle(hass)
    # my own count: 15-min steps from the current step (09:45) to the last row end
    cur = T0.replace(minute=45)
    end = start + timedelta(minutes=minutes * rows)
    mine = max(0, int((end - cur).total_seconds() // 900))
    first = entry.runtime_data.data.get("last_optimization") if entry.runtime_data.data else None
    if empty_before_call:  # the sensor drops its series after setup
        hass.states.set("sensor.prices", FakeState("unknown", attributes={"raw_today": []})); mine = 0
    dt_util.freeze(T0 + timedelta(minutes=1))
    err = None
    try:
        await hass.services.async_call("heatpump_optimizer", "run_optimization", {}); await settle(hass)
    except Exception as e:
        err = f"{type(e).__name__}: {str(e)[:90]}"
    d = entry.runtime_data.data or {}
    sched = d.get("schedule") or []
    print(f"# {name}: my_published_steps={mine} price_known_steps={d.get('price_known_steps')} err={err} "
          f"status={d.get('optimization_status')} advanced={d.get('last_optimization') != first} plan_steps={len(sched)}")
    print(f"RESULT {name}_published_steps={mine} raised={int(err is not None)} promise_breached={int(mine < 4 and err is None)}")
    await ha_unload_entry(integ, hass, entry); await settle(hass)
    dt_util.freeze(None)
    return int(mine < 4 and err is None)

async def main():
    b = 0
    b += await case("rows0_after_setup", 1, 60, empty_before_call=True)
    b += await case("rows1_hourly", 1, 60)
    b += await case("rows3_quarter", 3, 15)   # 09:00..09:45 -> 09:45 step only
    b += await case("rows2_hourly", 2, 60)
    print(f"RESULT breaches={b}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
asyncio.run(main())
