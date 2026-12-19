"""V2 own harness for D17-k3-3.
Promise (strings.json services.set_mode.fields.mode; docs/configuration.md:1829-1830):
economy 'Lets the plan take the house up to 1.5 C below your comfort floor to ride
out expensive hours (never below 15 C)'.  The promise is about where the PLAN
takes the house, so my metric is the published planned room temperature
(coordinator.data schedule[*].room_temp, what the card charts), not the bound
array: count of steps < 15.0 C and the minimum, after set_mode(economy) +
run_optimization through the service schema, under a price shape built to make
the plan coast as far as it is allowed (night price 100x day), cold outdoor so
coasting loses temperature fast.  Sweep min_temperature 15.0/16.0/16.5, and
outdoor -5/-15.  Null: same in auto at min 16.0.
Run from WT:  PYTHONPATH=tests/hastub python3 OUT/D17-k3-3.py
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, sys, tempfile
from datetime import timedelta
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
os.environ.setdefault("HPO_PLANDATA", tempfile.mkdtemp(prefix="v2k33_"))
from harness import FakeHass, FakeEntry, FakeState, ha_setup_entry, ha_unload_entry
import heatpump_optimizer as integ
from heatpump_optimizer import coordinator as coord_mod
from homeassistant.util import dt as dt_util
coord_mod._run_in_process = lambda fn, args, cancelled=None: fn(*args)

class H(FakeHass):
    def async_create_task(self, coro, name=None, eager_start=True):
        t = asyncio.get_running_loop().create_task(coro); self._tasks.append(t); return t

async def settle(hass):
    for _ in range(20): await asyncio.sleep(0)
    p = [t for t in hass._tasks if not t.done()]
    if p: await asyncio.wait(p, timeout=120)

async def run(mode, min_t, outdoor):
    hass = H(); hass.bus.async_fire = lambda *a, **k: None
    now = dt_util.now().replace(minute=0, second=0, microsecond=0)
    def price(h):
        hr = (now + timedelta(hours=h)).hour
        return 5.0 if (hr >= 22 or hr < 7) else 0.05
    hass.states.set("sensor.prices", FakeState("0.5", attributes={"raw_today": [
        {"start": (now + timedelta(hours=h)).isoformat(), "value": price(h)} for h in range(48)]}))
    hass.states.set("sensor.indoor", FakeState(str(min_t + 0.2)))
    hass.states.set("sensor.outdoor", FakeState(str(outdoor)))
    data = {"price_source": "entity", "price_entity": "sensor.prices", "indoor_temp_entity": "sensor.indoor",
            "outdoor_temp_entity": "sensor.outdoor", "min_temperature": min_t,
            "target_temperature": min_t + 1.0, "comfort_temp_day": min_t + 1.0,
            "comfort_temp_night": min_t, "max_temperature": min_t + 4.0}
    entry = FakeEntry(data=data, entry_id=f"{mode}{min_t}{outdoor}")
    await ha_setup_entry(integ, hass, entry); await settle(hass)
    await hass.services.async_call("heatpump_optimizer", "set_mode", {"mode": mode}); await settle(hass)
    await hass.services.async_call("heatpump_optimizer", "run_optimization", {}); await settle(hass)
    sched = entry.runtime_data.data.get("schedule") or []
    rooms = [s["room_temp"] for s in sched if s.get("room_temp") is not None]
    await ha_unload_entry(integ, hass, entry); await settle(hass)
    return sum(1 for r in rooms if r < 15.0 - 1e-6), (min(rooms) if rooms else None), len(rooms)

async def main():
    tot = 0
    outs = (-15.0,) if ARM else (-5.0, -15.0)
    for outdoor in outs:
        for min_t in (15.0, 16.0, 16.5):
            n, lo, k = await run("economy", min_t, outdoor)
            tot += n
            print(f"RESULT economy_min{min_t}_out{outdoor}_planned_below_15={n}/{k} lowest_planned={lo:.2f}")
        for am in (15.0, 16.0):
            n, lo, k = await run("auto", am, outdoor)
            print(f"RESULT null_auto_min{am}_out{outdoor}_planned_below_15={n}/{k} lowest_planned={lo:.2f}")
    print(f"RESULT economy_planned_below_15_total={tot}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
ARM = "--clamp-after-night" in sys.argv
if ARM:  # attribution arm: floor held at 15 after the night offset (finder's perturbation)
    from unittest import mock
    from heatpump_optimizer import optimizer as opt_mod
    _o = opt_mod.OptimizationConfig.get_temp_bounds
    def _c(self, hour, when=None):
        lo, hi = _o(self, hour, when); return (max(lo, 15.0), hi)
    with mock.patch.object(opt_mod.OptimizationConfig, "get_temp_bounds", _c):
        asyncio.run(main())
else:
    asyncio.run(main())
